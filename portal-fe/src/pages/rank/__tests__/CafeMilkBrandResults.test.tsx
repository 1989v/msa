import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter, useLocation } from 'react-router-dom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import type { CafeCollectionBrand, CafeDrink } from '../../../api/rankingApi';
import * as api from '../../../api/rankingApi';
import CafeMilkBrandResults from '../CafeMilkBrandResults';
import { groupCafeMilkCards } from '../cafeCollectionEvidence';
import { cafeTemperatureCards } from '../cafeTemperatureCards';
import css from '../CafePage.css?raw';

const originalScrollBy = HTMLElement.prototype.scrollBy;
const originalScrollTo = HTMLElement.prototype.scrollTo;

vi.mock('../../../api/rankingApi', () => ({ fetchCafeCollection: vi.fn(), fetchCafeBrands: vi.fn(), fetchCafeDrinks: vi.fn() }));
const recipe = (drinkKey: string, brandSlug = 'paul', patch: Partial<CafeDrink> = {}) => ({ drinkKey, brandSlug, brandName: brandSlug === 'paul' ? '폴 바셋' : '스타벅스', menuName: `음료 ${drinkKey}`, temperature: 'ICE', volumeMl: 360, cupVolumeMl: 360, volumeSource: 'ROW', kcal: 100, sugarG: 0, caffeineMg: 50, caffeineStatus: 'DISCLOSED', sourceUrl: `https://example.com/${drinkKey}`, checkedAt: '2026-12-07', ...patch } as CafeDrink);
const evidence = (brandSlug: string, options: CafeCollectionBrand['options']): CafeCollectionBrand => ({ brandSlug, options, finishedAt: '2026-12-07T00:00:00Z', menuStatus: 'ok', milkStatus: 'partial', changedRows: 0, publishedMilk: 0 });
const named = { scope: 'product' as const, availability: 'named-product-statement', options: ['soy', 'oat'], menuName: '제주 말차 라떼', sourceUrl: 'https://example.com/named', sourcePublishedAt: '2026-01-28', checkedAt: '2026-12-07' };
const historical = { scope: 'brand' as const, availability: 'historical-campaign-statement', options: ['oat'], sourceUrl: 'https://example.com/old', sourcePublishedAt: '2021-09-23', checkedAt: '2026-12-07' };
function CurrentRoute() { const location = useLocation(); return <output data-testid="current-route">{location.pathname}{location.search}</output>; }
const setup = (rows: CafeDrink[], patch: Partial<Parameters<typeof CafeMilkBrandResults>[0]> = {}) => render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><MemoryRouter initialEntries={['/cafe?milkOption=oat']}><CurrentRoute /><main className="cafe-page"><CafeMilkBrandResults filters={{ milkOption: 'oat' }} rows={rows} minimumRows={rows} basis="serving" page={0} size={20} onPage={vi.fn()} {...patch} /></main></MemoryRouter></QueryClientProvider>);
beforeEach(() => {
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([]);
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([{ brandSlug: 'starbucks', brandName: '스타벅스' }, { brandSlug: 'paul', brandName: '폴 바셋' }] as Awaited<ReturnType<typeof api.fetchCafeBrands>>);
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals(); HTMLElement.prototype.scrollBy = originalScrollBy; HTMLElement.prototype.scrollTo = originalScrollTo; });

it('groups the complete sorted scope in first-recipe order before brand pagination', () => {
  const rows = [{ brandSlug: 'b', key: 1 }, { brandSlug: 'a', key: 2 }, { brandSlug: 'b', key: 3 }];
  expect([...groupCafeMilkCards(rows)].map(([slug, group]) => [slug, group.map(row => row.key)])).toEqual([['b', [1, 3]], ['a', [2]]]);
});
it('keeps all 57 eligible Paul drinks together with single heading and full-scope extrema across brand pages', async () => {
  const rows = Array.from({ length: 57 }, (_, index) => recipe(`p-${index}`, 'paul', { sugarG: index + 1 }));
  rows.splice(1, 0, recipe('best-starbucks', 'starbucks', { sugarG: 0 }));
  const onPage = vi.fn();
  setup(rows, { size: 1, onPage });
  const paul = screen.getByRole('region', { name: '폴 바셋 대체 우유 안내' });
  expect(within(paul).getAllByRole('table')).toHaveLength(57);
  expect(within(paul).getByRole('link', { name: /음료 p-56/ })).toHaveAttribute('href', '/cafe/drinks/p-56?basis=serving');
  expect(screen.getAllByRole('heading', { name: '폴 바셋' })).toHaveLength(1);
  expect(screen.queryByRole('region', { name: '스타벅스 대체 우유 안내' })).toBeNull();
  expect(within(paul).queryByRole('img', { name: '당류 최저' })).toBeNull();
  const pagination = screen.getByRole('navigation', { name: '브랜드 페이지' });
  fireEvent.click(within(pagination).getByRole('button', { name: '다음' }));
  expect(onPage).toHaveBeenCalledWith(1);
  await waitFor(() => expect(api.fetchCafeCollection).toHaveBeenCalledTimes(1));
});
it('unifies recipe, current named card and historical/store guidance without inventing guidance-only drinks', async () => {
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([
    evidence('starbucks', [named, historical]),
    evidence('paul', [{ ...historical, scope: 'store', availability: 'listed-at-store', storeName: '강남점' }]),
  ]);
  setup([recipe('verified', 'starbucks')], { nearby: true });
  const region = await screen.findByRole('region', { name: '폴 바셋 대체 우유 안내' });
  expect(within(region).queryByRole('table')).toBeNull();
  expect(within(region).queryByRole('group', { name: '폴 바셋 음료' })).toBeNull();
  const starbucks = screen.getByRole('region', { name: '스타벅스 대체 우유 안내' });
  expect(within(starbucks).getAllByRole('heading', { name: '스타벅스' })).toHaveLength(1);
  const rail = within(starbucks).getByRole('group', { name: '스타벅스 음료' });
  expect(within(rail).getByText('제주 말차 라떼')).toBeVisible();
  expect(within(rail).getByText(/두유 · 오트/)).not.toBeVisible();
  fireEvent.click(within(within(rail).getByText('제주 말차 라떼').closest('article')!).getByText(/^출처 ·/, { selector: 'summary' }));
  expect(within(rail).getByText(/두유 · 오트/)).toBeVisible();
  expect(within(rail).getByRole('link', { name: '공식 안내 ↗' })).toHaveAttribute('href', named.sourceUrl);
  expect(within(starbucks).getByText(/2021-09-23 당시 공식 안내 · 현재 제공 여부 미확인/)).toBeVisible();
  expect(screen.getByText(/현재 위치 주변 매장의 제공 여부와 재고는 확인되지 않았습니다/)).toBeVisible();
});
it.each(['녹차', '말차라떼', '그린티라떼'])('shows a named-only card for alias %s and no invented nutrition or single-item controls', async q => {
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([evidence('starbucks', [named])]);
  setup([], { filters: { milkOption: 'soy', q } });
  const region = await screen.findByRole('region', { name: '스타벅스 대체 우유 안내' });
  expect(within(region).getByRole('group', { name: '스타벅스 음료' }).children).toHaveLength(1);
  expect(within(region).queryByRole('table')).toBeNull();
  expect(within(region).queryByRole('button', { name: /음료/ })).toBeNull();
  expect(within(region).getByText(/온도·크기별 변경 여부 미확인/)).not.toBeVisible();
  fireEvent.click(within(region).getByText(/^출처 ·/, { selector: 'summary' }));
  expect(within(region).getByText(/온도·크기별 변경 여부 미확인/)).toBeVisible();
  expect(screen.queryByText('현재 조건의 메뉴 0개')).toBeNull();
  expect(screen.queryByText('세 영양소 함께 비교')).toBeNull();
  expect(within(region).getByRole('group', { name: '스타벅스 음료' })).toHaveClass('cafe-brand-carousel--single');
});
it('keeps exact-menu official evidence with its recipe and does not add a duplicate tile', async () => {
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([evidence('starbucks', [named])]);
  setup([recipe('exact', 'starbucks', { menuName: '제주 말차 라떼' })]);
  await screen.findByText(/2026-01-28 공식 안내/);
  expect(screen.getByRole('group', { name: '스타벅스 음료' }).children).toHaveLength(1);
  expect(screen.getByRole('link', { name: '제주 말차 라떼 기본 영양정보 비교 ›' })).toBeVisible();
});
it('preserves the HOT/ICE selector and exact action identity inside the brand carousel', () => {
  const hot = recipe('hot', 'paul', { menuName: '라떼', temperature: 'HOT' });
  const ice = recipe('ice', 'paul', { menuName: '라떼' });
  const cards = cafeTemperatureCards([hot, ice]);
  setup(cards.map(card => card.representative), { temperatureCards: cards });
  fireEvent.click(screen.getByRole('button', { name: 'ICE' }));
  expect(screen.getByRole('link', { name: /라떼 ICE/ })).toHaveAttribute('href', '/cafe/drinks/ice?basis=serving');
});
it('only shows overflow navigation when needed and supports keyboard, edge state and reduced motion', async () => {
  const width = vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockReturnValue(300);
  const scrollWidth = vi.spyOn(HTMLElement.prototype, 'scrollWidth', 'get').mockReturnValue(900);
  const scrollBy = vi.fn(); const scrollTo = vi.fn();
  HTMLElement.prototype.scrollBy = scrollBy; HTMLElement.prototype.scrollTo = scrollTo;
  vi.stubGlobal('matchMedia', vi.fn(() => ({ matches: true, addEventListener: vi.fn(), removeEventListener: vi.fn() })));
  setup([recipe('one'), recipe('two'), recipe('three')]);
  const rail = screen.getByRole('group', { name: '폴 바셋 음료' });
  const previous = await screen.findByRole('button', { name: '폴 바셋 이전 음료' });
  expect(previous).toBeDisabled();
  fireEvent.click(screen.getByRole('button', { name: '폴 바셋 다음 음료' }));
  expect(scrollBy).toHaveBeenLastCalledWith({ left: 270, behavior: 'auto' });
  fireEvent.keyDown(rail, { key: 'ArrowRight' });
  fireEvent.keyDown(rail, { key: 'End' });
  expect(scrollTo).toHaveBeenCalledWith({ left: 900, behavior: 'auto' });
  rail.scrollLeft = 600; fireEvent.scroll(rail);
  expect(screen.getByRole('button', { name: '폴 바셋 다음 음료' })).toBeDisabled();
  cleanup();
  setup([recipe('one'), recipe('two'), recipe('three')]);
  expect(screen.getByRole('group', { name: '폴 바셋 음료' }).scrollLeft).toBe(600);
  scrollWidth.mockReturnValue(300); width.mockReturnValue(300); fireEvent(window, new Event('resize'));
  expect(screen.queryByRole('button', { name: '폴 바셋 다음 음료' })).toBeNull();
  expect(css).toContain('overflow-x: auto;'); expect(css).toContain('scroll-snap-type: x mandatory;'); expect(css).toContain('grid-template-columns: repeat(3, minmax(0, 1fr))');
  expect(css).toContain('align-items: start;');
});
it('keeps a real zero nutrition value and an explicit empty evidence state', async () => {
  setup([recipe('zero', 'paul', { sugarG: 0 })]);
  expect(screen.getByLabelText(/당류 0g/)).toBeVisible();
  cleanup(); setup([]);
  expect(await screen.findByText('현재 조건에 맞는 브랜드·매장 우유 옵션 안내가 없습니다.')).toBeVisible();
});

it('places current named evidence before current guidance and historical-only brands', async () => {
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([
    evidence('old', [historical]),
    evidence('paul', [{ ...historical, availability: 'listed-at-store', scope: 'store' }]),
    evidence('starbucks', [named]),
  ]);
  setup([]);
  await screen.findByRole('group', { name: '스타벅스 음료' });
  expect(screen.getAllByRole('region', { name: /대체 우유 안내/ }).map(region => region.getAttribute('aria-label'))).toEqual(['스타벅스 대체 우유 안내', '폴 바셋 대체 우유 안내', 'old 대체 우유 안내']);
});

it('keeps brand heading/count/controls together and card actions in a flowing footer', async () => {
  vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockReturnValue(300);
  vi.spyOn(HTMLElement.prototype, 'scrollWidth', 'get').mockReturnValue(900);
  setup([recipe('first'), recipe('second')], { renderDetails: () => <a href="/cafe/nearby">주변 매장 지도</a> });
  const heading = screen.getByRole('heading', { name: '폴 바셋' });
  const header = heading.closest('.cafe-brand-carousel-header')! as HTMLElement;
  expect(within(header).getByText('음료 2개')).toBeVisible();
  expect(await within(header).findByRole('button', { name: '폴 바셋 다음 음료' })).toBeVisible();
  const card = screen.getByRole('table', { name: '폴 바셋 음료 first 영양정보' });
  const footer = card.querySelector('.cafe-card-footer')! as HTMLElement;
  expect(within(footer).getByRole('button', { name: /비교 선택/ })).toBeVisible();
  expect(within(footer).getByText('출처 · 2026-12-07')).toBeVisible();
  expect(within(footer).getByRole('link', { name: '주변 매장 지도' })).toBeVisible();
  fireEvent.click(within(footer).getByText('출처 · 2026-12-07'));
  expect(await within(footer).findByRole('link', { name: /공식/ })).toHaveAttribute('href', 'https://example.com/first');
});

it('shows one menu position per exact name, switches complete verified recipes and restores the chosen size on return', async () => {
  const grand = recipe('variant-grand', 'paul', { menuName: '너티 멜로우 콜드브루', sizeLabel: 'Grand', sugarG: 20, caffeineMg: 200, kcal: 300 });
  const standard = recipe('variant-standard', 'paul', { menuName: grand.menuName, sizeLabel: 'Standard', sugarG: 2, caffeineMg: 50, kcal: 100 });
  setup([grand, standard, recipe('other-menu')]);
  expect(screen.getByText('음료 2개')).toBeVisible();
  expect(screen.getAllByRole('table')).toHaveLength(2);
  const select = screen.getByRole('combobox', { name: `폴 바셋 ${grand.menuName} 레시피 선택` });
  expect(select).toHaveValue(grand.drinkKey);
  expect(screen.getByRole('link', { name: /너티 멜로우 콜드브루/ })).toHaveAttribute('href', `/cafe/drinks/${grand.drinkKey}?basis=serving`);
  fireEvent.change(select, { target: { value: standard.drinkKey } });
  const card = screen.getByRole('table', { name: `폴 바셋 ${grand.menuName} 영양정보` });
  expect(within(card).getByLabelText(/^당류 2g/)).toBeVisible();
  expect(within(card).getByRole('link', { name: /너티 멜로우 콜드브루/ })).toHaveAttribute('href', `/cafe/drinks/${standard.drinkKey}?basis=serving`);
  expect(within(card).getByRole('button', { name: /ICE Standard 비교 선택/ })).toBeVisible();
  expect(within(card).queryByLabelText(/당류 20g/)).toBeNull();
  expect(screen.getAllByText(/수치 확인 3 \/ 3개/)).toHaveLength(3);
  expect(screen.getByText('현재 조건의 레시피 3개')).toBeVisible();
  cleanup();
  setup([grand, standard]);
  expect(screen.getByRole('combobox', { name: `폴 바셋 ${grand.menuName} 레시피 선택` })).toHaveValue(standard.drinkKey);
});

it('groups sizes without merging near names and preserves an existing HOT/ICE pair inside the selected size', () => {
  const hot = recipe('paired-hot', 'paul', { menuName: '바닐라 라떼', temperature: 'HOT', sizeLabel: 'Small' });
  const ice = recipe('paired-ice', 'paul', { menuName: hot.menuName, sizeLabel: 'Small' });
  const large = recipe('large-only', 'paul', { menuName: hot.menuName, sizeLabel: 'Large', kcal: 200 });
  const distinct = recipe('distinct-name', 'paul', { menuName: '바닐라 오트 라떼' });
  const cards = cafeTemperatureCards([hot, ice, large, distinct]);
  setup(cards.map(card => card.representative), { temperatureCards: cards });
  expect(screen.getAllByRole('table')).toHaveLength(2);
  expect(screen.getByText('음료 2개')).toBeVisible();
  fireEvent.click(screen.getByRole('button', { name: 'ICE' }));
  expect(screen.getAllByRole('link').find(link => link.getAttribute('href') === '/cafe/drinks/paired-ice?basis=serving')!).toHaveAttribute('href', '/cafe/drinks/paired-ice?basis=serving');
  const select = screen.getByRole('combobox', { name: '폴 바셋 바닐라 라떼 레시피 선택' });
  fireEvent.change(select, { target: { value: cards.find(card => card.representative.drinkKey === large.drinkKey)!.key } });
  expect(screen.queryByRole('button', { name: 'ICE' })).toBeNull();
  expect(screen.getAllByRole('link').find(link => link.getAttribute('href') === '/cafe/drinks/large-only?basis=serving')!).toHaveAttribute('href', '/cafe/drinks/large-only?basis=serving');
});

it('joins only the same named catalogue menu, shows selected base nutrition and real detail destinations', async () => {
  const hot = recipe('official-hot', 'starbucks', { menuName: '(Tall) HOT 제주 말차 라떼', temperature: 'HOT', sizeLabel: 'Tall', sugarG: 18, caffeineMg: 90, kcal: 180 });
  const ice = recipe('official-ice', 'starbucks', { menuName: '제주 말차 라떼 (ICE)', sugarG: 36, caffeineMg: 180, kcal: 360 });
  const excluded = [recipe('other-brand', 'paul', { menuName: named.menuName }), recipe('flavor', 'starbucks', { menuName: '제주 바닐라 말차 라떼' }), recipe('alias', 'starbucks', { menuName: '제주 녹차 라떼' })];
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([evidence('starbucks', [named, historical])]);
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [hot, ice, ...excluded], totalElements: 5, page: 0, size: 200 });
  setup([recipe('verified')], { basis: '100ml', nearby: true });
  const selector = await screen.findByRole('combobox', { name: '스타벅스 제주 말차 라떼 기본 레시피 선택' });
  expect(within(selector).getAllByRole('option')).toHaveLength(2);
  const card = selector.closest('article')!;
  expect(within(card).getByLabelText(/^당류 5g/)).toBeVisible();
  expect(within(card).getByLabelText(/^카페인 25mg/)).toBeVisible();
  expect(within(card).getByLabelText(/^칼로리 50kcal/)).toBeVisible();
  expect(within(card).getByText('기본 레시피 수치 · 100ml당')).toBeVisible();
  expect(card.querySelector('.cafe-compact-name')).not.toHaveTextContent('Tall · 360ml');
  expect(card.querySelector('.cafe-card-footer')!.children).toHaveLength(2);
  expect(within(card).getAllByRole('link').filter(link => link.getAttribute('href')?.startsWith('/cafe/drinks/'))).toHaveLength(1);
  expect(within(card).getByText(/우유 변경 후 영양정보와 온도·크기별/)).not.toBeVisible();
  fireEvent.click(within(card).getByText(/^출처 ·/, { selector: 'summary' }));
  expect(within(card).getByRole('link', { name: '공식 영양정보 원문 ↗' })).toBeVisible();
  expect(within(card).getByRole('link', { name: '공식 안내 ↗' })).toHaveAttribute('href', named.sourceUrl);
  expect(within(card).getByRole('link', { name: '제주 말차 라떼 기본 영양정보 비교 ›' })).toBeVisible();
  expect(within(card).getByText(/우유 변경 후 영양정보와 온도·크기별/)).toBeVisible();
  expect(within(card).queryByRole('img', { name: /최저/ })).toBeNull();
  expect(screen.getByText('온도·크기별 우유 변경 확인 레시피 1개 · 공식 메뉴 안내 1개')).toBeVisible();
  expect(screen.getAllByRole('region', { name: /대체 우유 안내/ })[0]).toHaveAttribute('aria-label', '스타벅스 대체 우유 안내');
  fireEvent.change(selector, { target: { value: ice.drinkKey } });
  expect(within(card).getByLabelText(/^당류 10g/)).toBeVisible();
  const detail = within(card).getByRole('link', { name: /ICE 기본 레시피 상세/ });
  expect(detail).toHaveAttribute('href', '/cafe/drinks/official-ice?basis=100ml');
  fireEvent.click(detail);
  expect(screen.getByTestId('current-route')).toHaveTextContent('/cafe/drinks/official-ice?basis=100ml');
  expect(api.fetchCafeDrinks).toHaveBeenCalledWith({ brand: ['starbucks'], q: named.menuName, match: 'all', page: 0, size: 200 });
  expect(api.fetchCafeDrinks).toHaveBeenCalledTimes(1);
});

it('keeps zero verified recipes distinct from named alternatives, and applies temperature and size constraints', async () => {
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([evidence('starbucks', [named])]);
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [recipe('hot', 'starbucks', { menuName: named.menuName, temperature: 'HOT', sizeLabel: 'Tall' }), recipe('ice', 'starbucks', { menuName: named.menuName, sizeLabel: 'Tall' })], totalElements: 2, page: 0, size: 200 });
  setup([], { filters: { milkOption: 'soy', temperature: 'HOT', sizeLabel: 'Tall' } });
  expect(await screen.findByRole('link', { name: /HOT 기본 레시피 상세/ })).toHaveAttribute('href', '/cafe/drinks/hot?basis=serving');
  expect(screen.queryByRole('link', { name: /ICE 기본 레시피 상세/ })).toBeNull();
  expect(screen.getByText('온도·크기별 우유 변경 확인 레시피 0개 · 공식 메뉴 안내 1개')).toBeVisible();
  expect(screen.queryByText('현재 조건의 레시피 1개')).toBeNull();
});

it.each([{ brand: ['paul'] }, { q: '초코' }, { maxSugar: 5 }, { caffeine: 'decaf' as const }])('excludes unproven named options for active constraints %j without querying unrelated brands', async constraints => {
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([evidence('starbucks', [named])]);
  setup([], { filters: { milkOption: 'oat', ...constraints } });
  await waitFor(() => expect(api.fetchCafeCollection).toHaveBeenCalledTimes(1));
  expect(screen.queryByRole('region', { name: '스타벅스 대체 우유 안내' })).toBeNull();
  expect(api.fetchCafeDrinks).not.toHaveBeenCalled();
});

it('caps lookups at eight current named menus and never fetches store or historical guidance', async () => {
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([evidence('starbucks', [historical, { ...historical, availability: 'listed-at-store', scope: 'store' }, ...Array.from({ length: 10 }, (_, index) => ({ ...named, menuName: `공식 메뉴 ${index}` }))])]);
  setup([]);
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenCalledTimes(8));
  expect(vi.mocked(api.fetchCafeDrinks).mock.calls.every(([filters]) => filters.brand?.join() === 'starbucks' && filters.size === 200 && filters.page === 0)).toBe(true);
});

it('keeps scroll positions separate by section and brand on the same route', async () => {
  const { default: CafeBrandCarousel } = await import('../CafeBrandCarousel');
  const view = () => <MemoryRouter initialEntries={['/cafe?scroll-sections=test']}><CafeBrandCarousel section="changed" slug="same" name="같은 브랜드" count={2}><div>변경 메뉴</div></CafeBrandCarousel><CafeBrandCarousel section="native" slug="same" name="같은 브랜드" count={2}><div>기본 메뉴</div></CafeBrandCarousel></MemoryRouter>;
  render(view());
  const [changed, native] = screen.getAllByRole('group', { name: '같은 브랜드 음료' });
  changed.scrollLeft = 140; fireEvent.scroll(changed);
  native.scrollLeft = 280; fireEvent.scroll(native);
  cleanup(); render(view());
  const restored = screen.getAllByRole('group', { name: '같은 브랜드 음료' });
  expect(restored[0].scrollLeft).toBe(140);
  expect(restored[1].scrollLeft).toBe(280);
});
