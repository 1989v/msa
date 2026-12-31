import type { EventAction, PageItem, ScreenType } from '../../analytics/events';
import { newViewId } from '../../analytics/identity';
import { installFlushOnLeave, track } from '../../analytics/tracker';

/**
 * 카페 화면의 행동 기록 (ADR-0095 §8).
 *
 * 화면을 누르거나 키를 누른 적이 있는 방문만 보낸다. 입력 없이 주소만 여는 자동 수집은 원장에 넣지 않는다.
 * 보내는 것은 연 화면의 종류, 상세에서 연 음료와 브랜드 목록의 브랜드(둘 다 공개 식별자), 검색을 확정했을 때의
 * 결과 개수, 비교 담기·찜을 눌렀다는 사실이다. 검색어, 위치와 고른 지역, 어떤 음료를 담거나 찜했는지는 보내지 않는다.
 */
export type CafeScreen = Extract<ScreenType, `CAFE_${string}`>;

const SCREEN_IDS: Record<CafeScreen, string> = {
  CAFE_HOME: 'cafe-home',
  CAFE_RESULTS: 'cafe-results',
  CAFE_DETAIL: 'cafe-detail',
  CAFE_NEARBY: 'cafe-nearby',
  CAFE_SAVED: 'cafe-saved',
  CAFE_MY: 'cafe-my',
  CAFE_FILTER: 'cafe-filter',
};

/** 입력 전에 붙잡아 두는 상한. 입력 없이 열어 둔 탭이 계속 쌓지 않게 한다. */
export const HELD_MAX = 20;
const INPUTS = ['pointerdown', 'keydown', 'touchstart'] as const;

let engaged = false;
let held: { action: EventAction; item: PageItem; viewId: string; at: number }[] = [];
let current: CafeScreen = 'CAFE_HOME';

function send(action: EventAction, item: PageItem): void {
  const viewId = newViewId();
  if (engaged) track(action, item, viewId);
  else if (held.length < HELD_MAX) held.push({ action, item, viewId, at: Date.now() });
}

function onInput(event: Event): void {
  // 스크립트가 만든 입력은 사람의 입력이 아니다.
  if (!event.isTrusted || engaged) return;
  engaged = true;
  const waiting = held;
  held = [];
  waiting.forEach(({ action, item, viewId, at }) => track(action, item, viewId, at));
}

/** 카페 화면이 떠 있는 동안 한 번 건다. 돌려준 함수가 걷어 낸다. */
export function installCafeTracking(): () => void {
  if (typeof window === 'undefined') return () => {};
  INPUTS.forEach(type => window.addEventListener(type, onInput, { capture: true, passive: true }));
  const uninstallFlush = installFlushOnLeave();
  return () => {
    INPUTS.forEach(type => window.removeEventListener(type, onInput, { capture: true }));
    uninstallFlush();
  };
}

/** 화면을 연 것. `ref` 는 상세의 음료 키나 브랜드 목록의 브랜드처럼 공개된 식별자만 넘긴다. */
export function trackCafeScreen(screen: CafeScreen, ref = ''): void {
  current = screen;
  send('IMPRESSION', { entityType: 'PAGE', entityId: SCREEN_IDS[screen], screenType: screen, screenRef: ref });
}

/** 검색을 확정해 결과가 나온 것. 검색어는 받지 않는다. */
export function trackCafeSearch(results: number): void {
  send('SEARCH', { entityType: 'PAGE', entityId: 'cafe-search', screenType: current, payload: { results: String(results), empty: String(results === 0) } });
}

/** 비교 담기나 찜을 누른 것. 어떤 음료인지는 받지 않는다. */
export function trackCafeUse(feature: 'compare' | 'favorite'): void {
  send('CLICK', { entityType: 'PAGE', entityId: `cafe-${feature}`, screenType: current });
}

/** 테스트 전용. `input` 을 주면 입력이 이미 있었던 방문으로 시작한다. */
export function resetCafeTrackingForTest(input = false): void {
  engaged = input;
  held = [];
  current = 'CAFE_HOME';
}
