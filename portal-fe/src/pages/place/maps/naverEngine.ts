import { NAVER_MAP_KEY_ID } from '../../../seo/copy.mjs';
import type { MapLang, MapSdk, PaidMapEngine } from './mapEngine';

/** 네이버 Maps(Web Dynamic Map). 월 무료 구간을 넘으면 요금이 붙는다. */
const SDK_URL = 'https://oapi.map.naver.com/openapi/v3/maps.js';

type NaverWindow = Window & { naver?: { maps?: MapSdk }; navermap_authFailure?: () => void };
const currentSdk = () => (typeof window === 'undefined' ? undefined : (window as NaverWindow).naver?.maps);
const sdkLanguages = new WeakMap<MapSdk, MapLang>();
type SdkLoad = { promise: Promise<MapSdk>; users: number; cancel: () => void };
const sdkLoads = new WeakMap<HTMLScriptElement, SdkLoad>();
/** 인증에 실패한 SDK. 실패 콜백은 한 번만 오므로 기억해 둔다. */
const rejectedSdks = new WeakSet<MapSdk>();
let failed = false;
const rejections = new Set<() => void>();

/** Cancel a consumer without rejecting an SDK another visible map still needs. */
function consume(load: SdkLoad, signal?: AbortSignal): Promise<MapSdk> {
  load.users++;
  return new Promise((resolve, reject) => {
    let settled = false;
    const finish = () => {
      if (settled) return false;
      settled = true; load.users--; signal?.removeEventListener('abort', abort); return true;
    };
    const abort = () => {
      if (!finish()) return;
      if (!load.users) load.cancel();
      reject(new Error('Cancelled map'));
    };
    signal?.addEventListener('abort', abort, { once: true });
    load.promise.then(sdk => { if (finish()) resolve(sdk); }, error => { if (finish()) reject(error); });
    if (signal?.aborted) abort();
  });
}

export const naverEngine: PaidMapEngine = {
  /** SDK 는 페이지에 하나를 두고 다시 쓴다. 지도의 수명은 띄운 화면이 정한다. */
  load(lang, _permit, signal) {
    if (signal?.aborted) return Promise.reject(new Error('Cancelled map'));
    if (failed) return Promise.reject(new Error('Naver Maps unavailable'));
    const maps = currentSdk();
    if (maps && (!sdkLanguages.has(maps) || sdkLanguages.get(maps) === lang)) return Promise.resolve(maps);
    let script = document.querySelector<HTMLScriptElement>(`script[src^="${SDK_URL}"]`);
    if (script && new URL(script.src).searchParams.get('language') !== lang) { script.remove(); script = null; }
    if (script && sdkLoads.has(script)) return consume(sdkLoads.get(script)!, signal);
    const append = !script;
    script ??= document.createElement('script');
    const element = script;
    let cancel = () => {};
    const loaded = new Promise<MapSdk>((resolve, reject) => {
      const timer = setTimeout(() => onError(), 5000);
      const finish = () => {
        clearTimeout(timer);
        element.removeEventListener('load', onLoad);
        element.removeEventListener('error', onError);
      };
      const onLoad = () => {
        finish();
        const sdk = currentSdk();
        if (sdk && !failed) { sdkLanguages.set(sdk, lang); resolve(sdk); }
        else { failed = true; element.remove(); reject(new Error('Naver Maps SDK unavailable')); }
      };
      const onError = () => { failed = true; finish(); element.remove(); reject(new Error('Naver Maps SDK load failed')); };
      element.addEventListener('load', onLoad);
      element.addEventListener('error', onError);
      cancel = () => { finish(); element.remove(); reject(new Error('Cancelled map')); };
    });
    const shared = { promise: loaded, users: 0, cancel: () => cancel() };
    sdkLoads.set(element, shared);
    if (append) {
      element.async = true;
      // 키는 리퍼러 제한이 걸린 공개값이다
      element.src = `${SDK_URL}?ncpKeyId=${encodeURIComponent(NAVER_MAP_KEY_ID)}&language=${lang}`;
      document.head.appendChild(element);
    }
    return consume(shared, signal);
  },
  rejected: () => { const sdk = currentSdk(); return failed || Boolean(sdk && rejectedSdks.has(sdk)); },
  /** 키의 서비스 URL 에 없는 호스트이거나 콘솔에 정한 이용 한도를 넘으면 SDK 가 이 콜백으로 알린다. */
  onRejected(listener) {
    rejections.add(listener);
    (window as NaverWindow).navermap_authFailure = () => {
      failed = true;
      const sdk = currentSdk();
      if (sdk) rejectedSdks.add(sdk);
      rejections.forEach((run) => run());
    };
    return () => { rejections.delete(listener); };
  },
};
