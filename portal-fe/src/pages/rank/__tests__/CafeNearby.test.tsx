import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import CafeNearby from '../CafeNearby';
import * as api from '../../../api/rankingApi';
import * as preferences from '../cafeNearbyPreferences';
import type { CafeNearbyResult, CafeNearbyBranch } from '../../../api/rankingApi';

vi.mock('../CafeNearbyMap', () => ({ default: ({ stores, onSelect }: { stores: CafeNearbyBranch[]; onSelect?: (store: CafeNearbyBranch) => void }) => <div aria-label="매장 위치 지도" data-pin-count={stores.length}>{stores.map((store, i) => <button key={store.storeKey} onClick={() => onSelect?.(store)}>{i + 1}. {store.displayName} 카드 보기</button>)}</div> }));
vi.mock('../../../api/rankingApi', () => ({ fetchCafeAreas: vi.fn(), fetchCafeDrinkNames: vi.fn(), searchCafeNearby: vi.fn() }));
const getPosition = vi.fn();
const empty: CafeNearbyResult = { basis: 'serving', sort: 'distance', radiusKm: 0.5, locationKind: 'CURRENT', areaLabel: null, coverage: { status: 'SUPPORTED', reason: '', brands: [] }, storeSource: '상가정보', storeSourceAsOf: null, storeFetchedAt: '2026-10-21', projectionAsOf: '2026-10-21', mappingRuleVersion: 'v1', totalStores: 0, matchedBrands: 0, page: 0, size: 20, hasNext: false, items: [] };
function setup() {
 const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
 return render(<QueryClientProvider client={client}><CafeNearby filters={{ group: '라떼' }} close={vi.fn()} /></QueryClientProvider>, { wrapper: MemoryRouter });
}
beforeEach(() => {
 localStorage.clear();
 getPosition.mockReset();
 Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: getPosition } });
 vi.mocked(api.fetchCafeAreas).mockImplementation(async parent => parent ? [{ code: parent === '1100000000' ? '1168000000' : '5011000000', name: parent === '1100000000' ? '강남구' : '제주시', level: 'DISTRICT', parentCode: parent, centerSource: 'https://www.data.go.kr', sourceAsOf: '2026-10-19' }] : [{ code: '1100000000', name: '서울특별시', level: 'PROVINCE', parentCode: null, centerSource: 'https://www.data.go.kr', sourceAsOf: '2026-10-19' }, { code: '5000000000', name: '제주특별자치도', level: 'PROVINCE', parentCode: null, centerSource: 'https://www.data.go.kr', sourceAsOf: '2026-10-19' }]);
 vi.mocked(api.searchCafeNearby).mockResolvedValue(empty);
});
afterEach(() => { vi.clearAllMocks(); vi.restoreAllMocks(); });
describe('one-shot memory-only location', () => {
 it('never asks automatically; explicit action requests once and cancellation ignores late position', async () => {
  setup(); expect(getPosition).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
  expect(getPosition).toHaveBeenCalledTimes(1);
  expect(getPosition.mock.calls[0][2]).toEqual({ enableHighAccuracy: false, timeout: 10000, maximumAge: 60000 });
  fireEvent.click(screen.getByRole('button', { name: '위치 요청 취소' }));
  await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.51234567, longitude: 127.01234567, accuracy: 10 } }); });
  await Promise.resolve(); expect(api.searchCafeNearby).not.toHaveBeenCalled();
 });
 it('denial completes through real province/district selection, radius stays in request body', async () => {
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, locationKind: 'AREA', areaLabel: '강남구' });
  setup(); fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
  await act(async () => { getPosition.mock.calls[0][1]({ code: 1 }); });
  expect(await screen.findByText(/위치 권한이 거부되었습니다/)).toBeInTheDocument();
  await screen.findByRole('option', { name: '서울특별시' }); fireEvent.change(screen.getByLabelText('시도'), { target: { value: '1100000000' } });
  await screen.findByRole('option', { name: '강남구' }); fireEvent.change(screen.getByLabelText('시군구'), { target: { value: '1168000000' } });
  await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalledWith(expect.objectContaining({ location: { kind: 'AREA', areaCode: '1168000000' }, radiusKm: 0.5 }), expect.any(AbortSignal)));
  expect(screen.queryByText(/위치 권한이 거부되었습니다/)).not.toBeInTheDocument();
  expect(await screen.findByRole('link', { name: '중심점 출처: 기상청 단기예보 지역대표 위경도' })).toHaveAttribute('href', 'https://www.data.go.kr');
  fireEvent.click(screen.getByRole('button', { name: '500m' }));
  await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ radiusKm: 0.5 }), expect.any(AbortSignal)));
  fireEvent.click(screen.getByRole('button', { name: '위치 변경' }));
  fireEvent.change(screen.getByLabelText('시도'), { target: { value: '5000000000' } });
  await screen.findByRole('option', { name: '제주시' });
  expect(screen.queryByRole('option', { name: '강남구' })).not.toBeInTheDocument();
 });
 it('submits position only to the body, aborts on exit, and does not save position in web storage', async () => {
  const local = vi.spyOn(Storage.prototype, 'setItem');
  const view = setup(); fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
  await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.51234567, longitude: 127.01234567, accuracy: 1400 } }); });
  await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalled());
  expect(screen.getByText(/위치가 넓게 추정되었습니다/)).toBeInTheDocument();
  const [body, signal] = vi.mocked(api.searchCafeNearby).mock.calls[0];
  expect(body).toEqual(expect.objectContaining({ location: { kind: 'CURRENT', lat: 37.51234567, lng: 127.01234567 } }));
  expect(window.location.href).not.toContain('37.51234567'); expect(local).not.toHaveBeenCalled();
  view.unmount(); expect(signal.aborted).toBe(true); local.mockRestore();
 });
 it('publishes only public store destinations and no user origin in outbound links', async () => {
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, totalStores: 1, matchedBrands: 1, items: [{ storeKey: 's', brandSlug: 'starbucks', brandName: '스타벅스', storeName: '스타벅스', branchName: '강남점', displayName: '스타벅스 강남점', address: '서울', latitude: 37.5, longitude: 127, distanceM: 100, mappingStatus: 'CONFIRMED', selectedDrink: null, variants: [], selectionRequired: true, autoSelected: false, sourceAsOf: null, menuAvailability: 'UNVERIFIED' }] });
  setup(); fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
  await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.51234567, longitude: 127.01234567, accuracy: 10 } }); });
  const google = await screen.findByRole('link', { name: '길찾기 ↗' });
  const target = new URL(google.getAttribute('href')!); expect(target.searchParams.get('destination')).toBe('37.5,127'); expect(target.searchParams.has('origin')).toBe(false);
  const naver = screen.getByRole('link', { name: '네이버 메뉴·가격 ↗' });
  expect(decodeURIComponent(naver.getAttribute('href')!)).toBe('https://map.naver.com/p/search/스타벅스 강남점');
  expect(screen.getByText(/매장 메뉴 판매 미확인/)).toBeInTheDocument();
 });
});

it('clears a pending request when province changes and ignores the late response', async () => {
 let resolve!: (value: CafeNearbyResult) => void;
 vi.mocked(api.searchCafeNearby).mockImplementationOnce(() => new Promise(done => { resolve = done; }));
 setup(); fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
 await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.5, longitude: 127, accuracy: 10 } }); });
 await screen.findByText('주변 매장 검색 중…');
 fireEvent.click(screen.getByRole('button', { name: '위치 변경' }));
 await screen.findByRole('option', { name: '서울특별시' });
 const signal = vi.mocked(api.searchCafeNearby).mock.calls[0][1];
 fireEvent.change(screen.getByLabelText('시도'), { target: { value: '1100000000' } });
 expect(signal.aborted).toBe(true);
 expect(screen.queryByText('주변 매장 검색 중…')).not.toBeInTheDocument();
 resolve(empty); await Promise.resolve();
 expect(screen.queryByText(/현재 위치 기준/)).not.toBeInTheDocument();
});

it('distinguishes a physical store with missing nutrition from an empty radius', async () => {
 vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, nearbyStoresWithoutNutrition: 3 });
 setup(); fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
 await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.5, longitude: 127, accuracy: 10 } }); });
 expect(await screen.findByText(/매장은 있으나 비교할 영양 자료가 없습니다/)).toBeInTheDocument();
 expect(screen.queryByText(/현재 조건에 맞는 매장이 없습니다/)).not.toBeInTheDocument();
 expect(screen.getByRole('link', { name: /매장 출처: 상가정보/ })).toHaveAttribute('href', 'https://www.data.go.kr/data/15012005/openapi.do');
});


it('retains calorie and exact-size filters in a memory-only nearby request', async () => {
 const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
 render(<QueryClientProvider client={client}><CafeNearby filters={{ group: '라떼', q: '라떼', drinkName: '바닐라라떼', match: 'similar', includeRelated: true, maxKcal: 200, sizeLabel: 'Tall', sort: 'kcal', direction: 'desc' }} close={vi.fn()} /></QueryClientProvider>, { wrapper: MemoryRouter });
 fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
 await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.5, longitude: 127, accuracy: 10 } }); });
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalledWith(expect.objectContaining({ q: '라떼', drinkName: '바닐라라떼', match: 'similar', includeRelated: true, maxKcal: 200, sizeLabel: 'Tall', sort: 'distance', direction: 'asc' }), expect.any(AbortSignal)));
});

it('multi-selects whole-result brand facets, preserves brands on radius change and clears to closest', async () => {
 const facets = [{ brandSlug: 'mega', brandName: '메가커피', count: 3 }, { brandSlug: 'ediya', brandName: '이디야', count: 2 }];
 vi.mocked(api.searchCafeNearby).mockImplementation(async body => ({ ...empty, brandCounts: facets, totalStores: (body as { storeBrands: string[] }).storeBrands.length ? 0 : 5 }));
 setup();
 await screen.findByRole('option', { name: '서울특별시' }); fireEvent.change(screen.getByLabelText('시도'), { target: { value: '1100000000' } });
 await screen.findByRole('option', { name: '강남구' }); fireEvent.change(screen.getByLabelText('시군구'), { target: { value: '1168000000' } });
 fireEvent.click(await screen.findByRole('button', { name: '메가커피 3' }));
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ storeBrands: ['mega'], sort: 'distance', direction: 'asc' }), expect.any(AbortSignal)));
 expect(await screen.findByText(/선택한 브랜드의 매장이 없습니다/)).toBeInTheDocument();
 fireEvent.click(await screen.findByRole('button', { name: '이디야 2' }));
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ storeBrands: ['mega', 'ediya'] }), expect.any(AbortSignal)));
 fireEvent.click(screen.getByRole('button', { name: '500m' }));
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ storeBrands: ['mega', 'ediya'], radiusKm: 0.5 }), expect.any(AbortSignal)));
 fireEvent.click(screen.getByText('정렬: 가까운 순'));
 fireEvent.click(screen.getByRole('button', { name: '카페인 높은 순' }));
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ sort: 'caffeine', direction: 'desc' }), expect.any(AbortSignal)));
 fireEvent.click((await screen.findAllByRole('button', { name: '전체 보기' }))[0]);
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ storeBrands: [], sort: 'distance', direction: 'asc' }), expect.any(AbortSignal)));
});

it('ignores a late location hash after the user switches to an area', async () => {
 let finish!: (hash: string) => void;
 const fingerprint = vi.spyOn(preferences, 'nearbyFingerprint').mockImplementationOnce(() => new Promise(resolve => { finish = resolve; }));
 setup(); fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
 await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.5, longitude: 127, accuracy: 10 } }); });
 expect(fingerprint).toHaveBeenCalled(); expect(api.searchCafeNearby).not.toHaveBeenCalled();
 fireEvent.click(screen.getByRole('button', { name: '위치 변경' }));
 await screen.findByRole('option', { name: '서울특별시' }); fireEvent.change(screen.getByLabelText('시도'), { target: { value: '1100000000' } });
 await screen.findByRole('option', { name: '강남구' }); fireEvent.change(screen.getByLabelText('시군구'), { target: { value: '1168000000' } });
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalledWith(expect.objectContaining({ location: { kind: 'AREA', areaCode: '1168000000' } }), expect.any(AbortSignal)));
 await act(async () => { finish('current:late'); });
 expect(api.searchCafeNearby).toHaveBeenCalledTimes(1);
 expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ location: { kind: 'AREA', areaCode: '1168000000' } }), expect.any(AbortSignal));
});

it.each([false, true])('shows shared rows and visible branches/map, with advanced recipe options folded (quick=%s)', async quick => {
 const drink = (key: string, menuName: string) => ({ drinkKey: key, menuName, temperature: 'ICE', sizeLabel: 'R', sugarG: 10, caffeineMg: 100, kcal: 150, caffeineStatus: 'DISCLOSED', cupVolumeMl: 414, volumeSource: 'ROW', checkedAt: '2026-10-20' }) as unknown as NonNullable<CafeNearbyResult['items'][number]['selectedDrink']>;
 vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, totalStores: 1, matchedBrands: 1, items: [{ storeKey: 's', brandSlug: 'starbucks', brandName: '스타벅스', storeName: '스타벅스', branchName: '강남점', displayName: '스타벅스 강남점', address: '서울', latitude: 37.5, longitude: 127, distanceM: 100, mappingStatus: 'CONFIRMED', selectedDrink: drink('a', '카페 라떼'), variants: [drink('a', '카페 라떼'), drink('b', '아이스 카페 라떼')], selectionRequired: false, autoSelected: true, sourceAsOf: null, menuAvailability: 'UNVERIFIED' }] });
 const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
 render(<QueryClientProvider client={client}><CafeNearby filters={{ group: '라떼' }} quickRanking={quick ? 'caffeine' : undefined} close={vi.fn()} /></QueryClientProvider>, { wrapper: MemoryRouter });
 if (!quick) fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
 await waitFor(() => expect(getPosition).toHaveBeenCalled());
 await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.51, longitude: 127.01, accuracy: 10 } }); });
 const list = await screen.findByRole('table');
 expect(within(list).getAllByRole('cell', { name: /당류|카페인|칼로리/ })).toHaveLength(3);
 expect(list.querySelector('.cafe-brand-badge')).not.toBeNull();
 expect(list.querySelectorAll('.cafe-compact-metric')).toHaveLength(3);
 expect(within(list).getAllByText(/^출처 · /)).toHaveLength(1);
 expect(within(list).queryByText('상세 영양정보 · 출처')).not.toBeInTheDocument();
 fireEvent.click(screen.getByText(/주변 지점 1곳/));
 expect(within(screen.getByRole('list',{name:'주변 매장 목록'})).getByText('스타벅스 강남점')).toBeInTheDocument();
 expect(screen.getByRole('link', { name: '길찾기 ↗' })).toBeInTheDocument();
 expect(within(list).getByText(/^출처 · /).closest('details')).not.toHaveAttribute('open');
 expect(await screen.findByLabelText('매장 위치 지도')).toBeInTheDocument();
 expect(screen.getByText('다른 옵션 1개').closest('details')).not.toHaveAttribute('open');
 expect(screen.queryByRole('button', { name: /지도 (닫기|보기)/ })).toBeNull();
});

it('embedded results ignore saved legacy store-brand restrictions', async () => {
 const saved = vi.spyOn(preferences, 'readNearbyBrands').mockReturnValue(['starbucks']);
 const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
 render(<QueryClientProvider client={client}><CafeNearby embedded filters={{ maxSugar: 10 }} quickRanking="sugar" close={vi.fn()} /></QueryClientProvider>, { wrapper: MemoryRouter });
 await waitFor(() => expect(getPosition).toHaveBeenCalledTimes(1));
 await act(async () => getPosition.mock.calls[0][0]({ coords: { latitude: 37.5, longitude: 127, accuracy: 10 } }));
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ maxSugar: 10, storeBrands: [] }), expect.any(AbortSignal)));
 expect(saved).not.toHaveBeenCalled();
});

it('lets a shared variant control override a nearby row choice without requesting location again', async () => {
 const recipe = (key: string, size: string) => ({ drinkKey: key, menuName: '라떼', temperature: 'ICE', sizeLabel: size, sugarG: 10, caffeineMg: 100, kcal: 150, caffeineStatus: 'DISCLOSED', cupVolumeMl: 400, volumeSource: 'ROW', checkedAt: '2026-11-29' }) as NonNullable<CafeNearbyResult['items'][number]['selectedDrink']>;
 const regular = recipe('regular', 'R'); const large = recipe('large', 'L');
 vi.mocked(api.searchCafeNearby).mockImplementation(async body => ({ ...empty, items: [{ storeKey: 's', brandSlug: 'starbucks', brandName: '스타벅스', storeName: '스타벅스', branchName: '강남점', address: '서울', latitude: 37.5, longitude: 127, distanceM: 100, mappingStatus: 'CONFIRMED', selectedDrink: (body as { selectedDrinkKeys: string[] }).selectedDrinkKeys.includes('large') ? large : regular, variants: [regular, large], selectionRequired: false, autoSelected: false, sourceAsOf: null, menuAvailability: 'UNVERIFIED' }] }));
 const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
 const filters = { group: '라떼' };
 const ui = (selection: Record<string, string>) => <QueryClientProvider client={client}><CafeNearby embedded filters={filters} quickRanking="sugar" initialSelection={selection} close={vi.fn()} /></QueryClientProvider>;
 const view = render(ui({ starbucks: 'regular' }), { wrapper: MemoryRouter });
 await waitFor(() => expect(getPosition).toHaveBeenCalledTimes(1));
 await act(async () => getPosition.mock.calls[0][0]({ coords: { latitude: 37.5, longitude: 127, accuracy: 10 } }));
 fireEvent.click(await screen.findByText('다른 옵션 1개'));
 fireEvent.click(screen.getByRole('button', { name: '라떼 · ICE · L' }));
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ selectedDrinkKeys: ['large'] }), expect.any(AbortSignal)));
 view.rerender(ui({ starbucks: 'regular' }));
 await waitFor(() => expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ selectedDrinkKeys: ['regular'] }), expect.any(AbortSignal)));
 expect(getPosition).toHaveBeenCalledTimes(1);
});

it('compares each brand once and maps the complete radius across brand pages', async () => {
 const recipes = Array.from({ length: 21 }, (_, index) => ({ drinkKey: `recipe-${index}`, brandSlug: `brand-${index}`, brandName: `브랜드 ${index}`, menuName: '카페라떼', drinkName: '카페라떼', temperature: 'ICE', sizeLabel: 'R', sugarG: index === 20 ? 0 : index + 10, caffeineMg: index === 20 ? 0 : index + 100, kcal: index === 20 ? 0 : index + 150, caffeineStatus: 'DISCLOSED', cupVolumeMl: 400, volumeSource: 'ROW' }) as NonNullable<CafeNearbyResult['items'][number]['selectedDrink']>);
 const groups = recipes.map((recipe, index) => ({ brandSlug: recipe.brandSlug, brandName: recipe.brandName, selectedDrink: recipe, variants: [recipe], branches: Array.from({ length: index === 0 ? 2 : 1 }, (_, branch) => ({ storeKey: `store-${index}-${branch}`, brandSlug: recipe.brandSlug, brandName: recipe.brandName, displayName: `브랜드 ${index} 지점 ${branch}`, address: '서울', latitude: 37.5 + index * 0.0001, longitude: 127 + branch * 0.0001, distanceM: index * 10 + branch + 1 })) }));
 const points = groups.flatMap(group => group.branches);
 vi.mocked(api.searchCafeNearby).mockImplementation(async body => { const page = (body as { page: number }).page; return { ...empty, totalStores: 22, matchedBrands: 21, page, hasNext: page === 0, brandGroups: groups.slice(page * 20, (page + 1) * 20), mapStores: points, comparisonDrinks: recipes }; });
 const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
 render(<QueryClientProvider client={client}><CafeNearby embedded filters={{}} drinkName="카페라떼" quickRanking="sugar" close={vi.fn()} /></QueryClientProvider>, { wrapper: MemoryRouter });
 await waitFor(() => expect(getPosition).toHaveBeenCalledTimes(1));
 await act(async () => getPosition.mock.calls[0][0]({ coords: { latitude: 37.5, longitude: 127, accuracy: 10 } }));
 const table = await screen.findByRole('table');
 expect(within(table).getAllByRole('rowgroup')).toHaveLength(20);
 expect(within(table).queryByLabelText('당류 최저')).not.toBeInTheDocument();
 expect(await screen.findByLabelText('매장 위치 지도')).toHaveAttribute('data-pin-count', '22');
 expect(screen.getByText(/현재 20브랜드 \/ 전체 21브랜드/)).toBeInTheDocument();
 fireEvent.click(screen.getByRole('button', { name: '다음' }));
 await waitFor(() => expect(within(screen.getByRole('table')).getAllByRole('rowgroup')).toHaveLength(1));
 expect(within(screen.getByRole('table')).getByLabelText('당류 최저')).toBeInTheDocument();
 expect(screen.getByLabelText('매장 위치 지도')).toHaveAttribute('data-pin-count', '22');
 expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ groupByBrand: true, page: 1 }), expect.any(AbortSignal));
});

it('pairs all numbered branches with cards across brand pages and restores focus', async () => {
 const branch = (storeKey: string, brandSlug: string, displayName: string): CafeNearbyBranch => ({ storeKey, brandSlug, brandName: brandSlug, displayName, address: '서울', latitude: 37.5, longitude: 127, distanceM: 100 });
 const all = [branch('a1', 'a', 'A 첫 지점'), branch('a2', 'a', 'A 둘째 지점'), branch('b1', 'b', 'B 첫 지점')];
 vi.mocked(api.searchCafeNearby).mockImplementation(async body => {
  const page = (body as { page: number }).page;
  return { ...empty, size: 1, page, matchedBrands: 2, totalStores: 3, hasNext: page === 0, mapStores: all, brandGroups: [{ brandSlug: page ? 'b' : 'a', brandName: page ? 'b' : 'a', selectedDrink: null, variants: [], branches: page ? [all[2]] : all.slice(0, 2) }] };
 });
 setup(); fireEvent.click(screen.getByRole('button', { name: '현재 위치 사용' }));
 await act(async () => { getPosition.mock.calls[0][0]({ coords: { latitude: 37.51234567, longitude: 127.01234567, accuracy: 10 } }); });
 await screen.findByRole('button', { name: /1 A 첫 지점 지도에서 보기/ });
 expect(screen.getByRole('button', { name: /2 A 둘째 지점 지도에서 보기/ })).toBeInTheDocument();
 fireEvent.click(screen.getByRole('button', { name: '3. B 첫 지점 카드 보기' }));
 const cardButton = await screen.findByRole('button', { name: /3 B 첫 지점 지도에서 보기/ });
 await waitFor(() => expect(cardButton).toHaveFocus());
 expect(cardButton).toHaveAttribute('aria-pressed', 'true');
 expect(api.searchCafeNearby).toHaveBeenLastCalledWith(expect.objectContaining({ page: 1 }), expect.any(AbortSignal));
 fireEvent.click(cardButton);
 expect(document.querySelector('.cafe-nearby-map-pair')).toHaveFocus();
 expect(screen.getByText('검색 반경', { exact: false })).toHaveTextContent('500m');
 expect(document.querySelector('.cafe-nearby-panel > .cafe-nearby-map-pair')).not.toBeNull();
});

it('numbers distance pins and preview rows globally without changing brand paging order', async () => {
 const branch=(storeKey:string,brandSlug:string,distanceM:number):CafeNearbyBranch=>({storeKey,brandSlug,brandName:brandSlug,displayName:storeKey,address:'서울',latitude:37.5,longitude:127,distanceM});
 const far=branch('A 먼 지점','a',450),near=branch('B 가까운 지점','b',100);
 vi.mocked(api.searchCafeNearby).mockResolvedValue({...empty,matchedBrands:2,totalStores:2,mapStores:[far,near],brandGroups:[{brandSlug:'a',brandName:'a',selectedDrink:null,variants:[],branches:[far]},{brandSlug:'b',brandName:'b',selectedDrink:null,variants:[],branches:[near]}]});
 setup();fireEvent.click(screen.getByRole('button',{name:'현재 위치 사용'}));
 await act(async()=>getPosition.mock.calls[0][0]({coords:{latitude:37.5,longitude:127,accuracy:10}}));
 const list=screen.getByRole('list',{name:'주변 매장 목록'});
 await waitFor(()=>expect(within(list).getAllByRole('button')[0]).toHaveTextContent('B 가까운 지점'));
 expect(screen.getByRole('button',{name:'1. B 가까운 지점 카드 보기'})).toBeInTheDocument();
 expect(within(list).getAllByRole('button')[0]).toHaveTextContent('100m');
});
