/* eslint-disable @typescript-eslint/no-explicit-any */
// 네이버 Maps(Web Dynamic Map) SDK 로더. 키는 리퍼러 제한이 걸린 공개값이다(seo/copy.mjs NAVER_MAP_KEY_ID).

const currentSdk = () => typeof window === 'undefined' ? undefined : (window as Window & { naver?: { maps?: any } }).naver?.maps;
const sdkLanguages = new WeakMap<any, 'ko' | 'en'>();
const sdkLoads = new WeakMap<HTMLScriptElement, Promise<any>>();
/** 인증에 실패한 SDK. 실패 콜백은 한 번만 오므로, 뒤에 붙는 지도는 여기서 바로 실패로 끝낸다. */
const rejectedSdks = new WeakSet<any>();

/** Keep the SDK for subsequent toggles; each mounted view owns its map only. */
export function loadNaverMaps(keyId: string, lang: 'ko' | 'en'): Promise<any> {
  const maps = currentSdk();
  if (maps && rejectedSdks.has(maps)) return Promise.reject(new Error('Naver Maps authentication failed'));
  if (maps && (!sdkLanguages.has(maps) || sdkLanguages.get(maps) === lang)) return Promise.resolve(maps);
  let script = document.querySelector<HTMLScriptElement>('script[src^="https://oapi.map.naver.com/openapi/v3/maps.js"]');
  if (script && new URL(script.src).searchParams.get('language') !== lang) { script.remove(); script = null; }
  if (script && sdkLoads.has(script)) return sdkLoads.get(script)!;
  const append = !script;
  script ??= document.createElement('script');
  const element = script;
  const loaded = new Promise<any>((resolve, reject) => {
    const finish = () => {
      element.removeEventListener('load', onLoad);
      element.removeEventListener('error', onError);
    };
    const onLoad = () => {
      finish();
      const sdk = currentSdk();
      if (sdk) { sdkLanguages.set(sdk, lang); resolve(sdk); }
      else { element.remove(); reject(new Error('Naver Maps SDK unavailable')); }
    };
    const onError = () => { finish(); element.remove(); reject(new Error('Naver Maps SDK load failed')); };
    element.addEventListener('load', onLoad);
    element.addEventListener('error', onError);
  });
  sdkLoads.set(element, loaded);
  if (append) {
    element.async = true;
    element.src = `https://oapi.map.naver.com/openapi/v3/maps.js?ncpKeyId=${encodeURIComponent(keyId)}&language=${lang}`;
    document.head.appendChild(element);
  }
  return loaded;
}

const authFailures = new Set<() => void>();
/** 키의 서비스 URL 에 없는 호스트이거나 이용 한도를 넘으면 SDK 가 이 콜백으로 알린다. */
export function registerNaverAuthFailure(callback: () => void) {
  authFailures.add(callback);
  (window as any).navermap_authFailure = () => {
    const sdk = currentSdk();
    if (sdk) rejectedSdks.add(sdk);
    authFailures.forEach((fail) => fail());
  };
  return () => { authFailures.delete(callback); };
}
