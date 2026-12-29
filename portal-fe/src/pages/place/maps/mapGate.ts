import { acquireMapLoad } from '../../../api/placeApi';
import { NAVER_MAP_KEY_ID } from '../../../seo/copy.mjs';
import type { MapLang, MapSdk, PaidMapEngine, PaidMapPermit } from './mapEngine';
import { naverEngine } from './naverEngine';
import { visitorToken } from './visitorToken';
import { isCrawler } from './mapCrawler';

/**
 * 모든 지도가 지나는 한 곳. 어느 제공자로 그릴지는 서버가 정한다 — 월 상한과 순서는 PaidMapProvider(place 도메인)에 있다.
 * 유료 제공자를 못 쓰면(상한 · 서버 무응답 · 거절 · 스크립트 실패) 무료 지도를 준다.
 */
const PAID: Record<string, PaidMapEngine> = { NAVER: naverEngine };

/** 지도를 쓰는 사이트인가. 꺼져 있으면 화면은 목록이나 좌표 그림만 보여 준다. */
export const mapsEnabled = (): boolean => Boolean(NAVER_MAP_KEY_ID);

/** 지도 하나를 띄울 SDK. 무료 지도도 안 되거나 크롤러면 실패한다. */
export async function loadMapSdk(lang: MapLang, options: { freeOnly?: boolean; signal?: AbortSignal; active?: () => boolean; waitActive?: () => Promise<void> } = {}): Promise<MapSdk> {
  const active = () => !options.signal?.aborted && document.visibilityState === 'visible' && (options.active?.() ?? true);
  await options.waitActive?.();
  if (!active()) throw new Error('Inactive map');
  if (navigator.webdriver || isCrawler(navigator.userAgent)) throw new Error('No map for crawlers');
  const pending = new AbortController();
  const cancel = () => pending.abort();
  options.signal?.addEventListener('abort', cancel, { once: true });
  let timer: ReturnType<typeof setTimeout> | undefined;
  const deadline = new Promise<never>((_, reject) => {
    timer = setTimeout(() => { pending.abort(); reject(new Error('Map deadline')); }, 5500);
    pending.signal.addEventListener('abort', () => reject(new Error('Cancelled map')), { once: true });
  });
  void deadline.catch(() => {});
  try {
    if (!options.freeOnly && mapsEnabled() && Object.values(PAID).some((engine) => !engine.rejected())) {
      const paid = async () => {
        const token = await visitorToken(pending.signal);
        if (pending.signal.aborted || !active()) throw new Error('Inactive map');
        const map = await acquireMapLoad(token, pending.signal);
        if (pending.signal.aborted || !active()) throw new Error('Inactive map');
        if (map === 'NONE') return 'NONE' as const;
        const engine = PAID[map];
        if (engine && !engine.rejected()) return engine.load(lang, { granted: map } as unknown as PaidMapPermit, pending.signal);
        return null;
      };
      try {
        const sdk = await Promise.race([paid(), deadline]);
        if (sdk === 'NONE') throw new Error('No map for crawlers');
        if (sdk) return sdk;
      } catch (error) {
        if (error instanceof Error && error.message === 'No map for crawlers') throw error;
      }
    }
  } finally {
    clearTimeout(timer); pending.abort(); options.signal?.removeEventListener('abort', cancel);
  }
  await options.waitActive?.();
  if (!active()) throw new Error('Inactive map');
  const fallback = (async () => { const { openEngine } = await import('./openEngine'); return openEngine.load(lang); })();
  let freeTimer: ReturnType<typeof setTimeout> | undefined;
  try {
    return await Promise.race([fallback, new Promise<never>((_, reject) => { freeTimer = setTimeout(() => reject(new Error('Free map deadline')), 9000); })]);
  } finally { clearTimeout(freeTimer); }
}

/** 띄워 둔 유료 지도를 더는 쓸 수 없을 때 알린다. 다시 띄우면 무료 지도가 나온다. */
export function onMapRejected(listener: () => void): () => void {
  const off = Object.values(PAID).map((engine) => engine.onRejected(listener));
  return () => off.forEach((run) => run());
}
