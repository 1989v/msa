import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { AdministrativeRegion, Attraction, AttractionQuery } from '../../../api/placeApi';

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
// 지도 로더만 바꾼다 — 키가 비면 지도 effect 가 키 검사에서 빠져 「미호출」이 저절로 통과하므로 키는 값을 준다
vi.mock('../placeMap', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../placeMap')>()),
  mountPlaceMap: vi.fn(),
  placeMapEnabled: vi.fn(),
}));
vi.mock('../../../components/favorite/FavoriteButton', () => ({
  default: () => <button data-testid="fav" />,
}));
vi.mock('../../../analytics/tracker', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../../../analytics/tracker')>()),
  track: vi.fn(),
}));

import { fetchAdministrativeRegions, searchAttractions, suggestPlaces } from '../../../api/placeApi';
import { track } from '../../../analytics/tracker';
import { mountPlaceMap, placeMapEnabled, type PlaceMap } from '../placeMap';
import PlacePage, { resetPlaceSessionForTest } from '../PlacePage';
// 지도는 사람이 화면을 만진 뒤에 부른다
Object.defineProperty(navigator, 'userActivation', { configurable: true, value: { hasBeenActive: true } });

const MOBILE_QUERY = '(max-width: 899.98px)';

const item = (id: string): Attraction => ({
  id, contentId: id, lang: 'ko', title: `관광지 ${id}`, category: 'nature', areaCode: null,
  address: null, latitude: 37.5, longitude: 127, imageUrl: null, tel: null, overview: null,
  distanceKm: null, position: 0,
});

function respond(q: AttractionQuery) {
  const prefix = q.parking ? 'p' : 'a';
  return Promise.resolve({
    searchId: 's',
    attractions: [item(`${prefix}-1`), item(`${prefix}-2`), item(`${prefix}-3`)],
    totalElements: 3,
    totalPages: 1,
    currentPage: q.page ?? 0,
    attributeFacets: null,
  });
}

/*
 * matchMedia 대역 — 쿼리마다 mql 하나, 같은 쿼리에는 같은 객체(useMediaQuery 가 초기값과 effect 에서 두 번 부른다).
 * MOBILE_QUERY 만 mobile 값을 갖고, 폭 전환은 matches 를 바꾼 뒤 보관한 리스너를 부른다.
 */
type Mql = { matches: boolean; media: string; listeners: Set<() => void>; addEventListener: unknown; removeEventListener: unknown };
let mqls: Map<string, Mql>;
function stubMedia(mobile: boolean) {
  mqls = new Map();
  window.matchMedia = vi.fn().mockImplementation((query: string) => {
    let mql = mqls.get(query);
    if (!mql) {
      const listeners = new Set<() => void>();
      mql = {
        matches: query === MOBILE_QUERY ? mobile : false,
        media: query,
        listeners,
        addEventListener: (_: string, fn: () => void) => listeners.add(fn),
        removeEventListener: (_: string, fn: () => void) => listeners.delete(fn),
      };
      mqls.set(query, mql);
    }
    return mql;
  }) as unknown as typeof window.matchMedia;
}
function setMobile(mobile: boolean) {
  const mql = mqls.get(MOBILE_QUERY)!;
  mql.matches = mobile;
  act(() => mql.listeners.forEach((fn) => fn()));
}

const pin = () => ({ setClassName() {}, setText() {}, setPosition() {}, setZIndex() {}, setVisible() {}, remove() {} });
const fakeMap = (): PlaceMap => ({
  zoom: () => 10, setView() {}, moveTo() {}, fit() {}, view: () => null, on: () => () => {}, onUserMove: () => () => {}, addPin: pin,
});

function renderPage(path = '/place') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <PlacePage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

const calls = () => vi.mocked(searchAttractions).mock.calls.map(([q]) => q);
const loads = () => vi.mocked(mountPlaceMap).mock.calls.length;
const body = () => document.querySelector('.place-body')!;
const listCol = () => document.querySelector('.place-list-col')!;
const mapToggle = () => document.querySelector<HTMLButtonElement>('.place-view-toggle');
const requestMap = () => { const toggle = screen.queryByRole('button', { name: '지도 보기' }); if (toggle) fireEvent.click(toggle); fireEvent.click(screen.getByRole('button', { name: '지도에서 탐색' })); };
const filterSheet = () => screen.queryByRole('dialog', { name: '필터' });
const openFilters = () => fireEvent.click(screen.getByRole('button', { name: /^필터( \d+)?$/ }));

beforeEach(() => {
  stubMedia(true);
  // 지도 상태로 들어갈 때 맨 위로 올린다 — jsdom 은 스크롤을 구현하지 않는다
  window.scrollTo = vi.fn() as unknown as typeof window.scrollTo;
  sessionStorage.clear();
  resetPlaceSessionForTest();
  vi.mocked(placeMapEnabled).mockReturnValue(true);
  vi.mocked(mountPlaceMap).mockReset();
  vi.mocked(mountPlaceMap).mockImplementation((_host, { onReady }) => { onReady(fakeMap()); return () => {}; });
  vi.mocked(fetchAdministrativeRegions).mockResolvedValue([]);
  vi.mocked(suggestPlaces).mockResolvedValue([]);
  vi.mocked(searchAttractions).mockReset();
  vi.mocked(searchAttractions).mockImplementation(respond);
});
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe('regional 3D map discovery', () => {
  it.each([true, false])('shows one preview before results without waiting for APIs (mobile=%s)', (mobile) => {
    stubMedia(mobile);
    vi.mocked(fetchAdministrativeRegions).mockImplementation(() => new Promise(() => {}));
    vi.mocked(searchAttractions).mockImplementation(() => new Promise(() => {}));
    renderPage();
    const directory = screen.getByRole('region', { name: '지역별 3D 관광지도' });
    expect(within(directory).getByRole('button', { name: '경주 3D 관광지도 미리보기' })).toHaveAttribute('aria-haspopup', 'dialog');
    expect(directory.nextElementSibling).toBe(body());
    expect(screen.getAllByRole('button', { name: '경주 3D 관광지도 미리보기' })).toHaveLength(1);
    expect(directory.querySelector('iframe, script, link[rel="prefetch"], link[rel="preload"]')).toBeNull();
  });

  it('keeps discovery after the automatic first-visit region selection', async () => {
    vi.mocked(fetchAdministrativeRegions).mockResolvedValue([{
      code: '11', parentCode: null, level: 'SIDO', name: '서울', nameEn: 'Seoul',
      latitude: 37.57, longitude: 126.98, attractionCount: 3,
    }]);
    renderPage();
    await waitFor(() => expect(calls().some(q => q.sidoCode === '11')).toBe(true));
    expect(screen.getByRole('region', { name: '지역별 3D 관광지도' })).toBeInTheDocument();
  });

  it('has an English counterpart even when APIs fail', async () => {
    vi.mocked(fetchAdministrativeRegions).mockRejectedValue(new Error('offline'));
    vi.mocked(searchAttractions).mockRejectedValue(new Error('offline'));
    renderPage('/en/place');
    expect(screen.getByRole('region', { name: 'Regional 3D tourism maps' })).toBeInTheDocument();
    await waitFor(() => expect(searchAttractions).toHaveBeenCalled());
    expect(screen.getByRole('button', { name: 'Preview Gyeongju 3D tourism map' })).toBeInTheDocument();
  });

  it('keeps the full directory out of ordinary landmark keyword results', async () => {
    renderPage();
    const input = screen.getByRole('combobox', { name: '관광지 검색 — 예: 궁궐, 해수욕장' });
    fireEvent.change(input, { target: { value: '경복궁' } });
    fireEvent.submit(input.closest('form')!);
    expect(screen.getByText('관광지 3D 둘러보기')).not.toBeVisible();
    expect(await screen.findByText('관광지 a-1')).toBeInTheDocument();
  });

  it('replaces discovery with the existing Gyeongju context launch after search', async () => {
    renderPage();
    const input = screen.getByRole('combobox', { name: '관광지 검색 — 예: 궁궐, 해수욕장' });
    fireEvent.change(input, { target: { value: '경주' } });
    fireEvent.submit(input.closest('form')!);
    expect(screen.queryByRole('region', { name: '지역별 3D 관광지도' })).toBeNull();
    expect(screen.getByRole('link', { name: '경주 3D 지도 열기' })).toHaveAttribute('href', '/dioramas/gyeongju/gyeongju.html');
    expect(document.querySelectorAll('a[href="/dioramas/gyeongju/gyeongju.html"]')).toHaveLength(1);
  });
});

describe('좁은 화면 listFirst (기본)', () => {
  it('retries a failed mobile map from the toggle without losing its list', async () => {
    vi.mocked(mountPlaceMap).mockImplementationOnce((_host, { onError }) => { onError(); return () => {}; });
    renderPage(); await screen.findByText('관광지 a-1');
    fireEvent.click(mapToggle()!);
    expect(loads()).toBe(0);
    fireEvent.click(screen.getByRole('button', { name: '지도에서 탐색' }));
    await waitFor(() => expect(loads()).toBe(1));
    expect(body()).toHaveClass('is-list-view');
    expect(screen.getByText('관광지 a-1')).toBeInTheDocument();
    fireEvent.click(mapToggle()!);
    await waitFor(() => expect(loads()).toBe(2));
    expect(vi.mocked(mountPlaceMap).mock.calls[1][1].freeOnly).toBe(true);
    expect(body()).toHaveClass('is-map-view');
    expect(screen.getByText('관광지 a-1')).toBeInTheDocument();
  });
  it('목록이 먼저고 지도는 숨긴 채 마운트만 한다 — 「지도 보기」 전에는 지도 스크립트를 부르지 않는다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');

    expect(body()).toHaveClass('is-list-view');
    expect(document.querySelector('.place-map')).not.toBeNull();
    expect(mapToggle()).toHaveTextContent('지도 보기');
    expect(loads()).toBe(0);
    fireEvent.pointerMove(document.body);
    fireEvent.scroll(window);
    fireEvent.keyDown(document.body, { key: 'Tab' });
    expect(loads()).toBe(0);

    fireEvent.click(mapToggle()!);
    expect(loads()).toBe(0);
    fireEvent.click(screen.getByRole('button', { name: '지도에서 탐색' }));
    await waitFor(() => expect(loads()).toBe(1));
    expect(body()).toHaveClass('is-map-view');
    expect(mapToggle()).toHaveTextContent('목록 보기');
  });

  it('지도 상태의 결과는 같은 목록 칸에 패널 클래스를 단 것이다 — 카드는 하나씩만 있다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    fireEvent.click(mapToggle()!);

    expect(listCol()).toHaveClass('place-results-panel');
    expect(document.querySelectorAll('.place-list-col')).toHaveLength(1);
    const ids = Array.from(document.querySelectorAll('[id^=place-card-]')).map((el) => el.id);
    expect(ids).toEqual(['place-card-a-1', 'place-card-a-2', 'place-card-a-3']);

    fireEvent.click(mapToggle()!);
    expect(listCol()).not.toHaveClass('place-results-panel');
    expect(body()).toHaveClass('is-list-view');
  });

  it('전환 버튼은 바닥글 바로 앞 형제가 아니다 — 바닥글 앞 요소가 받는 여백이 고정 버튼을 띄우지 않게', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    const beforeFooter = () => document.querySelector('.site-footer')!.previousElementSibling;

    expect(beforeFooter()).not.toBe(mapToggle());
    fireEvent.click(mapToggle()!);
    expect(mapToggle()).toHaveTextContent('목록 보기');
    expect(beforeFooter()).not.toBe(mapToggle());
  });

  it('지도 보기 → 목록 보기 → 지도 보기 왕복에도 지도 스크립트는 한 번, 질의·계측은 그대로', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    await waitFor(() => expect(vi.mocked(track).mock.calls.some(([a]) => a === 'SEARCH')).toBe(true));
    const searches = calls().length;
    const tracked = vi.mocked(track).mock.calls.length;

    fireEvent.click(mapToggle()!);
    expect(loads()).toBe(0);
    fireEvent.click(screen.getByRole('button', { name: '지도에서 탐색' }));
    await waitFor(() => expect(loads()).toBe(1));
    fireEvent.click(mapToggle()!);
    fireEvent.click(mapToggle()!);
    await act(async () => {});

    expect(loads()).toBe(1);
    expect(calls()).toHaveLength(searches);
    expect(vi.mocked(track).mock.calls).toHaveLength(tracked);
  });

  it('지도 키가 없으면 전환 버튼을 그리지 않는다', async () => {
    vi.mocked(placeMapEnabled).mockReturnValue(false);
    renderPage();
    await screen.findByText('관광지 a-1');
    expect(mapToggle()).toBeNull();
  });

  it('필터 시트에서 꺼진 지도 오버레이 칩을 누르면 지도 상태로 가고 시트를 닫는다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    openFilters();
    const sheet = await screen.findByRole('dialog', { name: '필터' });

    fireEvent.click(within(sheet).getByRole('button', { name: '음식' }));
    expect(filterSheet()).toBeNull();
    expect(body()).toHaveClass('is-map-view');
    expect(loads()).toBe(0);
    requestMap();
    await waitFor(() => expect(loads()).toBe(1));
  });

  it('지도 상태에서 누르거나 오버레이를 끄는 클릭은 값만 바꾸고 시트를 열어 둔다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    fireEvent.click(mapToggle()!);
    openFilters();
    const sheet = await screen.findByRole('dialog', { name: '필터' });
    const food = within(sheet).getByRole('button', { name: '음식' });

    fireEvent.click(food);
    expect(filterSheet()).not.toBeNull();
    expect(food).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(food);
    expect(filterSheet()).not.toBeNull();
    expect(food).toHaveAttribute('aria-pressed', 'false');
  });

  it('지도 키가 없으면 오버레이 칩은 값만 바꾸고 목록 상태를 지킨다', async () => {
    vi.mocked(placeMapEnabled).mockReturnValue(false);
    renderPage();
    await screen.findByText('관광지 a-1');
    openFilters();
    const sheet = await screen.findByRole('dialog', { name: '필터' });
    const food = within(sheet).getByRole('button', { name: '음식' });

    fireEvent.click(food);
    expect(food).toHaveAttribute('aria-pressed', 'true');
    expect(body()).toHaveClass('is-list-view');
    expect(mapToggle()).toBeNull();
  });

  it('넓은 화면으로 갔다 돌아와도 지도 스크립트를 다시 부르지 않고 목록/지도 상태를 지킨다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    fireEvent.click(mapToggle()!);
    expect(loads()).toBe(0);
    fireEvent.click(screen.getByRole('button', { name: '지도에서 탐색' }));
    await waitFor(() => expect(loads()).toBe(1));

    setMobile(false);
    await act(async () => {});
    setMobile(true);
    await act(async () => {});

    expect(loads()).toBe(1);
    expect(body()).toHaveClass('is-map-view');
  });

  it('목록 상태에서 넓어져도 직접 지도 보기를 누르기 전에는 부르지 않고, 좁아지면 목록으로 돌아온다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    expect(loads()).toBe(0);

    setMobile(false);
    expect(loads()).toBe(0);
    requestMap();
    await waitFor(() => expect(loads()).toBe(1));
    setMobile(true);
    await act(async () => {});

    expect(loads()).toBe(1);
    expect(body()).toHaveClass('is-list-view');
  });
});

describe('좁은 화면 mapSplit', () => {
  it('주소로 지도 분할 화면을 열어도 직접 요청한 뒤 한 번 부르고 전환 버튼이 없다', async () => {
    renderPage('/place?layout=mapSplit');
    await screen.findByText('관광지 a-1');
    expect(loads()).toBe(0);
    requestMap();
    await waitFor(() => expect(loads()).toBe(1));
    expect(mapToggle()).toBeNull();
    expect(body()).toHaveClass('is-map-split');
  });

  it('변형이 달라도 목록 질의는 같다', async () => {
    renderPage('/place?layout=mapSplit');
    await screen.findByText('관광지 a-1');
    const split = calls()[0];
    cleanup();
    vi.mocked(searchAttractions).mockClear();

    renderPage('/place?layout=listFirst');
    await screen.findByText('관광지 a-1');
    expect(calls()[0]).toEqual(split);
  });

  it('layout 은 계측 screenRef·canonical 에 실리지 않는다', async () => {
    renderPage('/place?layout=mapSplit');
    await screen.findByText('관광지 a-1');
    await waitFor(() => expect(vi.mocked(track).mock.calls.length).toBeGreaterThan(0));

    for (const [, payload] of vi.mocked(track).mock.calls) {
      expect(JSON.stringify(payload)).not.toMatch(/layout|mapSplit/);
    }
    expect(document.querySelector('link[rel="canonical"]')?.getAttribute('href')).not.toMatch(/layout/);
  });
});

describe('넓은 화면', () => {
  it('?layout 을 무시하고 직접 지도 보기를 누른 뒤 부른다 — 전환 버튼·변형 클래스 없음', async () => {
    stubMedia(false);
    renderPage('/place?layout=listFirst');
    await screen.findByText('관광지 a-1');
    expect(loads()).toBe(0);
    requestMap();
    await waitFor(() => expect(loads()).toBe(1));
    expect(mapToggle()).toBeNull();
    expect(body()).not.toHaveClass('is-list-view');
    expect(body()).not.toHaveClass('is-map-view');
    // 넓은 화면도 필터 한 줄이다 — 첫 결과를 필터 벽 아래로 밀지 않는다
    expect(document.querySelector('.place-filter-bar')).not.toBeNull();
  });

  it('필터 한 줄만 그리고 나머지 칩은 「필터」를 열기 전에는 없다 — 열면 가운데 다이얼로그', async () => {
    stubMedia(false);
    renderPage();
    await screen.findByText('관광지 a-1');
    const bar = document.querySelector('.place-filter-bar') as HTMLElement;
    expect(Array.from(bar.querySelectorAll('.place-chip')).map((b) => b.textContent)).toEqual(['전체', '자연', '행사']);
    expect(document.querySelector('.place-attr-chip')).toBeNull();
    expect(document.querySelector('[data-category]')).toBeNull();
    expect(document.querySelector('.place-chip.overlay')).toBeNull();
    expect(screen.queryByRole('group', { name: '방문 정보 필터' })).toBeNull();
    expect(filterSheet()).toBeNull();

    openFilters();
    const dialog = screen.getByRole('dialog', { name: '필터' });
    expect(dialog).toHaveClass('kh-sheet--dialog');
    expect(dialog).toHaveClass('place-filter-sheet');
    expect(within(dialog).getByRole('group', { name: '방문 정보 필터' })).toBeInTheDocument();
    expect(within(dialog).getByRole('button', { name: '역사' })).toBeInTheDocument();
    expect(within(dialog).getByRole('button', { name: '숙박' })).toHaveClass('overlay');
  });

  it('지도 오버레이 칩을 켜면 다이얼로그를 닫는다 — 켠 값은 남는다', async () => {
    stubMedia(false);
    renderPage();
    await screen.findByText('관광지 a-1');
    openFilters();
    fireEvent.click(within(screen.getByRole('dialog', { name: '필터' })).getByRole('button', { name: '숙박' }));
    expect(filterSheet()).toBeNull();

    openFilters();
    expect(within(screen.getByRole('dialog', { name: '필터' })).getByRole('button', { name: '숙박' })).toHaveAttribute(
      'aria-pressed',
      'true',
    );
  });
});

/*
 * 두 폭이 같은 코드(필터 한 줄·시트)를 탄다. 같은 클릭의 결과가 두 폭에서 같은지 보고, 기대 리터럴로도 고정한다 —
 * 두 폭이 같은 핸들러를 타므로 상대 비교만으로는 핸들러가 다른 trigger 를 심어도 빨강이 나지 않는다.
 * 판정 근거는 화면이 보낸 질의(`searchAttractions` 대역 인자)와 계측 대역(`track`)이 받은 SEARCH payload 다.
 */
describe('넓은/좁은 짝 — 같은 클릭은 같은 질의·계측을 낸다', () => {
  const seoul: AdministrativeRegion = {
    code: '11', parentCode: null, level: 'SIDO', name: '서울특별시', nameEn: 'Seoul', latitude: 37.56, longitude: 126.97, attractionCount: 4321,
  };
  const jongno: AdministrativeRegion = {
    code: '11110', parentCode: '11', level: 'SIGUNGU', name: '종로구', nameEn: 'Jongno-gu', latitude: 37.57, longitude: 126.98, attractionCount: 300,
  };
  const lastSearch = () => vi.mocked(track).mock.calls.filter(([a]) => a === 'SEARCH').at(-1)![1].payload;

  /** 넓은 화면·좁은 화면 차례로 같은 조작을 하고 마지막 SEARCH payload·질의와 연 시트의 class 를 모은다 */
  const both = async (operate: () => Promise<HTMLElement | null>) => {
    const out: { payload: unknown; query: AttractionQuery; sheetClass: string | null }[] = [];
    for (const mobile of [false, true]) {
      stubMedia(mobile);
      vi.mocked(track).mockClear();
      vi.mocked(searchAttractions).mockClear();
      renderPage();
      await screen.findByText('관광지 a-1');
      const sheet = await operate();
      out.push({ payload: lastSearch(), query: calls().at(-1)!, sheetClass: sheet?.className ?? null });
      cleanup();
    }
    return out;
  };
  const inFilters = async () => {
    openFilters();
    return screen.findByRole('dialog', { name: '필터' });
  };

  it('속성 칩 — trigger attribute · changed [attributes, page] · 질의 parking YES', async () => {
    const [wide, narrow] = await both(async () => {
      const sheet = await inFilters();
      fireEvent.click(within(sheet).getByRole('button', { name: /^주차 가능/ }));
      await screen.findByText('관광지 p-1');
      await waitFor(() => expect(lastSearch()).toMatchObject({ attributes: ['parking'] }));
      return sheet;
    });
    for (const r of [wide, narrow]) {
      expect(r.payload).toMatchObject({ trigger: 'attribute', changed: ['attributes', 'page'], attributes: ['parking'] });
      expect(r.query).toMatchObject({ parking: 'YES', page: 0 });
    }
    expect(wide.payload).toEqual(narrow.payload);
    expect(wide.sheetClass).toContain('kh-sheet--dialog');
    expect(narrow.sheetClass).not.toContain('kh-sheet--dialog');
  });

  it('분류 칩(한 줄) — trigger category · changed [category, listEventStatus, page] · 질의 category nature', async () => {
    const [wide, narrow] = await both(async () => {
      const bar = document.querySelector('.place-filter-bar') as HTMLElement;
      fireEvent.click(within(bar).getByRole('button', { name: '자연' }));
      await waitFor(() => expect(lastSearch()).toMatchObject({ category: 'nature' }));
      return null;
    });
    for (const r of [wide, narrow]) {
      expect(r.payload).toMatchObject({ trigger: 'category', changed: ['category', 'listEventStatus', 'page'], category: 'nature' });
      expect(r.query).toMatchObject({ category: 'nature', page: 0 });
    }
    expect(wide.payload).toEqual(narrow.payload);
  });

  it('행사 상태 칩 — trigger eventStatus · changed [listEventStatus, page] · 질의 festival WEEKEND', async () => {
    const [wide, narrow] = await both(async () => {
      const bar = document.querySelector('.place-filter-bar') as HTMLElement;
      fireEvent.click(within(bar).getByRole('button', { name: '행사' }));
      await waitFor(() => expect(lastSearch()).toMatchObject({ category: 'festival' }));
      const sheet = await inFilters();
      fireEvent.click(within(within(sheet).getByRole('group', { name: '행사 상태' })).getByRole('button', { name: '이번 주말' }));
      await waitFor(() => expect(calls().at(-1)).toMatchObject({ eventStatus: 'WEEKEND' }));
      await waitFor(() => expect(lastSearch()).toMatchObject({ trigger: 'eventStatus' }));
      return sheet;
    });
    for (const r of [wide, narrow]) {
      expect(r.payload).toMatchObject({ trigger: 'eventStatus', changed: ['listEventStatus', 'page'], category: 'festival' });
      expect(r.query).toMatchObject({ category: 'festival', eventStatus: 'WEEKEND', page: 0 });
    }
    expect(wide.payload).toEqual(narrow.payload);
  });

  it('지역 시트 — 트리거 → 시군구 행: trigger region · changed [sidoCode, sigunguCode] · 질의 11/110', async () => {
    vi.mocked(fetchAdministrativeRegions).mockImplementation(({ level }) =>
      Promise.resolve(level === 'SIDO' ? [seoul] : [jongno]),
    );
    const [wide, narrow] = await both(async () => {
      // 첫 진입 자동 선택(서울)이 끝난 뒤
      await waitFor(() => expect(calls().at(-1)).toMatchObject({ sidoCode: '11' }));
      fireEvent.click(await screen.findByRole('button', { name: /^지역 선택: 서울특별시/ }));
      const sheet = await screen.findByRole('dialog', { name: '지역 선택' });
      fireEvent.click(await within(sheet).findByRole('button', { name: /^종로구/ }));
      await waitFor(() => expect(lastSearch()).toMatchObject({ sigungu: '110' }));
      return sheet;
    });
    for (const r of [wide, narrow]) {
      expect(r.payload).toMatchObject({ trigger: 'region', changed: ['sidoCode', 'sigunguCode'], sido: '11', sigungu: '110' });
      expect(r.query).toMatchObject({ sidoCode: '11', sigunguCode: '110', page: 0 });
    }
    expect(wide.payload).toEqual(narrow.payload);
    expect(wide.sheetClass).toContain('kh-sheet--dialog');
    expect(narrow.sheetClass).not.toContain('kh-sheet--dialog');
  });
});

describe('좁은 화면 필터 한 줄', () => {
  const summary = () => document.querySelector('.place-filter-summary');

  it('분류 칩은 전체·자연·행사 셋이고 나머지는 「필터」 시트에 있다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    const bar = document.querySelector('.place-filter-bar')!;
    expect(Array.from(bar.querySelectorAll('.place-chip')).map((b) => b.textContent)).toEqual(['전체', '자연', '행사']);
    expect(document.querySelector('.place-attr-chip')).toBeNull();
    expect(screen.getByRole('button', { name: '필터' })).toBeInTheDocument();
    expect(summary()).toBeNull();

    openFilters();
    const sheet = await screen.findByRole('dialog', { name: '필터' });
    expect(within(sheet).getByRole('button', { name: '역사' })).toBeInTheDocument();
    expect(sheet.querySelectorAll('.place-attr-chip').length).toBeGreaterThan(0);
  });

  it('「필터 N」과 요약 줄은 같은 조건 목록이다 — 분류·속성은 세고 검색어는 세지 않는다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    const bar = document.querySelector('.place-filter-bar')!;

    fireEvent.click(within(bar as HTMLElement).getByRole('button', { name: '자연' }));
    expect(screen.getByRole('button', { name: '필터 1' })).toBeInTheDocument();
    expect(summary()).toHaveTextContent('자연');

    openFilters();
    const sheet = await screen.findByRole('dialog', { name: '필터' });
    fireEvent.click(within(sheet).getByRole('button', { name: /^주차 가능/ }));
    expect(screen.getByRole('button', { name: '필터 2' })).toBeInTheDocument();
    expect(summary()!.textContent).toBe('자연 · 주차 가능');

    fireEvent.change(screen.getByRole('combobox', { name: '관광지 검색 — 예: 궁궐, 해수욕장' }), { target: { value: '궁궐' } });
    fireEvent.click(screen.getByRole('button', { name: '검색' }));
    expect(screen.getByRole('button', { name: '필터 2' })).toBeInTheDocument();
  });

  it('시트 안 속성 칩은 기존과 같은 질의·계측을 내고, 누른 뒤 포커스가 그 칩에 남는다', async () => {
    renderPage();
    await screen.findByText('관광지 a-1');
    openFilters();
    const sheet = await screen.findByRole('dialog', { name: '필터' });
    const parking = within(sheet).getByRole('button', { name: /^주차 가능/ });

    parking.focus();
    fireEvent.click(parking);
    await screen.findByText('관광지 p-1');

    expect(calls().at(-1)).toMatchObject({ parking: 'YES', page: 0 });
    await waitFor(() => {
      const last = vi.mocked(track).mock.calls.filter(([a]) => a === 'SEARCH').at(-1)!;
      expect(last[1].payload).toMatchObject({ trigger: 'attribute', changed: ['attributes', 'page'] });
    });
    expect(document.activeElement).toBe(parking);
  });
});

describe('카드 사진 우선순위 · 랜드마크', () => {
  const TONG = 'https://tong.visitkorea.or.kr/cms/resource/';
  // 첫 카드는 사진이 없다 — eager 는 카드 순번이 아니라 사진 순번으로 센다
  beforeEach(() => {
    vi.mocked(searchAttractions).mockImplementation((q) =>
      Promise.resolve({
        searchId: 's',
        attractions: [
          item('n-0'),
          { ...item('n-1'), imageUrl: `${TONG}1.jpg` },
          { ...item('n-2'), thumbnailUrl: `${TONG}2-thumb.jpg`, imageUrl: `${TONG}2.jpg` },
          { ...item('n-3'), imageUrl: `${TONG}3.jpg` },
          { ...item('n-4'), imageUrl: `${TONG}4.jpg` },
        ],
        totalElements: 5,
        totalPages: 1,
        currentPage: q.page ?? 0,
        attributeFacets: null,
      }),
    );
  });

  for (const mobile of [true, false]) {
    it(`${mobile ? '좁은' : '넓은'} 화면 — 문서 전체 eager 는 사진 있는 앞 두 카드뿐이고 fetchpriority=high, 카드 사진은 전부 88×88`, async () => {
      stubMedia(mobile);
      renderPage();
      await screen.findByText('관광지 n-4');

      const eager = Array.from(document.querySelectorAll('img[loading="eager"]'));
      expect(eager).toHaveLength(2);
      expect(eager.map((img) => img.closest('a')?.id)).toEqual(['place-card-n-1', 'place-card-n-2']);
      for (const img of eager) expect(img).toHaveAttribute('fetchpriority', 'high');
      expect(document.querySelectorAll('img[fetchpriority]')).toHaveLength(2);

      const cardImgs = Array.from(document.querySelectorAll('img.place-card-img'));
      expect(cardImgs).toHaveLength(4);
      for (const img of cardImgs) {
        expect(img).toHaveAttribute('width', '88');
        expect(img).toHaveAttribute('height', '88');
      }
      for (const img of cardImgs.slice(2)) expect(img).toHaveAttribute('loading', 'lazy');
      expect(document.querySelector('#place-card-n-0 div.place-card-img-empty')).not.toBeNull();
    });

    it(`${mobile ? '좁은' : '넓은'} 화면 — <main> 은 하나이고 결과 본문을 품으며 바닥글은 밖이다`, async () => {
      stubMedia(mobile);
      renderPage();
      await screen.findByText('관광지 n-4');

      const mains = document.querySelectorAll('main');
      expect(mains).toHaveLength(1);
      expect(mains[0]).toHaveClass('place-body');
      expect(mains[0].querySelector('#place-card-n-1')).not.toBeNull();
      expect(mains[0].querySelector('footer')).toBeNull();
    });
  }
});
