import { readdirSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { acquireMapLoad } from '../../../api/placeApi';
import type { MapSdk } from '../maps/mapEngine';
let { loadMapSdk, onMapRejected } = await import('../maps/mapGate');

const open = { free: true } as unknown as MapSdk;
vi.mock('../../../api/placeApi', () => ({ acquireMapLoad: vi.fn() }));
vi.mock('../maps/visitorToken', () => ({ visitorToken: vi.fn(async () => 'token') }));
vi.mock('../maps/openEngine', () => ({ openEngine: { load: vi.fn(async () => open) } }));

const naverScripts = () => [...document.querySelectorAll('script')].filter((script) => script.src.includes('oapi.map.naver.com'));
const withNaver = () => { const maps = { naver: true }; Object.defineProperty(window, 'naver', { configurable: true, value: { maps } }); return maps; };
const permit = vi.mocked(acquireMapLoad);
beforeEach(async () => { permit.mockReset(); vi.resetModules(); ({ loadMapSdk, onMapRejected } = await import('../maps/mapGate')); });
afterEach(() => { Reflect.deleteProperty(window, 'naver'); naverScripts().forEach((script) => script.remove()); });

describe('어느 지도를 띄울지', () => {
  it('free-only mode never reserves quota or loads paid scripts even with permission available', async () => {
    withNaver(); permit.mockResolvedValue('NAVER');
    expect(await loadMapSdk('ko', { freeOnly: true })).toBe(open);
    expect(permit).not.toHaveBeenCalled();
    expect(naverScripts()).toHaveLength(0);
  });
  it('bounds token + permit + SDK selection and ignores a late permit', async () => {
    vi.useFakeTimers();
    let answer!: (map: 'NAVER') => void;
    permit.mockReturnValue(new Promise(resolve => { answer = resolve; }));
    const loading = loadMapSdk('ko');
    await vi.advanceTimersByTimeAsync(5501);
    expect(await loading).toBe(open);
    expect(permit.mock.calls[0][1]?.aborted).toBe(true);
    answer('NAVER');
    await Promise.resolve(); await Promise.resolve();
    expect(naverScripts()).toHaveLength(0);
    vi.useRealTimers();
  });
  it('does not append a paid script after unmount cancels a pending permit', async () => {
    const controller = new AbortController();
    let answer!: (map: 'NAVER') => void;
    permit.mockReturnValue(new Promise(resolve => { answer = resolve; }));
    const loading = loadMapSdk('ko', { signal: controller.signal });
    await vi.waitFor(() => expect(permit).toHaveBeenCalledOnce());
    controller.abort();
    await expect(loading).rejects.toThrow();
    answer('NAVER'); await Promise.resolve(); await Promise.resolve();
    expect(naverScripts()).toHaveLength(0);
  });
  it('waits for visibility again before fallback without another paid reservation', async () => {
    let visible = true; let answer!: (map: 'NAVER') => void; let resume!: () => void;
    permit.mockReturnValue(new Promise(resolve => { answer = resolve; }));
    const loading = loadMapSdk('ko', { active: () => visible, waitActive: () => visible ? Promise.resolve() : new Promise(resolve => { resume = resolve; }) });
    await vi.waitFor(() => expect(permit).toHaveBeenCalledOnce());
    visible = false; answer('NAVER');
    await vi.waitFor(() => expect(resume).toBeTypeOf('function'));
    expect(naverScripts()).toHaveLength(0);
    visible = true; resume();
    expect(await loading).toBe(open);
    expect(permit).toHaveBeenCalledOnce();
  });
  it('one unmounted consumer does not poison a shared Naver SDK load', async () => {
    permit.mockResolvedValue('NAVER');
    const first = new AbortController();
    const a = loadMapSdk('ko', { signal: first.signal });
    const b = loadMapSdk('ko');
    await vi.waitFor(() => expect(permit).toHaveBeenCalledTimes(2));
    await vi.waitFor(() => expect(naverScripts()).toHaveLength(1));
    first.abort();
    await expect(a).rejects.toThrow();
    expect(naverScripts()).toHaveLength(1);
    const naver = withNaver(); naverScripts()[0].dispatchEvent(new Event('load'));
    expect(await b).toBe(naver);
    expect(await loadMapSdk('ko')).toBe(naver);
  });
  it('unmounting the only consumer allows a fresh later paid load', async () => {
    permit.mockResolvedValue('NAVER');
    const controller = new AbortController();
    const loading = loadMapSdk('ko', { signal: controller.signal });
    await vi.waitFor(() => expect(naverScripts()).toHaveLength(1));
    controller.abort(); await expect(loading).rejects.toThrow();
    expect(naverScripts()).toHaveLength(0);
    const next = loadMapSdk('ko');
    await vi.waitFor(() => expect(naverScripts()).toHaveLength(1));
    const naver = withNaver(); naverScripts()[0].dispatchEvent(new Event('load'));
    expect(await next).toBe(naver);
  });
  it('허가를 받으면 네이버를 띄우고, 지도를 띄울 때마다 다시 묻는다', async () => {
    const naver = withNaver(); permit.mockResolvedValue('NAVER');
    expect(await loadMapSdk('ko')).toBe(naver);
    expect(await loadMapSdk('ko')).toBe(naver);
    expect(permit.mock.calls).toEqual([['token', expect.any(AbortSignal)], ['token', expect.any(AbortSignal)]]);
  });
  it('허가 답이 오기 전에는 네이버 스크립트를 붙이지 않는다', async () => {
    let answer!: (map: 'NAVER') => void; permit.mockReturnValue(new Promise((resolve) => { answer = resolve; }));
    const loading = loadMapSdk('ko'); await Promise.resolve();
    expect(naverScripts()).toHaveLength(0);
    answer('NAVER'); await vi.waitFor(() => expect(naverScripts()).toHaveLength(1));
    const naver = withNaver(); naverScripts()[0].dispatchEvent(new Event('load'));
    expect(await loading).toBe(naver);
  });
  it('상한에 닿았으면 네이버를 부르지 않고 무료 지도를 띄운다', async () => {
    permit.mockResolvedValue('OPEN');
    expect(await loadMapSdk('ko')).toBe(open); expect(naverScripts()).toHaveLength(0);
  });
  it('크롤러에게는 어느 지도도 띄우지 않는다', async () => {
    permit.mockResolvedValue('NONE');
    await expect(loadMapSdk('ko')).rejects.toThrow(); expect(naverScripts()).toHaveLength(0);
  });
  it('네이버 스크립트를 못 받으면 무료 지도를 띄운다', async () => {
    permit.mockResolvedValue('NAVER');
    const loading = loadMapSdk('en'); await vi.waitFor(() => expect(naverScripts()).toHaveLength(1));
    naverScripts()[0].dispatchEvent(new Event('error'));
    expect(await loading).toBe(open);
  });
  it('times out a paid SDK once and keeps later requests on the free map', async () => {
    vi.useFakeTimers();
    permit.mockResolvedValue('NAVER');
    const loading = loadMapSdk('ko');
    await vi.advanceTimersByTimeAsync(5001);
    expect(await loading).toBe(open);
    expect(naverScripts()).toHaveLength(0);
    permit.mockClear();
    expect(await loadMapSdk('ko')).toBe(open);
    expect(permit).not.toHaveBeenCalled();
    vi.useRealTimers();
  });
  it('네이버가 거절하면 띄운 화면에 알리고, 다음부터는 묻지도 않고 무료 지도를 띄운다', async () => {
    withNaver(); permit.mockResolvedValue('NAVER'); const rejected = vi.fn(); const off = onMapRejected(rejected);
    await loadMapSdk('ko');
    (window as unknown as { navermap_authFailure: () => void }).navermap_authFailure();
    expect(rejected).toHaveBeenCalledOnce(); off();
    expect(await loadMapSdk('ko')).toBe(open); expect(permit).toHaveBeenCalledOnce();
  });
});

describe('관문을 돌아가는 길이 없다', () => {
  const root = join(__dirname, '../../../..');
  const sources = (dir: string): string[] => readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return entry.name === '__tests__' ? [] : sources(path);
    return /\.(ts|tsx|mjs|js|html)$/.test(entry.name) ? [path] : [];
  });
  const files = [...sources(join(root, 'src')), join(root, 'index.html')].map((path) => ({ path: relative(root, path), text: readFileSync(path, 'utf8') }));
  const using = (pattern: RegExp) => files.filter(({ text }) => pattern.test(text)).map(({ path }) => path);

  it('요금이 붙는 지도 주소는 엔진 파일에만 있다', () => {
    expect(using(/oapi\.map\.naver\.com|maps\.googleapis\.com\/maps|google\.com\/maps\/embed|dapi\.kakao\.com|api\.mapbox\.com/)).toEqual(['src/pages/place/maps/naverEngine.ts']);
  });
  it('엔진은 관문만 불러온다', () => {
    expect(using(/(from|import\()\s*'[^']*\/(naver|open)Engine'/)).toEqual(['src/pages/place/maps/mapGate.ts']);
  });
});
