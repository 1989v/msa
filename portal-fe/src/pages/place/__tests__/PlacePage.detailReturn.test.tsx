import { StrictMode } from 'react';
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { AdministrativeRegion, Attraction, AttractionQuery } from '../../../api/placeApi';
import type { FavoriteItem } from '../../../api/wishlistApi';

// jsdom cannot dispatch trusted browser events. Keep the real intent/visibility hook.
vi.mock('../maps/mapActivation', () => ({ isTrustedMapActivation: () => true }));

vi.mock('../../../api/placeApi', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../../../api/placeApi')>()),
  searchAttractions: vi.fn(),
  fetchAdministrativeRegions: vi.fn(),
  fetchAttraction: vi.fn(),
  suggestPlaces: vi.fn(),
}));
vi.mock('../PlaceMarketMatches', () => ({ default: () => null }));
vi.mock('../MarketPanelPreview', () => ({ default: () => null }));
vi.mock('../MarketMapBadge', () => ({ default: () => null }));
vi.mock('../placeMap', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../placeMap')>()),
  mountPlaceMap: vi.fn(), placeMapEnabled: vi.fn(),
}));
vi.mock('../../../api/wishlistApi', () => ({
  addFavorite: vi.fn(),
  removeFavorite: vi.fn(),
  fetchFavoriteKeys: vi.fn(),
  fetchFavorites: vi.fn(),
}));
vi.mock('../../../analytics/tracker', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../../../analytics/tracker')>()),
  track: vi.fn(),
}));
// FavoriteButton 은 대역이 없다 — 의도 저장과 허브 상태 저장이 실제 별 클릭에서 일어나는지가 이 파일의 요점이다

import { fetchAdministrativeRegions, fetchAttraction, searchAttractions, suggestPlaces } from '../../../api/placeApi';
import { addFavorite, fetchFavoriteKeys, removeFavorite } from '../../../api/wishlistApi';
import PlacePage, { resetPlaceSessionForTest } from '../PlacePage';
import { mountPlaceMap, placeMapEnabled, type PlaceMap } from '../placeMap';

const HUB_STATE_KEY = 'kgd.placeHubState.v1';
const MOBILE_QUERY = '(max-width: 899.98px)';

const seoul: AdministrativeRegion = {
  code: '11', parentCode: null, level: 'SIDO', name: '서울특별시', nameEn: 'Seoul', latitude: 37.56, longitude: 126.97, attractionCount: 4321,
};

const item = (id: string): Attraction => ({
  id, contentId: id, lang: 'ko', title: `관광지 ${id}`, category: 'nature', areaCode: null,
  address: null, latitude: 37.5, longitude: 127, imageUrl: null, tel: null, overview: null,
  distanceKm: null, position: 0,
});

/** 쪽마다 다른 두 관광지 — 모바일 복원이 첫 쪽에 없는 선택을 버리는지 본다 */
function respond(q: AttractionQuery) {
  const p = q.page ?? 0;
  // 주사위 보드의 후보 요청(60곳)은 목록과 이름이 겹치지 않는 곳을 준다
  const base = q.size === 60 ? 900 : p * 10;
  return Promise.resolve({
    searchId: 's', attractions: [item(String(base + 1)), item(String(base + 2))], totalElements: 60, totalPages: 3,
    currentPage: p, attributeFacets: null,
  });
}

const favoriteItem = (targetKey: string): FavoriteItem => ({
  id: 1, targetType: 'ATTRACTION', targetKey, collectionId: null, createdAt: '2026-10-09T00:00:00Z',
});

function stubMedia(mobile: boolean) {
  window.matchMedia = vi.fn().mockImplementation((query: string) => ({
    matches: query === MOBILE_QUERY ? mobile : false,
    media: query,
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
  })) as unknown as typeof window.matchMedia;
}

function renderPage({ path = '/place', strict = false, entryKey = 'results' }: { path?: string; strict?: boolean; entryKey?: string } = {}) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const tree = (
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[{ pathname: path, key: entryKey }]}>
        <PlacePage />
      </MemoryRouter>
    </QueryClientProvider>
  );
  return render(strict ? <StrictMode>{tree}</StrictMode> : tree);
}

/** 토큰은 HttpOnly 라 JS 가 못 본다 — 로그인 여부는 표시 쿠키로 본다 (ADR-0101) */
function setSession(memberId: string | null) {
  document.cookie = memberId
    ? `portal_user_id=${memberId}; Path=/`
    : 'portal_user_id=; Path=/; Max-Age=0';
}

/** 목록 요청 — 주사위 보드의 후보 요청(60곳)은 뺀다 */
const queries = () => vi.mocked(searchAttractions).mock.calls.map(([q]) => q).filter((q) => q.size !== 60);
/** 허브 상태 한 벌 — 경계 테스트는 이것에서 한 필드씩 망가뜨린다 */
const hubState = (over: Record<string, unknown> = {}) => ({
  keyword: '',
  exactFor: null,
  category: 'nature',
  attributes: [],
  areaCode: null,
  sidoCode: '11',
  sigunguCode: null,
  geo: null,
  listEventStatus: null,
  selectedId: null,
  page: 0,
  createdAt: Date.now(),
  ...over,
});
const seedHubState = (over: Record<string, unknown> = {}) =>
  sessionStorage.setItem(HUB_STATE_KEY, JSON.stringify(hubState(over)));
let savedKeys: Set<string>;

beforeEach(() => {
  stubMedia(false);
  vi.spyOn(window, 'scrollTo').mockImplementation(() => undefined);
  vi.mocked(placeMapEnabled).mockReturnValue(false);
  setSession(null);
  sessionStorage.clear();
  localStorage.clear();
  resetPlaceSessionForTest();
  savedKeys = new Set();
  vi.mocked(fetchAdministrativeRegions).mockImplementation(({ level }) =>
    Promise.resolve(level === 'SIDO' ? [seoul] : []),
  );
  vi.mocked(suggestPlaces).mockResolvedValue([]);
  vi.mocked(fetchAttraction).mockImplementation((id) => Promise.resolve(item(id)));
  vi.mocked(searchAttractions).mockImplementation(respond);
  vi.mocked(fetchFavoriteKeys).mockImplementation(() => Promise.resolve([...savedKeys]));
  vi.mocked(addFavorite).mockImplementation((_type, key) => {
    savedKeys.add(key);
    return Promise.resolve(favoriteItem(key));
  });
  vi.mocked(removeFavorite).mockResolvedValue(undefined);
});
afterEach(() => {
  vi.unstubAllGlobals();
  cleanup();
  vi.clearAllMocks();
  vi.restoreAllMocks();
  setSession(null);
  sessionStorage.clear();
});


import { writePlaceDetailReturn, readPlaceDetailReturn } from '../placeHubState';
// 지도는 사람이 화면을 만진 뒤에 부른다
Object.defineProperty(navigator, 'userActivation', { configurable: true, value: { hasBeenActive: true } });
const known = { categories: ['nature'], attributes: [], eventStatuses: [], conditionParams: [] };
function seedReturn(page = 1) {
  writePlaceDetailReturn({
    hub: { keyword: '산', exactFor: '산', keepWordsFor: null, skipConditions: null, category: 'nature', attributes: [],
      areaCode: null, sidoCode: '11', sigunguCode: null, geo: null, listEventStatus: null, selectedId: null, page },
    entryKey: 'results', path: '/place', scrollY: 420, listScrollTop: 160, focusId: `place-card-${page * 10 + 1}`,
  });
}
function captureFrames() {
  let next = 0;
  const pending = new Map<number, FrameRequestCallback>();
  vi.stubGlobal('requestAnimationFrame', (callback: FrameRequestCallback) => {
    pending.set(++next, callback);
    return next;
  });
  vi.stubGlobal('cancelAnimationFrame', (id: number) => pending.delete(id));
  return () => act(() => {
    const callbacks = [...pending.values()];
    pending.clear();
    callbacks.forEach((callback) => callback(0));
  });
}

function mockMapMarkers() {
  const clicks = new Map<string, () => void>();
  const map: PlaceMap = {
    zoom: () => 10, setView() {}, moveTo() {}, fit() {}, view: () => null, on: () => () => {}, onUserMove: () => () => {},
    addPin: ({ title, onClick }) => {
      if (onClick) clicks.set(title, onClick);
      return { setClassName() {}, setText() {}, setPosition() {}, setZIndex() {}, setVisible() {}, remove() {} };
    },
  };
  vi.mocked(placeMapEnabled).mockReturnValue(true);
  vi.mocked(mountPlaceMap).mockImplementation((_host, { onReady }) => { onReady(map); return () => {}; });
  return async (title: string) => {
    await waitFor(() => expect(clicks.has(title)).toBe(true));
    act(() => clicks.get(title)!());
  };
}

describe('detail return', () => {
  it('restores the mobile map camera only after an explicit request and keeps the map on view changes', async () => {
    stubMedia(true);
    mockMapMarkers();
    const camera = { lat: 37.52, lng: 126.91, zoom: 13 };
    seedHubState({ mobileView: 'map', mapCamera: camera });
    renderPage();
    await screen.findByText('관광지 1');
    expect(mountPlaceMap).not.toHaveBeenCalled();
    fireEvent.click(screen.queryByRole('button', { name: '지도 보기' }) ?? screen.getByRole('button', { name: '지도에서 탐색' }));
    await waitFor(() => expect(mountPlaceMap).toHaveBeenCalledOnce());
    expect(vi.mocked(mountPlaceMap).mock.calls[0][1]).toMatchObject({ center: camera, zoom: camera.zoom });
    fireEvent.click(screen.getByRole('button', { name: '목록 보기' }));
    fireEvent.click(screen.queryByRole('button', { name: '지도 보기' }) ?? screen.getByRole('button', { name: '지도에서 탐색' }));
    expect(mountPlaceMap).toHaveBeenCalledOnce();
  });

  it('restores query, desktop page, list scroll and focus in StrictMode', async () => {
    vi.spyOn(window, 'scrollTo').mockImplementation(() => undefined);
    seedReturn(); renderPage({ strict: true });
    const card = (await screen.findByText('관광지 11')).closest('a')!;
    await waitFor(() => expect(document.activeElement).toBe(card));
    expect(queries()[0]).toMatchObject({ keyword: '산', category: 'nature', sidoCode: '11', page: 1, exact: true });
    expect(document.querySelector('.place-list')?.scrollTop).toBe(160);
    expect(window.scrollTo).toHaveBeenCalledWith(0, 420);
    expect(screen.queryByRole('complementary', { name: '관광지 11' })).toBeNull();
  });
  it('rebuilds mobile pages before restoring a later card', async () => {
    stubMedia(true); vi.spyOn(window, 'scrollTo').mockImplementation(() => undefined);
    seedReturn(2); renderPage({ strict: true });
    const card = (await screen.findByText('관광지 21')).closest('a')!;
    await waitFor(() => expect(document.activeElement).toBe(card));
    expect(screen.getByText('관광지 1')).toBeTruthy();
    expect(screen.getByText('관광지 11')).toBeTruthy();
    expect(queries().map((q) => q.page)).toEqual([0, 1, 2]);
  });
  it('saves context on detail navigation and returns focus on panel dismissal', async () => {
    seedReturn(0); renderPage();
    const card = (await screen.findByText('관광지 1')).closest('a')!;
    fireEvent.click(card);
    const link = await screen.findByRole('link', { name: '상세 페이지 열기' });
    link.addEventListener('click', (event) => event.preventDefault());
    fireEvent.click(link);
    expect(readPlaceDetailReturn('results', '/place', known)).toMatchObject({ hub: { keyword: '산', page: 0, selectedId: null }, focusId: 'place-card-1' });
    fireEvent.click(screen.getByRole('button', { name: '닫기' }));
    await waitFor(() => expect(document.activeElement).toBe(card));
  });
  it('does not return to an old card after opening a map marker', async () => {
    const clickMarker = mockMapMarkers();
    seedHubState(); renderPage();
    const card = (await screen.findByText('관광지 1')).closest('a')!;
    expect(mountPlaceMap).not.toHaveBeenCalled();
    fireEvent.click(screen.queryByRole('button', { name: '지도 보기' }) ?? screen.getByRole('button', { name: '지도에서 탐색' }));
    await waitFor(() => expect(mountPlaceMap).toHaveBeenCalledOnce());
    fireEvent.click(card);
    await screen.findByRole('complementary', { name: '관광지 1' });
    fireEvent.click(screen.getByRole('button', { name: '닫기' }));
    await waitFor(() => expect(document.activeElement).toBe(card));
    const flushFrames = captureFrames();
    const input = document.querySelector<HTMLInputElement>('.place-search-input')!;
    input.focus();
    await clickMarker('관광지 2');
    await screen.findByRole('complementary', { name: '관광지 2' });
    fireEvent.click(screen.getByRole('button', { name: '닫기' }));
    flushFrames();
    expect(document.activeElement).toBe(input);
  });
  it('does not return to an old card after opening an attraction suggestion', async () => {
    seedHubState(); renderPage();
    const card = (await screen.findByText('관광지 1')).closest('a')!;
    fireEvent.click(card);
    await screen.findByRole('complementary', { name: '관광지 1' });
    fireEvent.click(screen.getByRole('button', { name: '닫기' }));
    await waitFor(() => expect(document.activeElement).toBe(card));
    vi.mocked(suggestPlaces).mockResolvedValue([{
      type: 'ATTRACTION', id: '2', title: '추천 관광지', latitude: 37.5, longitude: 127,
      regionLevel: null, category: 'nature',
    }]);
    const input = document.querySelector<HTMLInputElement>('.place-search-input')!;
    input.focus(); fireEvent.change(input, { target: { value: '추천' } });
    fireEvent.click(await screen.findByRole('option'));
    await screen.findByRole('complementary', { name: '관광지 2' });
    const flushFrames = captureFrames();
    fireEvent.click(screen.getByRole('button', { name: '닫기' }));
    flushFrames();
    expect(document.activeElement).toBe(input);
  });
  it('cancels a pending card focus return before another map detail opens', async () => {
    const clickMarker = mockMapMarkers();
    seedHubState(); renderPage();
    const card = (await screen.findByText('관광지 1')).closest('a')!;
    expect(mountPlaceMap).not.toHaveBeenCalled();
    fireEvent.click(screen.queryByRole('button', { name: '지도 보기' }) ?? screen.getByRole('button', { name: '지도에서 탐색' }));
    await waitFor(() => expect(mountPlaceMap).toHaveBeenCalledOnce());
    fireEvent.click(card);
    await screen.findByRole('complementary', { name: '관광지 1' });
    const flushFrames = captureFrames();
    fireEvent.click(screen.getByRole('button', { name: '닫기' }));
    const input = document.querySelector<HTMLInputElement>('.place-search-input')!;
    input.focus();
    await clickMarker('관광지 2');
    await screen.findByRole('complementary', { name: '관광지 2' });
    flushFrames();
    expect(document.activeElement).toBe(input);
    expect(screen.getByRole('complementary', { name: '관광지 2' })).toBeTruthy();
  });
  it('cancels the previous return when another card opens before the frame', async () => {
    seedHubState(); renderPage();
    const first = (await screen.findByText('관광지 1')).closest('a')!;
    const second = screen.getByText('관광지 2').closest('a')!;
    fireEvent.click(first);
    await screen.findByRole('complementary', { name: '관광지 1' });
    const flushFrames = captureFrames();
    fireEvent.click(screen.getByRole('button', { name: '닫기' }));
    second.focus(); fireEvent.click(second);
    await screen.findByRole('complementary', { name: '관광지 2' });
    flushFrames();
    expect(document.activeElement).toBe(second);
    fireEvent.click(screen.getByRole('button', { name: '닫기' }));
    first.focus(); flushFrames();
    expect(document.activeElement).toBe(second);
  });
  it('restarts infinite scroll after mobile restoration completes', async () => {
    stubMedia(true);
    let next: (() => void) | undefined;
    vi.stubGlobal('IntersectionObserver', vi.fn().mockImplementation((callback) => ({
      observe: (element: Element) => {
        if (element.classList.contains('place-list-sentinel')) {
          next = () => callback([{ isIntersecting: true }], { disconnect: vi.fn() });
        }
      },
      unobserve: vi.fn(), disconnect: vi.fn(),
    })));
    seedReturn(1); renderPage();
    await screen.findByText('관광지 11');
    await waitFor(() => expect(next).toBeDefined());
    next!();
    await screen.findByText('관광지 21');
    expect(queries().map((q) => q.page)).toEqual([0, 1, 2]);
    vi.unstubAllGlobals();
  });
  it('does not apply stale search context on another visit', async () => {
    seedReturn(); renderPage({ entryKey: 'fresh-visit' });
    await screen.findByText('관광지 1');
    expect(queries()[0].keyword).toBeUndefined();
  });
  it('returns mobile sheet focus to the selected result', async () => {
    stubMedia(true); seedReturn(0); renderPage();
    const card = (await screen.findByText('관광지 1')).closest('a')!;
    card.focus(); fireEvent.click(card);
    await screen.findByRole('dialog');
    fireEvent.keyDown(document, { key: 'Escape' });
    await waitFor(() => expect(document.activeElement).toBe(card));
  });
  it('keeps the login snapshot ahead of a pending detail return', async () => {
    seedReturn(); seedHubState({ keyword: '로그인', page: 0 }); renderPage();
    await screen.findByText('관광지 1'); expect(queries()[0].keyword).toBe('로그인');
  });
  it('rejects expired, malformed and mismatched detail snapshots', () => {
    seedReturn(); const key = 'kgd.placeDetailReturn.v1';
    const raw = JSON.parse(sessionStorage.getItem(key)!); raw.hub.createdAt = Date.now() - 700_000;
    sessionStorage.setItem(key, JSON.stringify(raw));
    expect(readPlaceDetailReturn('results', '/place', known)).toBeNull();
    seedReturn(); expect(readPlaceDetailReturn('unrelated', '/place', known)).toBeNull();
    expect(readPlaceDetailReturn('results', '/en/place', known)).toBeNull();
    raw.hub.createdAt = Date.now(); raw.scrollY = -1; sessionStorage.setItem(key, JSON.stringify(raw));
    expect(readPlaceDetailReturn('results', '/place', known)).toBeNull();
  });
  it.each(['/place', '/en/place'])('retries failure without rendering an empty result (%s)', async (path) => {
    vi.mocked(searchAttractions).mockRejectedValue(new Error('offline')); renderPage({ path });
    const retry = await screen.findByRole('button', { name: /검색 다시 시도|Retry search/ }, { timeout: 10_000 });
    expect(screen.getByRole('alert')).toBeTruthy();
    vi.mocked(searchAttractions).mockImplementation(respond); fireEvent.click(retry);
    await screen.findByText('관광지 1'); expect(screen.queryByRole('alert')).toBeNull();
  }, 15_000);
});
