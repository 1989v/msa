import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

type Options = { sitekey: string; callback: (token: string) => void; 'error-callback': () => boolean };
const keys = vi.hoisted(() => ({ TURNSTILE_SITE_KEY: 'site-key' }));
vi.mock('../../../seo/copy.mjs', () => keys);

const scripts = () => [...document.querySelectorAll<HTMLScriptElement>('script[src*="challenges.cloudflare.com"]')];
/** Cloudflare 스크립트가 로드된 뒤의 상태. render 에 넘어온 옵션을 돌려준다. */
const withTurnstile = () => {
  const rendered: Options[] = [];
  const api = { render: vi.fn((_host: HTMLElement, options: Options) => { rendered.push(options); return `w${rendered.length}`; }), remove: vi.fn() };
  Object.defineProperty(window, 'turnstile', { configurable: true, value: api });
  return { api, rendered };
};
const load = async () => (await import('../maps/visitorToken')).visitorToken;

beforeEach(() => { vi.resetModules(); keys.TURNSTILE_SITE_KEY = 'site-key'; });
afterEach(() => { vi.useRealTimers(); Reflect.deleteProperty(window, 'turnstile'); scripts().forEach((script) => script.remove()); });

describe('사람 확인 값', () => {
  it('지도를 띄울 때마다 새로 받고, 받은 뒤에는 위젯을 치운다', async () => {
    const { api, rendered } = withTurnstile(); const visitorToken = await load();
    for (const token of ['first', 'second']) {
      const waiting = visitorToken(); await vi.waitFor(() => expect(rendered.at(-1)).toBeDefined());
      await vi.waitFor(() => expect(api.render).toHaveBeenCalledTimes(token === 'first' ? 1 : 2));
      rendered.at(-1)!.callback(token);
      expect(await waiting).toBe(token);
    }
    expect(rendered[0].sitekey).toBe('site-key');
    expect(api.remove.mock.calls).toEqual([['w1'], ['w2']]);
  });
  it('확인에 실패하거나 시간이 지나면 값 없이 넘어간다', async () => {
    const { api, rendered } = withTurnstile(); const visitorToken = await load();
    const failed = visitorToken(); await vi.waitFor(() => expect(api.render).toHaveBeenCalledTimes(1));
    rendered[0]['error-callback']();
    expect(await failed).toBeUndefined();
    vi.useFakeTimers();
    const late = visitorToken(); await vi.advanceTimersByTimeAsync(5000);
    expect(await late).toBeUndefined();
    expect(api.remove).toHaveBeenCalledTimes(2);
  });
  it('시간이 지난 뒤에 스크립트가 와도 위젯을 붙이지 않는다', async () => {
    vi.useFakeTimers(); const visitorToken = await load();
    const late = visitorToken(); await vi.advanceTimersByTimeAsync(5000);
    expect(await late).toBeUndefined();
    const { api } = withTurnstile(); scripts()[0].dispatchEvent(new Event('load')); await vi.runAllTimersAsync();
    expect(api.render).not.toHaveBeenCalled();
  });
  it('스크립트를 못 받으면 값 없이 넘어가고, 다음 지도가 다시 받는다', async () => {
    const visitorToken = await load();
    for (let round = 0; round < 2; round += 1) {
      const waiting = visitorToken(); await vi.waitFor(() => expect(scripts()).toHaveLength(1));
      scripts()[0].dispatchEvent(new Event('error'));
      expect(await waiting).toBeUndefined(); expect(scripts()).toHaveLength(0);
    }
  });
  it('사이트 키가 없으면 Cloudflare 를 부르지 않는다', async () => {
    keys.TURNSTILE_SITE_KEY = '';
    expect(await (await load())()).toBeUndefined(); expect(scripts()).toHaveLength(0);
  });
});
