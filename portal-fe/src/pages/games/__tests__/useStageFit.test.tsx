import { act, renderHook } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { useStageFit } from '../useStageFit';
afterEach(() => vi.unstubAllGlobals());
it('forced desktop immersion uses visible viewport, ignores content height and preserves responsive mode when released', () => {
  vi.stubGlobal('innerWidth', 1440); vi.stubGlobal('innerHeight', 1200);
  let coarse = false;
  vi.stubGlobal('matchMedia', () => ({ matches: coarse }));
  const viewport = new EventTarget(); Object.assign(viewport, { height: 1100 });
  vi.stubGlobal('visualViewport', viewport);
  const { result, rerender } = renderHook(({ force }) => useStageFit(true, force), { initialProps: { force: true } });
  const frame = document.createElement('iframe'); document.body.append(frame);
  Object.defineProperty(frame, 'clientWidth', { value: 1000 });
  frame.contentDocument!.body.innerHTML = '<canvas width="1080" height="1440"></canvas>';
  result.current.ref.current = frame;
  try {
    act(() => frame.dispatchEvent(new Event('load')));
    expect(result.current.immersive).toBe(true); expect(result.current.height).toBeNull(); expect(result.current.stageHeight).toBe(1100);
    Object.assign(viewport, { height: 700 });
    act(() => viewport.dispatchEvent(new Event('resize')));
    expect(result.current.stageHeight).toBe(700);
    vi.stubGlobal('innerHeight', 650);
    act(() => window.dispatchEvent(new Event('resize')));
    expect(result.current.stageHeight).toBe(650);
    rerender({ force: false }); expect(result.current.immersive).toBe(false);
    act(() => frame.dispatchEvent(new Event('load')));
    // 세로 캔버스 비율 높이(1333)는 창 안에 들어오게 자른다 — innerHeight 650 − 헤더·여백 88
    expect(result.current.height).toBe(562);
    coarse = true; vi.stubGlobal('innerWidth', 390);
    act(() => window.dispatchEvent(new Event('orientationchange')));
    expect(result.current.immersive).toBe(true); expect(result.current.height).toBeNull();
  } finally { frame.remove(); }
});
it('before the first measurement, landscape games start at 16:9 and portrait games at the window height', () => {
  vi.stubGlobal('innerWidth', 1440); vi.stubGlobal('innerHeight', 900);
  vi.stubGlobal('matchMedia', () => ({ matches: false }));
  const landscape = renderHook(() => useStageFit(true, false, false)).result.current;
  expect(landscape.height).toBeNull();
  expect(landscape.frameStyle).toEqual({ aspectRatio: '16 / 9', maxHeight: '812px', minHeight: 0 });
  const portrait = renderHook(() => useStageFit(true, false, true)).result.current;
  expect(portrait.frameStyle).toEqual({ height: '812px', minHeight: 0 });
});

it('reserves the measured wrapped service row for desktop games instead of a fixed header height', () => {
  vi.stubGlobal('innerWidth', 1440); vi.stubGlobal('innerHeight', 900);
  vi.stubGlobal('matchMedia', () => ({ matches: false }));
  document.documentElement.style.setProperty('--gnb-height', '128px');
  try {
    const { result, rerender } = renderHook(() => useStageFit(true, false, true));
    expect(result.current.frameStyle).toEqual({ height: '748px', minHeight: 0 });
    document.documentElement.style.setProperty('--gnb-height', '80px');
    rerender();
    expect(result.current.frameStyle).toEqual({ height: '796px', minHeight: 0 });
  } finally { document.documentElement.style.removeProperty('--gnb-height'); }
});

it('keeps the starting size while the game document is still empty', () => {
  vi.useFakeTimers();
  vi.stubGlobal('innerWidth', 1440); vi.stubGlobal('innerHeight', 900);
  vi.stubGlobal('matchMedia', () => ({ matches: false }));
  const { result, rerender } = renderHook(({ active }) => useStageFit(active), { initialProps: { active: false } });
  const frame = document.createElement('iframe'); document.body.append(frame);
  Object.defineProperty(frame, 'clientWidth', { value: 1150 });
  result.current.ref.current = frame;
  try {
    rerender({ active: true });
    act(() => { window.dispatchEvent(new Event('resize')); vi.advanceTimersByTime(200); });
    expect(result.current.height).toBeNull();
    expect(result.current.frameStyle).toMatchObject({ aspectRatio: '16 / 9' });
    frame.contentDocument!.body.innerHTML = '<canvas width="1150" height="575"></canvas>';
    act(() => { window.dispatchEvent(new Event('resize')); vi.advanceTimersByTime(200); });
    expect(result.current.height).toBe(575);
  } finally { frame.remove(); vi.useRealTimers(); }
});
