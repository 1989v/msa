import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter, Route, Routes, useLocation, useNavigate, type Location } from 'react-router-dom';
import CafePage, { cafeMinimumRows } from '../CafePage';
import * as api from '../../../api/rankingApi';
import { cafeShortcutFallback } from '../cafeShortcuts';
import type { CafeDrink, CafeNearbyResult } from '../../../api/rankingApi';
vi.mock('../../../api/rankingApi', () => ({ fetchCafeShortcuts: vi.fn(), recordCafeShortcut: vi.fn(), fetchCafeNearbyCapability: vi.fn(), fetchCafeAreas: vi.fn(), searchCafeNearby: vi.fn(), fetchCafeDrinkNames: vi.fn(), fetchCafeComparison: vi.fn(), fetchCafeBrands: vi.fn(), fetchCafeGroups: vi.fn(), fetchCafeDrinks: vi.fn(), fetchCafeDrink: vi.fn() }));
vi.mock('../../../components/ThemeToggle', () => ({ default: () => <span>테마</span> }));
vi.mock('../../../components/Footer', () => ({ default: () => <footer>출처 안내</footer> }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
const fixture = (patch: Partial<CafeDrink> = {}): CafeDrink => ({
  drinkKey: 'key', drinkName: '바닐라라떼', brandSlug: 'a', brandName: '브랜드', menuName: '바닐라라떼', menuNameEn: null,
  sourceCategory: '커피', temperature: 'ICE', sizeLabel: 'R', volumeMl: 414, servingBasis: '공식 414ml',
  kcal: 198.4, sugarG: 15.2, caffeineMg: 5, caffeineStatus: 'DECAF', sodiumMg: null, carbsG: null,
  fatG: null, satFatG: null, proteinG: null, rawNutrition: { 카페인: '5 mg' }, priceKrw: null, priceNote: null,
  allergens: null, sourceUrl: 'https://example.com', checkedAt: '2026-10-20', notes: '기본 레시피',
  cupVolumeMl: 414, volumeSource: 'ROW', drinkGroup: '바닐라라떼', sugarPer100ml: 3.6715,
  caffeinePer100ml: 1.2077, kcalPer100ml: 47.9227, ...patch,
});
const emptyNearby: CafeNearbyResult = { basis: 'serving', sort: 'sugar', radiusKm: 1, locationKind: 'CURRENT', areaLabel: null, coverage: { status: 'SUPPORTED', reason: '', brands: [] }, storeSource: '상가정보', storeSourceAsOf: null, storeFetchedAt: '2026-10-21', projectionAsOf: '2026-10-21', mappingRuleVersion: 'v1', totalStores: 0, matchedBrands: 0, page: 0, size: 20, hasNext: false, items: [] };
function setup(path = '/cafe', props: Parameters<typeof CafePage>[0] = {}) {
  // MemoryRouter, not createMemoryRouter: the data router builds a fetch Request with jsdom's AbortSignal,
  // which Node 24's undici rejects, so every navigation silently failed in CI while passing on Node 22.
  const router = { state: { location: undefined as unknown as Location }, navigate: (_path: string) => {} };
  function LocationProbe() { router.state.location = useLocation(); router.navigate = useNavigate(); return null; }
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(<QueryClientProvider client={client}><MemoryRouter initialEntries={[path]}><LocationProbe /><Routes>
    <Route path="/cafe/search" element={<CafePage {...props} />} />
    <Route path="/cafe/filter" element={<CafePage {...props} />} />
    <Route path="/cafe/results" element={<CafePage {...props} />} />
    <Route path="/cafe" element={<CafePage {...props} />} />
    <Route path="/cafe/drink/:drinkName" element={<CafePage {...props} />} />
    <Route path="/cafe/drinks/:drinkKey" element={<CafePage {...props} />} />
  </Routes></MemoryRouter></QueryClientProvider>);
  return router;
}
beforeEach(() => {
  vi.mocked(api.fetchCafeShortcuts).mockResolvedValue({source:'COLD_START',asOf:'2026-12-04',entries:cafeShortcutFallback});
  vi.mocked(api.recordCafeShortcut).mockResolvedValue(undefined);
  vi.mocked(api.fetchCafeNearbyCapability).mockResolvedValue({ nearbyEnabled: false, reason: "SOURCE_NOT_READY", sourceAsOf: null, fetchedAt: null });
  vi.mocked(api.fetchCafeAreas).mockResolvedValue([]);
  vi.mocked(api.fetchCafeDrinkNames).mockResolvedValue([]);
  vi.mocked(api.fetchCafeComparison).mockResolvedValue([{ brandSlug: 'a', brandName: '브랜드', representative: fixture(), variants: [fixture()] }]);
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([{ brandSlug: 'a', brandName: '브랜드', count: 5, checkedAt: '2026-10-20', sourceUrls: ['https://example.com'] }]);
  vi.mocked(api.fetchCafeGroups).mockResolvedValue([{ group: '바닐라라떼', count: 5 }]);
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [fixture()], totalElements: 1, page: 0, size: 20, sizeLabels: ['R', 'Tall(톨)'] });
  vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture());
  localStorage.clear(); sessionStorage.clear();
  vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
});
afterEach(() => {vi.clearAllMocks();vi.useRealTimers();});

describe('preserved source, detail and filter behavior', () => {
  it('summarizes hundreds of menu source pages with one official site link per brand', async () => {
    vi.mocked(api.fetchCafeBrands).mockResolvedValue(['a', 'b'].map(brandSlug => ({
      brandSlug, brandName: `브랜드 ${brandSlug}`, count: 450, checkedAt: '2026-10-20',
      sourceUrls: Array.from({ length: 300 }, (_, index) => `https://${brandSlug}.example.com/menu/${index}?nutrition=true`),
    })));
    setup();
    const guide = screen.getByText('공식 영양정보 · 출처 안내').closest('details')!;
    fireEvent.click(within(guide).getByText('공식 영양정보 · 출처 안내'));
    await waitFor(() => expect(within(guide).getAllByRole('link')).toHaveLength(2));
    for (const brandSlug of ['a', 'b']) {
      const row = within(guide).getByText(`브랜드 ${brandSlug}`, { exact: false }).closest('p')!;
      expect(within(row).getAllByRole('link')).toHaveLength(1);
      expect(within(row).getByRole('link', { name: '공식 사이트 ↗' })).toHaveAttribute('href', `https://${brandSlug}.example.com/`);
      expect(row).toHaveTextContent(`브랜드 ${brandSlug} · 2026-10-20 · 공식 사이트 ↗ · 메뉴 300개 페이지에서 확인`);
    }
  });
  it('handles the router-supported trailing slash without falling into the search screen', async () => {
    setup('/cafe/filter/');
    expect(screen.getByRole('heading', { name: '조건으로 찾기' })).toBeInTheDocument();
    expect(screen.getByRole('slider', { name: /당류 조건/ })).toBeInTheDocument();
    await screen.findByRole('button', { name: '조건에 맞는 음료 찾기 (1개)' });
  });
  it('keeps count errors retryable and never supplies a fabricated count', async () => {
    vi.mocked(api.fetchCafeDrinks).mockRejectedValue(new Error('offline'));
    setup('/cafe/filter'); expect(await screen.findByRole('alert')).toHaveTextContent('개수를 불러오지 못했습니다');
    expect(screen.getByRole('button', { name: /조회 실패/ })).toBeDisabled();
    vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 1 });
    fireEvent.click(screen.getByRole('button', { name: '다시 시도' }));
    expect(await screen.findByRole('button', { name: '조건에 맞는 음료 찾기 (0개)' })).toBeEnabled();
  });
it('opens nearby only when enabled and sends exact detail variant after explicit location action', async () => {
  const getPosition = vi.fn(); Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: getPosition } });
  vi.mocked(api.searchCafeNearby).mockRejectedValue(new Error('unavailable'));
  setup('/cafe/drinks/key', { nearbyEnabled: true }); await screen.findByRole('heading', { name: '바닐라라떼' });
  fireEvent.click(screen.getByText('100ml당 영양정보 · 비교 기준')); fireEvent.click(screen.getByRole('button', { name: '100ml당 기준' })); fireEvent.click(screen.getByRole('button', { name: '주변 매장에서 보기' }));
  await waitFor(() => expect(getPosition).toHaveBeenCalledTimes(1));
  await act(async () => getPosition.mock.calls[0][0]({ coords: { latitude: 37.5, longitude: 127, accuracy: 10 } }));
  await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalledWith(expect.objectContaining({ selectedDrinkKeys: ['key'], drinkName: '바닐라라떼', basis: '100ml' }), expect.any(AbortSignal)));
  fireEvent.click(screen.getByRole('button', { name: '주변 매장에서 보기' })); expect(screen.getByRole('heading', { name: '바닐라라떼' })).toBeInTheDocument(); expect(window.location.href).not.toContain('37.5');
});
it('keeps zero caffeine numeric without the official-zero helper', async () => {
  vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture({ caffeineStatus: 'ZERO', caffeineMg: 0 }));
  setup('/cafe/drinks/key');
  expect((await screen.findAllByLabelText(/^카페인 0mg\s*$/)).length).toBeGreaterThan(0);
  expect(screen.queryByText('공식 0')).toBeNull();
});
it('marks a gram-based cup volume as an estimate in the row label', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [fixture({ volumeSource: 'WEIGHT_ESTIMATE', cupVolumeMl: 360, volumeMl: null, sizeLabel: 'S' })], totalElements: 1, page: 0, size: 20, sizeLabels: ['S'] });
  setup('/cafe/search?q=라떼'); await screen.findByRole('table');
  expect(screen.getByText('ICE · S · 용량 미표시 · 디카페인')).toBeInTheDocument();
});
});
describe('v3 comparison and detail', () => {
  const comparisonRows = () => [fixture({ brandSlug: 'a', brandName: '가브랜드', sugarG: 10 }), fixture({ drinkKey: 'b', brandSlug: 'b', brandName: '나브랜드', sugarG: 10 }), fixture({ drinkKey: 'c', brandSlug: 'c', brandName: '다브랜드', sugarG: null })];
  it('renders a semantic table, badges every tied minimum and recommends every tied brand', async () => {
    vi.mocked(api.fetchCafeComparison).mockResolvedValue(comparisonRows().map(row => ({ brandSlug: row.brandSlug, brandName: row.brandName, representative: row, variants: [row] })));
    setup('/cafe/drink/바닐라라떼'); const table = await screen.findByRole('table');
    expect(within(table).getAllByLabelText('당류 최저')).toHaveLength(2);
    expect(within(table).getAllByLabelText('카페인 최저')).toHaveLength(3);
    expect(within(table).getAllByLabelText('칼로리 최저')).toHaveLength(3);
    expect(within(table).getAllByRole('button',{name:/찜/})).toHaveLength(3);
    expect(screen.getByRole('region',{name:'선택 레시피 영양 요약'})).toHaveTextContent('공동 최저 2개');
    expect(screen.getByRole('region',{name:'선택 레시피 영양 요약'})).toHaveTextContent('가브랜드 외 1개');
    expect(within(table).getByText('미공개')).toBeInTheDocument();
    expect(api.fetchCafeComparison).toHaveBeenCalledWith('바닐라라떼', expect.objectContaining({ basis: 'serving', direction: 'asc' }));
  });
  it('recomputes minima for selected basis and preserves a selected variant through basis changes', async () => {
    const a = fixture({ sugarG: 10, cupVolumeMl: 100, sugarPer100ml: 10 });
    const large = fixture({ drinkKey: 'large', sugarG: 30, sizeLabel: 'L', cupVolumeMl: 500, sugarPer100ml: 6 });
    const b = fixture({ drinkKey: 'b', brandSlug: 'b', brandName: '나브랜드', sugarG: 20, cupVolumeMl: 500, sugarPer100ml: 4 });
    vi.mocked(api.fetchCafeComparison).mockResolvedValue([{ brandSlug: 'a', brandName: a.brandName, representative: a, variants: [a, large] }, { brandSlug: 'b', brandName: b.brandName, representative: b, variants: [b] }]);
    setup('/cafe/drink/라떼'); await screen.findByRole('table');
    fireEvent.click(screen.getByRole('button', { name: '기본 사이즈' })); fireEvent.click(screen.getByRole('button', { name: /ICE · L · 500ml/ }));
    fireEvent.click(screen.getByRole('button', { name: '100ml당 기준' }));
    await waitFor(() => expect(screen.getByRole('link', { name: /브랜드.*ICE · L · 500ml/ })).toHaveAttribute('href', '/cafe/drinks/large?basis=100ml'));
    expect(within(screen.getByRole('region',{name:'선택 레시피 영양 요약'})).getByTitle('나브랜드 · 바닐라라떼')).toBeInTheDocument();
  });
  it('excludes unknown and nonfinite values from deterministic recommendation minima', () => {
    const a = fixture({ sugarG: 0, caffeineMg: 0, caffeineStatus: 'ZERO' });
    const b = fixture({ drinkKey: 'b', brandSlug: 'b', sugarG: 0, caffeineMg: 0, caffeineStatus: 'UNDISCLOSED' });
    const c = fixture({ drinkKey: 'c', sugarG: NaN });
    expect(cafeMinimumRows([b, c, a], 'sugar', 'serving')).toEqual([a, b]);
    expect(cafeMinimumRows([b, a], 'caffeine', 'serving')).toEqual([a]);
    expect(cafeMinimumRows([fixture({ sugarG: undefined as unknown as null })], 'sugar', 'serving')).toEqual([]);
    expect(cafeMinimumRows([fixture({ cupVolumeMl: 0 })], 'sugar', '100ml')).toEqual([]);
  });
  it('shows genuine source date, all same-brand variants and a real-notes-only description tab', async () => {
    const large = fixture({ drinkKey: 'large', sizeLabel: 'L', temperature: 'HOT' });
    vi.mocked(api.fetchCafeComparison).mockResolvedValue([{ brandSlug: 'a', brandName: '브랜드', representative: fixture(), variants: [fixture(), large] }, { brandSlug: 'b', brandName: '다른 브랜드', representative: fixture({ drinkKey: 'wrong' }), variants: [fixture({ drinkKey: 'wrong' })] }]);
    setup('/cafe/drinks/key'); await screen.findByRole('heading', { name: '바닐라라떼' });
    await waitFor(() => expect(api.fetchCafeComparison).toHaveBeenCalledWith('바닐라라떼', {}));
    expect(screen.getByRole('link', { name: '공식 영양정보 원문 ↗' })).toHaveAttribute('href', 'https://example.com');
    expect(screen.getByText(/원천 확인일 2026-10-20/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('tab', { name: '제품 설명' })); expect(screen.getByRole('tabpanel')).toHaveTextContent('기본 레시피');
    fireEvent.click(screen.getByRole('tab', { name: '사이즈별 정보' }));
    expect(within(screen.getByRole('tabpanel')).getAllByRole('link')).toHaveLength(2);
    fireEvent.click(screen.getByRole('button', { name: '다른 사이즈 · 디카페인' }));
    expect(screen.queryByRole('button', { name: /wrong/ })).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: 'HOT · L · 414ml · 디카페인' }));
    await waitFor(() => expect(api.fetchCafeDrink).toHaveBeenCalledWith('large'));
  });
  it('renders nullable metadata and nonfinite values without invented description or leaked nulls', async () => {
    vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture({ temperature: null, sizeLabel: null, cupVolumeMl: null, volumeMl: null, servingBasis: null, kcal: NaN, sugarG: undefined as unknown as null, caffeineMg: null, caffeineStatus: 'UNDISCLOSED', notes: null }));
    setup('/cafe/drinks/key'); await screen.findByText(/공식 미공개 · 가격 정보 미제공/);
    expect(document.body.textContent).not.toMatch(/null|undefined|NaN|\(\s*\)/);
    expect(screen.queryByRole('tab', { name: '제품 설명' })).toBeNull();
    expect(screen.getAllByText('산출 불가')).toHaveLength(2);
  });
  it('shares the current URL using clipboard fallback', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined); Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
    setup('/cafe/drink/라떼'); fireEvent.click(screen.getByRole('button', { name: '공유' }));
    expect(await screen.findByText('링크를 복사했습니다.')).toBeInTheDocument(); expect(writeText).toHaveBeenCalledWith(window.location.href);
  });
});


describe('one canonical inline cafe search', () => {
  const getPosition = vi.fn();
  beforeEach(() => {
    getPosition.mockReset();
    Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: getPosition } });
    vi.mocked(api.searchCafeNearby).mockResolvedValue(emptyNearby);
  });
  async function locate() {
    await waitFor(() => expect(getPosition).toHaveBeenCalledTimes(1));
    await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.48, longitude: 126.824, accuracy: 10 } }); });
  }
  it('offers the primary search next to the opt-in switch without expansion or geolocation', () => {
    setup('/cafe', { nearbyEnabled: true });
    const input=screen.getByRole('searchbox', { name: '메뉴 검색' });
    const toggle=screen.getByRole('switch', { name: '내 주변' });
    expect(input.closest('.cafe-search-scope')).toContainElement(toggle);
    expect(screen.getAllByRole('searchbox')).toHaveLength(1);
    expect(toggle).toHaveAttribute('aria-checked','false');
    expect(getPosition).not.toHaveBeenCalled();
    expect(screen.getByRole('navigation',{name:'빠른 메뉴'})).toBeInTheDocument();
    expect(screen.getByRole('button',{name:/당류 낮은 음료/})).toBeInTheDocument();
  });
  it.each(['/cafe/search?q=녹차라떼&maxSugar=10&temperature=ICE&sort=caffeine&direction=desc&basis=100ml', '/cafe/results?maxSugar=10&maxCaffeine=50&maxKcal=200'])('canonicalizes %s while preserving all criteria and the same header', async path => {
    const router=setup(path,{nearbyEnabled:true});
    await screen.findByRole('table');
    expect(router.state.location.pathname).toBe('/cafe');
    const original=new URLSearchParams(path.split('?')[1]);
    for (const [key,value] of original) expect(new URLSearchParams(router.state.location.search).get(key)).toBe(value);
    expect(screen.getByRole('heading',{level:1,name:/비교|내 주변 카페/})).toBeInTheDocument();
    expect(screen.getAllByRole('searchbox')).toHaveLength(1);
    fireEvent.click(screen.getByRole('switch',{name:'내 주변'})); await locate();
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalledWith(expect.objectContaining({ radiusKm:0.5, maxSugar:10 }),expect.any(AbortSignal)));
    expect(screen.getByRole('heading',{level:1,name:/비교|내 주변 카페/})).toBeInTheDocument();
  });
  it('typed search, Enter and server-grouped autocomplete all update results inline', async () => {
    vi.mocked(api.fetchCafeDrinkNames).mockResolvedValue([{drinkName:'녹차라떼',brandCount:3,rowCount:9},{drinkName:'녹차',brandCount:2,rowCount:4},{drinkName:'녹차프라페',brandCount:1,rowCount:1},{drinkName:'녹차케이크',brandCount:1,rowCount:1}]);
    const router=setup(); const input=screen.getByRole('searchbox',{name:'메뉴 검색'}); fireEvent.focus(input);
    fireEvent.change(input,{target:{value:'matcha'}});
    await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenCalledWith(expect.objectContaining({q:'matcha',grouped:true,size:200})));
    expect(router.state.location.pathname).toBe('/cafe');
    const nav=screen.getByRole('navigation',{name:'음료명 자동완성'});
    expect(within(nav).getAllByRole('button')).toHaveLength(3);
    fireEvent.click(within(nav).getByRole('button',{name:'녹차라떼'}));
    await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({q:'matcha',drinkName:'녹차라떼'})));
    fireEvent.change(input,{target:{value:'바닐라'}}); fireEvent.submit(input.closest('form')!);
    await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({q:'바닐라'})));
    expect(router.state.location.pathname).toBe('/cafe'); expect(screen.getAllByRole('searchbox')).toHaveLength(1);
  });
  it('does not search or submit incomplete Korean IME composition', async () => {
    setup(); const input=screen.getByRole('searchbox',{name:'메뉴 검색'});
    fireEvent.compositionStart(input); fireEvent.change(input,{target:{value:'ㅁ'}}); fireEvent.submit(input.closest('form')!);
    await act(async () => { await new Promise(resolve => setTimeout(resolve,300)); });
    expect(api.fetchCafeDrinks).not.toHaveBeenCalled();
    fireEvent.change(input,{target:{value:'말차'}}); fireEvent.compositionEnd(input);
    await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenCalledWith(expect.objectContaining({q:'말차'})));
  });
  it('menu chips rank immediately and retain independent zero/decaf and concentration criteria', async () => {
    setup(); fireEvent.click(within(screen.getByRole('navigation',{name:'빠른 메뉴'})).getByRole('button',{name:'바닐라라떼'})); await screen.findByRole('table');
    fireEvent.change(screen.getByRole('combobox',{name:'카페인 조건'}),{target:{value:'zero'}});
    await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({q:'바닐라라떼',caffeine:'zero'})));
    fireEvent.change(screen.getByRole('combobox',{name:'카페인 조건'}),{target:{value:'decaf'}});
    fireEvent.change(screen.getByRole('combobox',{name:'영양정보 기준'}),{target:{value:'100ml'}});
    await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({caffeine:'decaf',basis:'100ml'})));
  });
  it('keeps the map mounted during loading, menu/metric changes, empty/error states and requests location once', async () => {
    let finish!: (value: typeof emptyNearby) => void;
    vi.mocked(api.searchCafeNearby).mockImplementationOnce(() => new Promise(resolve => { finish=resolve; })).mockResolvedValue(emptyNearby);
    setup('/cafe?q=바닐라라떼',{nearbyEnabled:true}); await screen.findByRole('table');
    fireEvent.click(screen.getByRole('switch',{name:'내 주변'}));
    const map=await screen.findByRole('region',{name:'매장 위치 지도'});
    await locate();
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalledWith(expect.objectContaining({q:'바닐라라떼',radiusKm:0.5}),expect.any(AbortSignal)));
    expect(map).toBeInTheDocument();
    fireEvent.change(screen.getByRole('combobox',{name:'정렬'}),{target:{value:'distance'}});
    await waitFor(()=>expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({sort:'distance',radiusKm:0.5}),expect.any(AbortSignal)));
    fireEvent.change(screen.getByRole('combobox',{name:'정렬'}),{target:{value:'sugar:asc'}});
    await waitFor(()=>expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({sort:'sugar',radiusKm:0.5}),expect.any(AbortSignal)));
    fireEvent.change(screen.getByRole('searchbox',{name:'메뉴 검색'}),{target:{value:'녹차'}});
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({q:'녹차'}),expect.any(AbortSignal)));
    expect(screen.getByRole('region',{name:'매장 위치 지도'})).toBe(map);
    fireEvent.change(screen.getByRole('combobox',{name:'정렬'}),{target:{value:'caffeine:asc'}});
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({sort:'caffeine',radiusKm:0.5}),expect.any(AbortSignal)));
    await act(async () => { finish({...emptyNearby,totalStores:999}); });
    expect(screen.queryByText(/매장 999곳/)).toBeNull();
    expect(screen.getByRole('region',{name:'매장 위치 지도'})).toBe(map);
    expect(screen.getByText('조건에 맞는 주변 매장이 없습니다.')).toBeInTheDocument();
    expect(screen.queryByRole('button',{name:/지도 (보기|닫기)/})).toBeNull();
    expect(getPosition).toHaveBeenCalledTimes(1);
  });
  it('remembers scope only and requires explicit location on returning, with a visible empty map', async () => {
    localStorage.setItem('cafe-nearby-opt-in-v1','true');
    setup('/cafe?q=녹차',{nearbyEnabled:true});
    expect(screen.getByRole('switch',{name:'내 주변'})).toHaveAttribute('aria-checked','true');
    expect(await screen.findByRole('region',{name:'매장 위치 지도'})).toBeInTheDocument();
    expect(getPosition).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button',{name:'현재 위치 사용'}));
    await locate();
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalled());
    expect(localStorage.getItem('cafe-nearby-opt-in-v1')).toBe('true');
  });
  it('keeps typed menu and controls after location denial and nationwide fallback', async () => {
    setup('/cafe?q=녹차&temperature=ICE&basis=100ml',{nearbyEnabled:true});await screen.findByRole('table');
    fireEvent.click(screen.getByRole('switch',{name:'내 주변'}));await waitFor(() => expect(getPosition).toHaveBeenCalledTimes(1));
    await act(async () => { getPosition.mock.calls[0][1]({code:1}); });
    expect(screen.getByRole('region',{name:'매장 위치 지도'})).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'선택 메뉴 전국 비교'}));await screen.findByRole('table');
    expect(screen.getByRole('searchbox',{name:'메뉴 검색'})).toHaveValue('녹차');
    expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({q:'녹차',temperature:'ICE',basis:'100ml'}));
    expect(localStorage.getItem('cafe-nearby-opt-in-v1')).toBe('false');
  });
  it('preserves root query/basis and useful detail/variant links through a round trip', async () => {
    const router=setup('/cafe?q=바닐라라떼&basis=100ml');
    fireEvent.click(within(await screen.findByRole('table')).getByRole('link'));
    await screen.findByRole('heading',{name:'바닐라라떼'});
    fireEvent.click(screen.getByRole('button',{name:'비교로 돌아가기'}));await screen.findByRole('table');
    expect(router.state.location.pathname).toBe('/cafe');
    expect(new URLSearchParams(router.state.location.search).get('q')).toBe('바닐라라떼');
    expect(new URLSearchParams(router.state.location.search).get('basis')).toBe('100ml');
  });
});

it('retries a failed catalogue in nearby scope while keeping map, radius and explicit location visible', async () => {
  localStorage.setItem('cafe-nearby-opt-in-v1','true');
  vi.mocked(api.fetchCafeDrinks).mockRejectedValueOnce(new Error('catalogue unavailable')).mockResolvedValue({content:[fixture()],totalElements:1,page:0,size:20});
  setup('/cafe?q=라떼',{nearbyEnabled:true});
  expect(await screen.findByRole('alert')).toHaveTextContent('비교 자료를 불러오지 못했습니다.');
  expect(screen.getByRole('region',{name:'매장 위치 지도'})).toBeInTheDocument();
  expect(screen.getByRole('button',{name:'500m'})).toHaveAttribute('aria-pressed','true');
  expect(screen.getByRole('button',{name:'현재 위치 사용'})).toBeVisible();
  expect(screen.queryByText('주변 매장을 찾는 중…')).toBeNull();
  fireEvent.click(screen.getByRole('button',{name:'비교 자료 다시 시도'}));
  await waitFor(() => expect(screen.queryByRole('alert')).toBeNull());
});

it('keeps every matching same-brand menu discoverable and selectable without navigation', async () => {
  const rows=[fixture({drinkKey:'latte',menuName:'카페라떼',drinkName:'카페라떼'}),fixture({drinkKey:'vanilla',menuName:'바닐라라떼',drinkName:'바닐라라떼'}),fixture({drinkKey:'green',menuName:'녹차라떼',drinkName:'녹차라떼'})];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:[rows[0]],totalElements:1,page:0,size:20,brandGroups:[{brandSlug:'a',brandName:'브랜드',menus:rows.map(row=>({brandSlug:'a',brandName:'브랜드',representative:row,variants:[row]}))}]});
  const router=setup('/cafe?q=라떼');
  const select=await screen.findByRole('combobox',{name:'브랜드 일치 메뉴'});
  expect(within(select).getAllByRole('option').map(option=>option.textContent)).toEqual(['카페라떼','바닐라라떼','녹차라떼']);
  fireEvent.change(select,{target:{value:'green'}});
  expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href','/cafe/drinks/green?basis=serving');
  expect(router.state.location.pathname).toBe('/cafe');
});

it('restores result focus and scroll through detail and size changes on a real paginated canonical list', async () => {
  const rows=Array.from({length:3},(_,i)=>fixture({brandSlug:String(i),brandName:`브랜드${i}`,drinkKey:i===2?'key':String(i),sugarG:i+1}));
  const large=fixture({drinkKey:'large',sizeLabel:'L'});
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:rows,totalElements:3,page:0,size:200});
  vi.mocked(api.fetchCafeDrink).mockImplementation(async key=>key==='large'?large:fixture());
  vi.mocked(api.fetchCafeComparison).mockResolvedValue([{brandSlug:'a',brandName:'브랜드',representative:fixture(),variants:[fixture(),large]}]);
  const router=setup('/cafe?q=라떼&basis=100ml&page=2&size=1');
  const link=within(await screen.findByRole('table')).getByRole('link');
  Object.defineProperty(window,'scrollY',{configurable:true,value:720});fireEvent.click(link);
  await screen.findByRole('heading',{name:'바닐라라떼'});
  fireEvent.click(screen.getByRole('tab',{name:'사이즈별 정보'}));
  fireEvent.click(await within(screen.getByRole('tabpanel')).findByRole('link',{name:'ICE · L · 414ml · 디카페인'}));
  await waitFor(()=>expect(router.state.location.pathname).toBe('/cafe/drinks/large'));
  fireEvent.click(screen.getByRole('button',{name:'비교로 돌아가기'}));
  await screen.findByRole('table');
  expect(router.state.location.pathname).toBe('/cafe');
  expect(new URLSearchParams(router.state.location.search).get('page')).toBe('2');
  await waitFor(()=>expect(document.activeElement).toBe(within(screen.getByRole('table')).getByRole('link')));
  expect(window.scrollTo).toHaveBeenCalledWith(0,720);
});

it('sorts selected nearby servings globally before national pagination and resets page on a new search', async () => {
  const getPosition=vi.fn();Object.defineProperty(navigator,'geolocation',{configurable:true,value:{getCurrentPosition:getPosition}});
  const small=fixture({drinkKey:'small',brandSlug:'a',sugarG:5,sizeLabel:'R'});
  const large=fixture({drinkKey:'large',brandSlug:'a',sugarG:30,sizeLabel:'L'});
  const others=Array.from({length:20},(_,i)=>fixture({brandSlug:`b${i.toString().padStart(2,'0')}`,brandName:`카페${i}`,drinkKey:`other${i}`,sugarG:10+i/10}));
  const groups=[{brandSlug:'a',brandName:'브랜드',representative:small,variants:[small,large]},...others.map(row=>({brandSlug:row.brandSlug,brandName:row.brandName,representative:row,variants:[row]}))];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:[small,...others],totalElements:21,page:0,size:200,brandGroups:groups.map(group=>({brandSlug:group.brandSlug,brandName:group.brandName,menus:[group]}))});
  vi.mocked(api.searchCafeNearby).mockResolvedValue({...emptyNearby,totalStores:1,matchedBrands:1,brandGroups:[{brandSlug:'a',brandName:'브랜드',selectedDrink:small,variants:[small,large],branches:[{storeKey:'public',brandSlug:'a',brandName:'브랜드',displayName:'실제 공개지점',address:'서울',latitude:37.48,longitude:126.824,distanceM:25}]}]});
  const router=setup('/cafe?q=라떼',{nearbyEnabled:true});await screen.findByRole('table');
  fireEvent.click(screen.getByRole('switch',{name:'내 주변'}));await waitFor(()=>expect(getPosition).toHaveBeenCalledTimes(1));
  await act(async()=>getPosition.mock.calls[0][0]({coords:{latitude:37.48,longitude:126.824,accuracy:10}}));
  expect(await within(screen.getByRole('list',{name:'주변 매장 목록'})).findByText('실제 공개지점')).toBeVisible();
  expect(screen.getByText(/직선 25m/)).toBeVisible();
  fireEvent.click(screen.getByText('다른 옵션 1개'));fireEvent.click(screen.getByRole('button',{name:/바닐라라떼 · ICE · L/}));
  await waitFor(()=>expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({selectedDrinkKeys:expect.arrayContaining(['large'])}),expect.any(AbortSignal)));
  fireEvent.click(screen.getByRole('switch',{name:'내 주변'}));
  const table=await screen.findByRole('table');expect(within(table).queryByRole('link',{name:/ICE · L/})).toBeNull();
  fireEvent.click(within(screen.getByRole('navigation',{name:'빠른 비교 페이지'})).getByRole('button',{name:'다음'}));
  expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href','/cafe/drinks/large?basis=serving');
  fireEvent.change(screen.getByRole('searchbox',{name:'메뉴 검색'}),{target:{value:'녹차'}});
  await waitFor(()=>expect(new URLSearchParams(router.state.location.search).get('page')).toBe('0'));
});

it('keeps estimated volume labels honest in canonical nationwide results', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:[fixture({volumeSource:'WEIGHT_ESTIMATE',cupVolumeMl:400})],totalElements:1,page:0,size:20});
  setup('/cafe?q=라떼');
  expect(within(await screen.findByRole('table')).getByText(/용량 미표시/)).toBeInTheDocument();
});

it('invalidates a selected nearby serving when the shared exact-size criterion changes', async () => {
  const getPosition=vi.fn();Object.defineProperty(navigator,'geolocation',{configurable:true,value:{getCurrentPosition:getPosition}});
  const small=fixture({drinkKey:'small',sizeLabel:'R'}); const large=fixture({drinkKey:'large',sizeLabel:'L'});
  vi.mocked(api.fetchCafeDrinks).mockImplementation(async filters=>({content:[small],totalElements:1,page:0,size:200,sizeLabels:['R','L'],brandGroups:[{brandSlug:'a',brandName:'브랜드',menus:[{brandSlug:'a',brandName:'브랜드',representative:small,variants:filters.sizeLabel==='R'?[small]:[small,large]}]}]}));
  vi.mocked(api.searchCafeNearby).mockResolvedValue({...emptyNearby,totalStores:1,matchedBrands:1,brandGroups:[{brandSlug:'a',brandName:'브랜드',selectedDrink:small,variants:[small,large],branches:[]}]});
  setup('/cafe?q=라떼',{nearbyEnabled:true});await screen.findByRole('table');
  fireEvent.click(screen.getByRole('switch',{name:'내 주변'}));await waitFor(()=>expect(getPosition).toHaveBeenCalledTimes(1));
  await act(async()=>getPosition.mock.calls[0][0]({coords:{latitude:37.5,longitude:127,accuracy:10}}));
  fireEvent.click(await screen.findByText('다른 옵션 1개'));fireEvent.click(screen.getByRole('button',{name:/바닐라라떼 · ICE · L/}));
  await waitFor(()=>expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({selectedDrinkKeys:['large']}),expect.any(AbortSignal)));
fireEvent.click(screen.getByRole('button',{name:'사이즈'}));
  fireEvent.click(screen.getByRole('button',{name:'R'}));
  await waitFor(()=>expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({sizeLabel:'R',selectedDrinkKeys:['small']}),expect.any(AbortSignal)));
});

it('uses shared daily menu order in one swipe row, opens image curation, and records curation taps after support is verified', async () => {
  vi.useFakeTimers({toFake:['Date']});vi.setSystemTime(new Date('2040-01-01T01:00:00Z'));
  const ordered=[cafeShortcutFallback[3],...cafeShortcutFallback.filter(term=>term.key!=='green-tea')];
  vi.mocked(api.fetchCafeShortcuts).mockResolvedValue({source:'SHARED_DAILY',asOf:'2039-12-31',entries:ordered});
  setup();
  const field=screen.getByRole('searchbox',{name:'메뉴 검색'});const form=field.closest('form')!;
  expect(form.firstElementChild).toBe(screen.getByRole('switch',{name:'내 주변'}));
  const rail=screen.getByRole('navigation',{name:'빠른 메뉴'});
  await waitFor(()=>expect(within(rail).getAllByRole('button')[0]).toHaveTextContent('말차·녹차'));
  expect(screen.getByText(/전날 검색·메뉴 선택 순/)).toHaveTextContent('2039-12-31 KST');
  const home=screen.getByLabelText('음료 둘러보기');expect(home.closest('details')).toBeNull();
  expect(home.querySelectorAll('.cafe-cup').length).toBeGreaterThan(4);
  expect(api.recordCafeShortcut).not.toHaveBeenCalled();
  fireEvent.click(within(screen.getByRole('navigation',{name:'빠른 메뉴'})).getByRole('button',{name:'말차·녹차'}));
  await waitFor(()=>expect(api.recordCafeShortcut).toHaveBeenCalledWith('green-tea','SHORTCUT'));
  expect(screen.queryByLabelText('음료 둘러보기')).toBeNull();expect(screen.queryByRole('navigation',{name:'빠른 메뉴'})).toBeNull();
  await waitFor(()=>expect(screen.getByRole('region',{name:'검색 결과'})).toHaveFocus());
  fireEvent.click(screen.getByRole('button',{name:'검색과 조건 지우기'}));
  expect(screen.getByLabelText('음료 둘러보기')).toBeVisible();expect(field).toHaveValue('');
  vi.useRealTimers();
});

it('counts supported committed alias searches once, never typing/impressions/failed or empty results', async () => {
  vi.useFakeTimers({toFake:['Date']});vi.setSystemTime(new Date('2040-01-02T01:00:00Z'));
  setup();const input=screen.getByRole('searchbox',{name:'메뉴 검색'});
  fireEvent.change(input,{target:{value:'말차라테'}});
  await waitFor(()=>expect(api.fetchCafeDrinks).toHaveBeenCalledWith(expect.objectContaining({q:'말차라테'})));
  expect(api.recordCafeShortcut).not.toHaveBeenCalled();
  fireEvent.submit(input.closest('form')!);await waitFor(()=>expect(api.recordCafeShortcut).toHaveBeenCalledWith('green-tea','SEARCH'));
  fireEvent.submit(input.closest('form')!);await act(async()=>Promise.resolve());expect(api.recordCafeShortcut).toHaveBeenCalledTimes(1);
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:[],totalElements:0,page:0,size:200});
  fireEvent.change(input,{target:{value:'딸기'}});fireEvent.submit(input.closest('form')!);
  await screen.findByText('조건에 맞는 음료가 없습니다.');expect(api.recordCafeShortcut).toHaveBeenCalledTimes(1);
  vi.useRealTimers();
});

it('allows rapid distinct menu selections and one-action clear without stale results or lost state', async () => {
  const router=setup();const rail=screen.getByRole('navigation',{name:'빠른 메뉴'});
  fireEvent.click(within(rail).getByRole('button',{name:'카페라떼'}));
  const input=screen.getByRole('searchbox',{name:'메뉴 검색'});
  fireEvent.change(input,{target:{value:'바닐라라떼'}});fireEvent.submit(input.closest('form')!);
  await waitFor(()=>expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({q:'바닐라라떼'})));
  fireEvent.change(screen.getByRole('combobox',{name:'온도'}),{target:{value:'HOT'}});
  fireEvent.click(screen.getByRole('button',{name:'검색과 조건 지우기'}));
  expect(router.state.location.search).toBe('');expect(input).toHaveValue('');
  expect(screen.getByLabelText('음료 둘러보기')).toBeVisible();
  expect(screen.getByRole('combobox',{name:'온도'})).toHaveValue('');
  expect(screen.queryByRole('table')).toBeNull();
});

it('keeps exact matches ahead of lower-nutrient similar matches and preserves typed aliases when choosing a suggestion', async () => {
  const exact = fixture({drinkKey:'exact',brandSlug:'a',brandName:'정확 브랜드',sugarG:30,matchType:'EXACT'});
  const similar = fixture({drinkKey:'similar',brandSlug:'b',brandName:'유사 브랜드',sugarG:1,matchType:'SIMILAR'});
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:[similar,exact],totalElements:2,page:0,size:20});
  vi.mocked(api.fetchCafeDrinkNames).mockResolvedValue([{drinkName:'말차라떼',brandCount:2,rowCount:2,matchType:'SIMILAR'}]);
  const router = setup('/cafe?q=녹차');
  const table = await screen.findByRole('table');
  fireEvent.focus(screen.getByRole('searchbox',{name:'메뉴 검색'}));
  expect(within(table).getAllByRole('link')[0]).toHaveAttribute('href','/cafe/drinks/exact?basis=serving');
  fireEvent.click(within(screen.getByRole('navigation',{name:'음료명 자동완성'})).getByRole('button'));
  expect(new URLSearchParams(router.state.location.search).get('q')).toBe('녹차');
  fireEvent.click(screen.getByRole('button',{name:'유사'}));
  await waitFor(()=>expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({q:'녹차',match:'similar',includeRelated:false})));
});

it('retrieves café favorites without changing the user account', async () => {
  const router = setup('/cafe?q=라떼');
  const table = await screen.findByRole('table');
  fireEvent.click(within(table).getByRole('button',{name:/찜$/}));
  await router.navigate('/cafe?view=saved');
  expect(await screen.findByRole('heading',{name:'찜한 음료'})).toBeInTheDocument();
  expect(await screen.findByRole('button',{name:/찜 해제/})).toHaveAttribute('aria-pressed','true');
  expect(screen.getByText(/이 기기에만 저장/)).toBeInTheDocument();
});


it('displays actual source menu spelling while retaining canonical search context', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:[fixture({menuName:'🍵 제주  말차 라떼',drinkName:'말차라떼'})],totalElements:1,page:0,size:20});
  setup('/cafe?q=말차');
  const table = await screen.findByRole('table');
  expect(within(table).getByRole('link',{name:/제주 말차 라떼/})).toBeInTheDocument();
});


it('ranks unclassified literal matches after semantic tiers while retaining nutrient order within them', async () => {
  const rows = [
    fixture({drinkKey:'unknown-high',brandSlug:'unknown-high',matchType:null,sugarG:9}),
    fixture({drinkKey:'unknown-low',brandSlug:'unknown-low',matchType:null,sugarG:0}),
    fixture({drinkKey:'related',brandSlug:'related',matchType:'RELATED',sugarG:20}),
    fixture({drinkKey:'similar',brandSlug:'similar',matchType:'SIMILAR',sugarG:30}),
    fixture({drinkKey:'exact',brandSlug:'exact',matchType:'EXACT',sugarG:40}),
  ];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:rows,totalElements:5,page:0,size:20});
  setup('/cafe?q=라떼&includeRelated=true');
  const table = await screen.findByRole('table');
  expect(within(table).getAllByRole('link').map(link=>link.getAttribute('href'))).toEqual(['exact','similar','related','unknown-low','unknown-high'].map(key=>`/cafe/drinks/${key}?basis=serving`));
});

it('shares full-scope extrema with off-page ties and preserves optional maxima after basis/filter remounts', async () => {
  const rows = [fixture({drinkKey:'a',brandSlug:'a',brandName:'A',sugarG:0,caffeineMg:0,caffeineStatus:'ZERO',cupVolumeMl:100}),fixture({drinkKey:'b',brandSlug:'b',brandName:'B',sugarG:0,cupVolumeMl:100}),fixture({drinkKey:'c',brandSlug:'c',brandName:'C',sugarG:20,cupVolumeMl:100})];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:rows,totalElements:3,page:0,size:200});
  setup('/cafe?q=라떼&size=1&sort=sugar');
  let table=await screen.findByRole('table');
  expect(within(table).getByLabelText('당류 최저')).toBeInTheDocument();
  const summary=screen.getByRole('region',{name:'선택 레시피 영양 요약'});
  expect(summary).toHaveTextContent('전체 페이지');expect(summary).toHaveTextContent('공동 최저 2개');expect(summary).toHaveTextContent('현재 조건의 메뉴 3개');
  expect(screen.queryByRole('heading',{name:'당류 최고'})).toBeNull();
  fireEvent.click(screen.getByRole('checkbox',{name:'최고 수치도 보기'}));
  expect(screen.getByRole('heading',{name:'당류 최고'})).toBeVisible();
  fireEvent.click(within(screen.getByRole('navigation',{name:'빠른 비교 페이지'})).getByRole('button',{name:'다음'}));
  await waitFor(()=>expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href','/cafe/drinks/b?basis=serving'));
  expect(within(screen.getByRole('table')).getByLabelText('당류 최저')).toBeInTheDocument();
  fireEvent.change(screen.getByRole('combobox',{name:'영양정보 기준'}),{target:{value:'100ml'}});
  table=await screen.findByRole('table');
  expect(screen.getByRole('checkbox',{name:'최고 수치도 보기'})).toBeChecked();
  expect(screen.getByRole('heading',{name:'당류 최고'})).toBeVisible();
  expect(within(table).getByLabelText('당류 최저')).toBeInTheDocument();
});

it('applies user metric priorities across exact and similar matches globally before paging', async () => {
  const rows=[fixture({drinkKey:'exact',brandSlug:'a',sugarG:20,matchType:'EXACT'}),fixture({drinkKey:'similar',brandSlug:'b',sugarG:0,matchType:'SIMILAR'})];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({content:rows,totalElements:2,page:0,size:200});
  const router=setup('/cafe?q=녹차&size=1');await screen.findByRole('table');
  fireEvent.change(screen.getByRole('combobox',{name:'정렬'}),{target:{value:'sugar:asc'}});
  await waitFor(()=>expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href','/cafe/drinks/similar?basis=serving'));
  fireEvent.click(screen.getByText('정렬 우선순위'));
  fireEvent.change(screen.getByRole('combobox',{name:'정렬 우선순위 2'}),{target:{value:'caffeine:desc'}});
  expect(new URLSearchParams(router.state.location.search).getAll('priorities')).toEqual(['sugar:asc','caffeine:desc']);
});

it('does not invent extrema on a direct detail and limits the temperature rail to its caffeine family', async () => {
 const standard=fixture({drinkKey:'standard',temperature:'HOT',caffeineStatus:'DISCLOSED',menuName:'따뜻한 바닐라라떼'});
 const decafHot=fixture({drinkKey:'decaf-hot',temperature:'HOT',menuName:'따뜻한 바닐라라떼'});
 vi.mocked(api.fetchCafeComparison).mockResolvedValue([{brandSlug:'a',brandName:'브랜드',representative:fixture(),variants:[fixture(),standard,decafHot]}]);
 setup('/cafe/drinks/key');await screen.findByRole('heading',{name:'바닐라라떼'});
 await waitFor(()=>expect(within(screen.getByRole('group',{name:'온도·사이즈 선택'})).getAllByRole('button')).toHaveLength(2));
 expect(screen.queryByLabelText('돌아갈 비교 결과 기준')).toBeNull();
 fireEvent.click(within(screen.getByRole('group',{name:'온도·사이즈 선택'})).getByRole('button',{name:/HOT/}));
 await waitFor(()=>expect(api.fetchCafeDrink).toHaveBeenCalledWith('decaf-hot'));
});
