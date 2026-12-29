import { TURNSTILE_SITE_KEY } from '../../../seo/copy.mjs';

/** Cloudflare 가 복사 · 프록시를 막아 이 주소에서 바로 받는다 */
const SCRIPT_URL = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
/** 이 안에 확인이 끝나지 않으면 무료 지도로 넘어간다 */
const TIMEOUT_MS = 5000;

interface Turnstile {
  render(host: HTMLElement, options: Record<string, unknown>): string | undefined;
  remove(widgetId: string): void;
}
const currentTurnstile = () => (window as Window & { turnstile?: Turnstile }).turnstile;
let loading: Promise<Turnstile | undefined> | undefined;

function loadTurnstile(): Promise<Turnstile | undefined> {
  const loaded = currentTurnstile();
  if (loaded) return Promise.resolve(loaded);
  return loading ??= new Promise((resolve) => {
    const script = document.createElement('script');
    script.src = SCRIPT_URL;
    script.async = true;
    script.onload = () => resolve(currentTurnstile());
    // 다음 지도가 다시 받을 수 있게 실패는 기억하지 않는다
    script.onerror = () => { script.remove(); loading = undefined; resolve(undefined); };
    document.head.appendChild(script);
  });
}

/**
 * 이 방문이 사람이라는 1회용 확인 값(Cloudflare Turnstile, 화면에 보이지 않는 방식).
 * 받지 못하면 undefined — 서버가 무료 지도를 고른다. 한 번 쓰면 끝이라 지도를 띄울 때마다 새로 받는다.
 */
export async function visitorToken(signal?: AbortSignal): Promise<string | undefined> {
  if (signal?.aborted || !TURNSTILE_SITE_KEY) return undefined;
  let timer: ReturnType<typeof setTimeout> | undefined;
  let cancel = () => {};
  const timeout = new Promise<undefined>((resolve) => { cancel = () => resolve(undefined); timer = setTimeout(cancel, TIMEOUT_MS); signal?.addEventListener('abort', cancel, { once: true }); });
  try {
    const turnstile = await Promise.race([loadTurnstile(), timeout]);
    return !signal?.aborted && turnstile ? await askTurnstile(turnstile, timeout) : undefined;
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener('abort', cancel);
  }
}

/** 위젯을 붙여 값을 받고, 받았든 못 받았든 치운다. */
async function askTurnstile(turnstile: Turnstile, timeout: Promise<undefined>): Promise<string | undefined> {
  const host = document.body.appendChild(document.createElement('div'));
  let widgetId: string | undefined;
  try {
    const answer = new Promise<string | undefined>((resolve) => {
      const giveUp = () => resolve(undefined);
      widgetId = turnstile.render(host, {
        sitekey: TURNSTILE_SITE_KEY,
        retry: 'never',
        callback: resolve,
        // true 를 돌려주면 실패를 콘솔 오류로 남기지 않는다
        'error-callback': () => { giveUp(); return true; },
        'timeout-callback': giveUp,
        'unsupported-callback': giveUp,
      });
    });
    return await Promise.race([answer, timeout]);
  } catch {
    return undefined;
  } finally {
    if (widgetId) turnstile.remove(widgetId);
    host.remove();
  }
}
