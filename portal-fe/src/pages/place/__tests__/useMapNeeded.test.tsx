import { useRef, type SyntheticEvent } from 'react';
import { act, render, renderHook, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

import { isCrawler, useMapIntent, useMapNeeded } from '../maps/useMapNeeded';

let report: (visible: boolean | number) => void;
let options: IntersectionObserverInit | undefined;
const observe = vi.fn();
const activation = { hasBeenActive: true };
Object.defineProperty(navigator, 'userActivation', { configurable: true, value: activation });
beforeEach(() => {
  observe.mockClear();
  vi.stubGlobal('IntersectionObserver', vi.fn(function (callback: IntersectionObserverCallback, init?: IntersectionObserverInit) {
    options = init;
    report = (visible) => act(() => callback([{ isIntersecting: visible, intersectionRatio: typeof visible === 'number' ? visible : visible ? 0.2 : 0 } as IntersectionObserverEntry], {} as IntersectionObserver));
    return { observe, disconnect: vi.fn() };
  }));
});
afterEach(() => { activation.hasBeenActive = true; vi.unstubAllGlobals(); vi.restoreAllMocks(); });

function Probe({ enabled = true }: { enabled?: boolean }) {
  const host = useRef<HTMLDivElement>(null);
  const needed = useMapNeeded(host, enabled, true);
  return <div ref={host}>{needed ? '부른다' : '안 부른다'}</div>;
}

describe('useMapNeeded', () => {
  it('화면에 보이기 전에는 부르지 않고, 한 번 보이면 벗어나도 유지한다', () => {
    render(<Probe />);
    report(false);
    expect(screen.getByText('안 부른다')).toBeInTheDocument();
    report(0.19);
    expect(screen.getByText('안 부른다')).toBeInTheDocument();
    report(0.2);
    expect(screen.getByText('부른다')).toBeInTheDocument();
    report(false);
    expect(screen.getByText('부른다')).toBeInTheDocument();
    // 화면 밖에서 미리 부르지 않는다
    expect(options?.rootMargin).toBeUndefined();
    expect(options?.threshold).toBeGreaterThan(0);
  });
  it('쓸 일이 생기기 전(enabled=false)에는 지켜보지도 않는다', () => {
    const view = render(<Probe enabled={false} />);
    expect(observe).not.toHaveBeenCalled();
    view.rerender(<Probe />);
    expect(observe).toHaveBeenCalledOnce();
  });
  it('관찰할 수 없는 브라우저는 바로 부르고, 숨겨도 다시 부르지 않게 유지한다', () => {
    vi.stubGlobal('IntersectionObserver', undefined);
    const view = render(<Probe enabled={false} />);
    expect(screen.getByText('안 부른다')).toBeInTheDocument();
    view.rerender(<Probe />);
    expect(screen.getByText('부른다')).toBeInTheDocument();
    view.rerender(<Probe enabled={false} />);
    expect(screen.getByText('부른다')).toBeInTheDocument();
  });
  it('크롤러에게는 화면 신호가 와도 부르지 않는다', () => {
    vi.spyOn(navigator, 'userAgent', 'get').mockReturnValue('Mozilla/5.0 (compatible; Yeti/1.1; +https://naver.me/spd)');
    render(<Probe />);
    expect(observe).not.toHaveBeenCalled();
    expect(screen.getByText('안 부른다')).toBeInTheDocument();
  });
  it('자동 조작 브라우저에게는 화면 신호가 와도 부르지 않는다', () => {
    Object.defineProperty(navigator, 'webdriver', { configurable: true, value: true });
    render(<Probe />);
    Reflect.deleteProperty(navigator, 'webdriver');
    expect(observe).not.toHaveBeenCalled();
  });
  it('지도 제공자가 거절하면 한 번 껐다 켜서 지도를 다시 띄우게 한다', async () => {
    const seen: string[] = [];
    function Trace() { const host = useRef<HTMLDivElement>(null); const needed = useMapNeeded(host, true, true); seen.push(String(needed)); return <div ref={host} />; }
    render(<Trace />); report(true); seen.length = 0;
    // 브라우저는 다시 그리기 전에 타이머부터 돌릴 수 있다 — 신호 직후에 타이머를 먼저 돌린다
    vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT', false);
    vi.useFakeTimers({ toFake: ['setTimeout'] });
    (window as unknown as { navermap_authFailure: () => void }).navermap_authFailure();
    for (let turn = 0; turn < 10; turn += 1) { vi.runAllTimers(); await new Promise((resolve) => setImmediate(resolve)); }
    vi.useRealTimers();
    expect(seen).toEqual(['false', 'true']);
  });

});

it.each([
  ['Mozilla/5.0 (compatible; Yeti/1.1; +https://naver.me/spd)', true],
  ['Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Googlebot/2.1; +http://www.google.com/bot.html) Chrome/131.0.0.0 Safari/537.36', true],
  ['Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36 (compatible; meta-webindexer/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler))', true],
  ['Mozilla/5.0 (iPhone; CPU iPhone OS 19_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.1 Mobile/15E148 Safari/604.1', false],
  ['Mozilla/5.0 (Linux; Android 16; SM-S938N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36 NAVER(inapp; search; 2000; 12.14.1)', false],
  ['Mozilla/5.0 (Linux; Android 16; SM-S938N; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/143.0.0.0 Mobile Safari/537.36 KAKAOTALK 26.1.0', false],
])('isCrawler %s → %s', (userAgent, expected) => expect(isCrawler(userAgent)).toBe(expected));

describe('explicit map intent', () => {
  it('ignores passive and synthesized activation, accepts trusted control activation', () => {
    const { result } = renderHook(() => useMapIntent());
    for (const name of ['pointermove', 'scroll', 'keydown', 'click']) window.dispatchEvent(new Event(name));
    act(() => result.current.request({ isTrusted: false } as SyntheticEvent));
    expect(result.current.requested).toBe(false);
    act(() => result.current.request({ isTrusted: true } as SyntheticEvent));
    expect(result.current.requested).toBe(true);
  });
  it('rejects hidden document intent', () => {
    vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('hidden');
    const { result } = renderHook(() => useMapIntent());
    act(() => result.current.request({ isTrusted: true } as SyntheticEvent));
    expect(result.current.requested).toBe(false);
  });
  it('never loads a visible map without explicit intent', () => {
    function Passive() { const host = useRef<HTMLDivElement>(null); return <div ref={host}>{String(useMapNeeded(host))}</div>; }
    render(<Passive />);
    expect(observe).not.toHaveBeenCalled();
    expect(screen.getByText('false')).toBeInTheDocument();
  });
});
