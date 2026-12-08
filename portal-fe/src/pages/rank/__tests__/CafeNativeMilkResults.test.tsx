import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import * as api from '../../../api/rankingApi';
import type { CafeDrink, CafeDrinkPage, CafeNearbyResult } from '../../../api/rankingApi';
import CafeNativeMilkResults, { CafeNearbyNativeMilkResults } from '../CafeNativeMilkResults';
import CafeMilkBrandResults from '../CafeMilkBrandResults';

vi.mock('../../../api/rankingApi', () => ({ fetchCafeDrinks: vi.fn(), searchCafeNearby: vi.fn(), fetchCafeCollection: vi.fn(), fetchCafeBrands: vi.fn() }));
const row = (key: string, patch: Partial<CafeDrink> = {}): CafeDrink => ({ drinkKey: key, brandSlug: 'ediya', brandName: '이디야', menuName: '오트 라떼', temperature: 'ICE', sizeLabel: 'R', volumeMl: 300, cupVolumeMl: 300, volumeSource: 'ROW', kcal: 120, sugarG: 0, caffeineMg: 60, caffeineStatus: 'DISCLOSED', sourceUrl: 'https://example.com/menu', checkedAt: '2026-12-09', milkOptions: { status: 'native', nativeMilk: 'oat', options: [], sourceUrl: 'https://example.com/oat', checkedAt: '2026-12-09' }, allergens: '우유, 대두', ...patch } as CafeDrink);
const response = (rows: CafeDrink[]): CafeDrinkPage => ({ content: rows, totalElements: rows.length, page: 0, size: 200 });
function setup(props: Partial<Parameters<typeof CafeNativeMilkResults>[0]> = {}, sibling = false) {
  return render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><MemoryRouter initialEntries={['/cafe?milkOption=oat']}><main className="cafe-page"><CafeNativeMilkResults filters={{ milkOption: 'oat', verifiedAlternativeMilk: true }} {...props} />{sibling && <CafeMilkBrandResults filters={{ milkOption: 'oat' }} rows={[row('verified', { brandSlug: 'paul', brandName: '폴 바셋', menuName: '카페 라떼', milkOptions: { status: 'verified', options: ['oat'], sourceUrl: 'https://example.com', checkedAt: '2026-12-09' } })]} basis="serving" page={0} size={20} onPage={vi.fn()} />}</main></MemoryRouter></QueryClientProvider>);
}
beforeEach(() => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue(response([]));
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([]);
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([]);
});
afterEach(() => { cleanup(); vi.clearAllMocks(); });
it('keeps native menus separate from verified and named guidance with allergens, real variants, basis, source and detail', async () => {
  const recipes = [row('ice'), row('hot', { temperature: 'HOT', sizeLabel: 'L', cupVolumeMl: 400, volumeMl: 400, sugarG: 8 })];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue(response(recipes));
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([{ brandSlug: 'starbucks', finishedAt: '2026-12-09', menuStatus: 'ok', milkStatus: 'partial', changedRows: 0, publishedMilk: 0, options: [{ scope: 'product', menuName: '제주 말차 라떼', availability: 'named-product-statement', options: ['oat'], sourceUrl: 'https://example.com/named', checkedAt: '2026-12-09' }] }]);
  setup({ filters: { milkOption: 'oat', verifiedAlternativeMilk: true, basis: '100ml' } }, true);
  const native = await screen.findByRole('region', { name: '이디야 기본 우유 음료' });
  expect(within(native).getByText('공식 알레르기 표시: 우유, 대두')).toBeVisible();
  expect(within(native).getByRole('link', { name: '기본 우유 공식 출처' })).toHaveAttribute('href', 'https://example.com/oat');
  expect(within(native).getByText('100ml당 기준')).toBeVisible();
  expect(within(native).getByText('0g')).toBeVisible();
  fireEvent.change(within(native).getByRole('combobox'), { target: { value: 'hot' } });
  expect(within(native).getByText('2g')).toBeVisible();
  expect(within(native).getByRole('link', { name: /레시피 상세/ })).toHaveAttribute('href', '/cafe/drinks/hot?basis=100ml');
  expect(screen.getByRole('region', { name: '폴 바셋 대체 우유 안내' })).toBeVisible();
  expect(await screen.findByText('제주 말차 라떼')).toBeVisible();
  expect(api.fetchCafeDrinks).toHaveBeenCalledWith(expect.objectContaining({ nativeMilkOnly: true, verifiedAlternativeMilk: undefined, grouped: true }));
});
it('fails closed for legacy verified rows and filters out wrong milk, brand, temperature and nutrient matches', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue(response([row('verified', { milkOptions: { status: 'verified', options: ['oat'], sourceUrl: 'x', checkedAt: 'x' } }), row('wrong-milk', { milkOptions: { status: 'native', nativeMilk: 'soy', options: [], sourceUrl: 'x', checkedAt: 'x' } }), row('brand', { brandSlug: 'other' }), row('hot', { temperature: 'HOT' }), row('sugar', { sugarG: 30 })]));
  setup({ filters: { milkOption: 'oat', brand: ['ediya'], temperature: 'ICE', maxSugar: 1 } });
  expect(await screen.findByText('현재 조건에 맞는 기본 우유 음료 자료가 없습니다.')).toBeVisible();
  expect(screen.queryByRole('article')).toBeNull();
});
it('reports loading and failed requests without claiming an empty successful result', async () => {
  vi.mocked(api.fetchCafeDrinks).mockReturnValue(new Promise(() => {})); setup();
  expect(screen.getByText('기본 우유 음료를 불러오는 중입니다.')).toBeVisible(); cleanup();
  vi.mocked(api.fetchCafeDrinks).mockRejectedValue(new Error('unavailable')); setup();
  expect(await screen.findByText('기본 우유 음료를 불러오지 못했습니다.')).toBeVisible();
});
it('selects one brand at a time while counting the whole grouped result with one request', async () => {
  const recipes = Array.from({ length: 8 }, (_, index) => Array.from({ length: 4 }, (_, menu) => row(`${index}-${menu}`, { brandSlug: `b${index}`, brandName: `브랜드 ${index}`, menuName: `메뉴 ${menu}`, allergens: null }))).flat();
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ ...response([]), totalElements: 8, brandGroups: Array.from({ length: 8 }, (_, index) => ({ brandSlug: `b${index}`, brandName: `브랜드 ${index}`, menus: recipes.filter(recipe => recipe.brandSlug === `b${index}`).map(recipe => ({ brandSlug: recipe.brandSlug, brandName: recipe.brandName, representative: recipe, variants: [recipe] })) })) });
  setup();
  expect(await screen.findByText('전체 8개 브랜드 · 메뉴 32개 · 온도·크기별 레시피 32개')).toBeVisible();
  expect(screen.getAllByRole('article')).toHaveLength(3);
  fireEvent.click(screen.getByRole('button', { name: '브랜드 0 메뉴 더 보기' }));
  expect(screen.getAllByRole('article')).toHaveLength(4);
  const selector = screen.getByRole('combobox', { name: '기본 대체유 음료 브랜드' });
  expect(within(selector).getAllByRole('option')).toHaveLength(8);
  fireEvent.change(selector, { target: { value: 'b7' } });
  expect(screen.getAllByRole('heading', { level: 3 })).toHaveLength(1);
  expect(screen.getByRole('region', { name: '브랜드 7 기본 우유 음료' })).toBeVisible();
  expect(screen.queryByRole('region', { name: '브랜드 0 기본 우유 음료' })).toBeNull();
  expect(screen.getAllByRole('article')).toHaveLength(3);
  expect(api.fetchCafeDrinks).toHaveBeenCalledTimes(1);
});
it('does not fetch a national list without a nearby location or nearby brands', async () => {
  setup({ nearby: true, nearbyStatus: 'no-location' });
  expect(screen.getByText('지역을 선택하면 주변 브랜드의 음료를 볼 수 있습니다.')).toBeVisible();
  expect(api.fetchCafeDrinks).not.toHaveBeenCalled(); cleanup();
  setup({ nearby: true, nearbyStatus: 'success', nearbyBrands: [] });
  expect(screen.getByText('현재 조건에 맞는 기본 우유 음료 자료가 없습니다.')).toBeVisible();
  expect(api.fetchCafeDrinks).not.toHaveBeenCalled();
});
it('uses a private 500m browse request before querying all nearby present brands, excluding national-only brands', async () => {
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ brandCounts: [{ brandSlug: 'ediya', brandName: '이디야', count: 1 }] } as CafeNearbyResult);
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue(response([row('nearby'), row('far', { brandSlug: 'paul', brandName: '폴 바셋' })]));
  render(<QueryClientProvider client={new QueryClient()}><MemoryRouter><CafeNearbyNativeMilkResults filters={{ milkOption: 'oat' }} position={{ kind: 'MANUAL', lat: 37, lng: 127 }} radiusKm={0.5} /></MemoryRouter></QueryClientProvider>);
  expect(await screen.findByRole('region', { name: '이디야 기본 우유 음료' })).toBeVisible();
  expect(screen.queryByText('폴 바셋')).toBeNull();
  expect(api.searchCafeNearby).toHaveBeenCalledWith(expect.objectContaining({ radiusKm: 0.5, browseStores: true, location: { kind: 'MANUAL', lat: 37, lng: 127 } }), expect.any(AbortSignal));
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenCalledWith(expect.objectContaining({ brand: ['ediya'] })));
  expect(JSON.stringify(vi.mocked(api.fetchCafeDrinks).mock.calls)).not.toContain('127');
});
it('retains the selected actual recipe when returning to the same results', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue(response([row('return-ice', { menuName: '귀리 커피' }), row('return-hot', { menuName: '귀리 커피', temperature: 'HOT' })]));
  setup();
  const select = await screen.findByRole('combobox');
  fireEvent.change(select, { target: { value: 'return-hot' } });
  cleanup(); setup();
  expect(await screen.findByRole('combobox')).toHaveValue('return-hot');
});
it('clears the previous nearby scope immediately when the selected radius changes', async () => {
  vi.mocked(api.searchCafeNearby).mockResolvedValueOnce({ brandCounts: [{ brandSlug: 'ediya', brandName: '이디야', count: 1 }] } as CafeNearbyResult).mockReturnValueOnce(new Promise(() => {}));
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue(response([row('initial-radius')]));
  const client = new QueryClient();
  const position = { kind: 'MANUAL' as const, lat: 37, lng: 127 };
  const view = (radiusKm: number) => <QueryClientProvider client={client}><MemoryRouter><CafeNearbyNativeMilkResults filters={{ milkOption: 'oat' }} position={position} radiusKm={radiusKm} /></MemoryRouter></QueryClientProvider>;
  const mounted = render(view(3));
  expect(await screen.findByRole('region', { name: '이디야 기본 우유 음료' })).toBeVisible();
  mounted.rerender(view(0.5));
  expect(screen.queryByRole('article')).toBeNull();
  expect(screen.getByText('기본 우유 음료를 불러오는 중입니다.')).toBeVisible();
  expect(api.fetchCafeDrinks).toHaveBeenCalledTimes(1);
});

it('merges ingredient and nutrition source links when the official URL is the same', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue(response([row('same-source', { officialSourceUrl: 'https://example.com/oat' })]));
  setup();
  const brand = await screen.findByRole('region', { name: '이디야 기본 우유 음료' });
  expect(within(brand).getByRole('link', { name: '공식 출처' })).toHaveAttribute('href', 'https://example.com/oat');
  expect(within(brand).queryByRole('link', { name: '영양·알레르기 출처' })).toBeNull();
  expect(within(brand).getAllByRole('link')).toHaveLength(2);
});
