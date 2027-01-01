import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { pendingForTest, resetTrackerForTest } from '../../../analytics/tracker';
import { HELD_MAX, installCafeTracking, resetCafeTrackingForTest, trackCafeScreen, trackCafeSearch, trackCafeUse } from '../cafeTracking';

let uninstall = () => {};
/** 브라우저가 만든 입력은 테스트에서 지어낼 수 없어, 창에 걸린 처리기를 받아 직접 부른다. */
function listeners() {
  const add = vi.spyOn(window, 'addEventListener');
  uninstall = installCafeTracking();
  const found = Object.fromEntries(add.mock.calls.map(([type, handler]) => [type, handler as (event: Event) => void]));
  add.mockRestore();
  return found;
}
beforeEach(() => { vi.useFakeTimers(); vi.setSystemTime(new Date('2027-01-01T03:00:00Z')); resetTrackerForTest(); resetCafeTrackingForTest(); });
afterEach(() => { uninstall(); uninstall = () => {}; resetTrackerForTest(); vi.useRealTimers(); });

it('sends nothing for a visit without input and ignores input a script made', () => {
  const on = listeners();
  expect(Object.keys(on)).toEqual(expect.arrayContaining(['pointerdown', 'keydown', 'touchstart']));
  trackCafeScreen('CAFE_HOME');
  trackCafeSearch(3);
  expect(pendingForTest()).toEqual([]);
  on.pointerdown({ isTrusted: false } as Event);
  window.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
  expect(pendingForTest()).toEqual([]);
});

it('releases what happened before the first input with the time it happened, then sends at once', () => {
  const on = listeners();
  trackCafeScreen('CAFE_DETAIL', 'v1_key');
  const opened = Date.now();
  vi.advanceTimersByTime(4000);
  on.touchstart({ isTrusted: true } as Event);
  expect(pendingForTest()).toMatchObject([{ action: 'IMPRESSION', entityType: 'PAGE', entityId: 'cafe-detail', screenType: 'CAFE_DETAIL', screenRef: 'v1_key', occurredAt: opened }]);
  trackCafeScreen('CAFE_NEARBY');
  expect(pendingForTest().map(event => [event.entityId, event.screenRef, event.occurredAt])).toEqual([['cafe-detail', 'v1_key', opened], ['cafe-nearby', '', opened + 4000]]);
});

it('keeps at most a fixed number of events while waiting for input', () => {
  const post = vi.fn<(url: string, init: RequestInit) => Promise<Response>>(() => Promise.resolve(new Response(null, { status: 202 })));
  vi.stubGlobal('fetch', post);
  try {
    const on = listeners();
    for (let index = 0; index < HELD_MAX + 5; index++) trackCafeUse('compare');
    expect(post).not.toHaveBeenCalled();
    on.keydown({ isTrusted: true } as Event);
    // 한 묶음이 차면 전송기가 바로 보낸다.
    expect(post).toHaveBeenCalledTimes(1);
    expect(post.mock.calls[0][0]).toBe('/api/v1/events');
    expect(JSON.parse(String(post.mock.calls[0][1].body)).events).toHaveLength(HELD_MAX);
    expect(pendingForTest()).toEqual([]);
  } finally { vi.unstubAllGlobals(); }
});

it('records a search as a count and a favorite or a comparison pick as the fact alone', () => {
  resetCafeTrackingForTest(true);
  trackCafeScreen('CAFE_RESULTS', 'starbucks');
  trackCafeSearch(0);
  trackCafeSearch(47);
  trackCafeUse('favorite');
  trackCafeUse('compare');
  const sent = pendingForTest();
  expect(sent.map(event => [event.action, event.entityId, event.screenType, event.screenRef, event.payload])).toEqual([
    ['IMPRESSION', 'cafe-results', 'CAFE_RESULTS', 'starbucks', undefined],
    ['SEARCH', 'cafe-search', 'CAFE_RESULTS', undefined, { results: '0', empty: 'true' }],
    ['SEARCH', 'cafe-search', 'CAFE_RESULTS', undefined, { results: '47', empty: 'false' }],
    ['CLICK', 'cafe-favorite', 'CAFE_RESULTS', undefined, undefined],
    ['CLICK', 'cafe-compare', 'CAFE_RESULTS', undefined, undefined],
  ]);
  expect(new Set(sent.map(event => event.viewId)).size).toBe(5);
  expect(sent.every(event => event.entityType === 'PAGE')).toBe(true);
});
