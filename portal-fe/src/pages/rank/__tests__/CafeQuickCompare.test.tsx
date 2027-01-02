import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, expect, it, vi } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import * as api from '../../../api/rankingApi';
import CafeQuickCompare from '../CafeQuickCompare';
vi.mock('../../../api/rankingApi', () => ({ fetchCafeDrinks: vi.fn(), fetchCafeBrands: vi.fn(), fetchCafeCollection: vi.fn(), fetchCafeDrinkNames: vi.fn(), fetchCafeShortcuts: vi.fn(), recordCafeShortcut: vi.fn() }));
vi.mock('../useCafeDesktop', () => ({ useCafeDesktop: () => false }));
vi.mock('../CafeNearby', () => ({ default: () => <p>Nearby</p> }));
const recipe = (key: string, patch: Partial<CafeDrink> = {}) => ({ drinkKey: key, brandSlug: 'a', brandName: 'A브랜드', menuName: '라떼', sugarG: 10, caffeineMg: 20, kcal: 100, caffeineStatus: 'DISCLOSED', temperature: 'ICE', sizeLabel: 'R', checkedAt: '2026-12-01', matchType: 'EXACT', ...patch } as CafeDrink);
const ice = recipe('ice'), hot = recipe('hot', { temperature: 'HOT', sugarG: 0 }), other = recipe('other', { brandSlug: 'b', brandName: 'B브랜드', sugarG: 2 });
beforeEach(() => {
  sessionStorage.removeItem('cafe:summary-open');
  vi.clearAllMocks();
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([]);
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([{ brandSlug: 'a', brandName: 'A브랜드', count: 2, sourceUrls: [], checkedAt: '2026-12-01' }]);
  vi.mocked(api.fetchCafeDrinkNames).mockResolvedValue([]);
  vi.mocked(api.fetchCafeShortcuts).mockResolvedValue({ entries: [], source: 'FALLBACK' } as never);
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [ice, other], totalElements: 2, page: 0, size: 200, brandGroups: [{ brandSlug: 'a', brandName: 'A브랜드', menus: [{ brandSlug: 'a', brandName: 'A브랜드', representative: ice, variants: [ice, hot] }] }, { brandSlug: 'b', brandName: 'B브랜드', menus: [{ brandSlug: 'b', brandName: 'B브랜드', representative: other, variants: [other] }] }] });
});
function setup(path: string) { render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><MemoryRouter initialEntries={[path]}><CafeQuickCompare nearbyEnabled={false} /></MemoryRouter></QueryClientProvider>); }
it('paginates complete brands with global extrema and direct HOT/ICE recipe discovery', async () => {
  setup('/cafe?q=라떼&sort=sugar&size=1');
  const table = await screen.findByRole('table');
  expect(within(table).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/hot?basis=serving');
  expect(within(table).getByLabelText('당류 최저')).toBeInTheDocument();
  expect(screen.getByText('현재 조건의 레시피 3개')).toBeInTheDocument();
  // 요약은 세 수치만 보인 채 시작하고, 온도별 개수와 레시피 이름은 펼쳐야 나온다.
  expect(screen.queryByText(/ICE 2개 · HOT 1개/)).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: '자세히' }));
  expect(screen.getByText(/ICE 2개 · HOT 1개/)).toBeInTheDocument();
  fireEvent.click(within(screen.getByRole('navigation', { name: '브랜드 페이지' })).getByRole('button', { name: '다음' }));
  await waitFor(() => expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/other?basis=serving'));
  expect(within(screen.getByRole('table')).queryByLabelText('당류 최저')).toBeNull();
  expect(screen.getByText('현재 조건의 레시피 3개')).toBeInTheDocument();
});
it('browses brands through links to each brand page instead of a drink name filter', async () => {
  setup('/cafe');
  fireEvent.click(screen.getByText('브랜드로 둘러보기'));
  const browse = screen.getByRole('navigation', { name: '전체 브랜드 둘러보기' });
  expect(await within(browse).findByRole('link', { name: 'A브랜드' })).toHaveAttribute('href', '/cafe/brand/a');
  expect(within(browse).queryByRole('button')).toBeNull();
});
it('brand autocomplete selects the canonical brand and clears stale drink identity', async () => {
  vi.mocked(api.fetchCafeDrinkNames).mockResolvedValue([{ drinkName: '카페브랜드', brandSlug: 'cafe-brand', rowCount: 2, brandCount: 1 }]);
  setup('/cafe?view=compare');
  const input = screen.getByRole('combobox', { name: '메뉴 검색' });
  fireEvent.focus(input); fireEvent.change(input, { target: { value: '카페브랜드' } });
  const suggestion = await screen.findByRole('option', { name: '카페브랜드' });
  fireEvent.click(suggestion);
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ brand: ['cafe-brand'], q: undefined, drinkName: undefined })));
});
it('offers explicit quick decaf, sugar and verified milk conditions without inventing availability', async () => {
  setup('/cafe');
  expect(within(screen.getByRole('navigation', { name: '빠른 음료 조건' })).getByRole('button', { name: '디카페인' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: '당류 10g 이하' })).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: '대체유 음료 찾기' }));
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ verifiedAlternativeMilk: true })));
  expect(await screen.findByText('온도·크기별 우유 변경 확인 레시피 0개 · 공식 메뉴 안내 0개')).toBeInTheDocument();
  expect(screen.queryByRole('table')).toBeNull();
});
it('shows the approved copy with a concise mobile field and explicit brand help', () => {
  setup('/cafe');
  expect(screen.getByRole('heading', { name: '오늘 마실 음료, 더 쉽고 똑똑하게 비교하세요.' })).toBeInTheDocument();
  expect(screen.getByText('카페별 음료의 칼로리·당류·카페인을 한눈에 비교해 보세요.')).toBeInTheDocument();
  expect(screen.getByRole('combobox')).toHaveAttribute('placeholder', '음료·브랜드 검색');
  expect(screen.getByRole('combobox')).toHaveAccessibleDescription(/어떤 음료를 찾으세요\?.*브랜드명으로도 검색/);
});
it('keeps the same search field and accessible scope switch usable in nearby and national modes', async () => {
  setup('/cafe');
  const search = screen.getByRole('combobox', { name: '메뉴 검색' });
  const scope = screen.getByRole('switch', { name: '내 주변' });
  expect(scope).toHaveAttribute('aria-checked', 'false');
  expect(scope.closest('form')).toBe(search.closest('form'));
  fireEvent.click(scope);
  expect(screen.getByRole('switch', { name: '내 주변' })).toHaveAttribute('aria-checked', 'true');
  expect(screen.getByRole('combobox', { name: '메뉴 검색' })).toBe(search);
  fireEvent.change(search, { target: { value: '카페라떼' } });
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ q: '카페라떼' })));
  expect(screen.getByRole('switch', { name: '내 주변' })).toHaveAttribute('aria-checked', 'true');
  fireEvent.click(screen.getByRole('switch', { name: '내 주변' }));
  expect(screen.getByRole('switch', { name: '내 주변' })).toHaveAttribute('aria-checked', 'false');
  expect(screen.getByRole('combobox', { name: '메뉴 검색' })).toHaveValue('카페라떼');
});

it('shows named soy/oat evidence before an empty exact-serving comparison', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([{ brandSlug: 'starbucks', finishedAt: '2026-12-07T00:00:00Z', menuStatus: 'ok', milkStatus: 'partial', changedRows: 0, publishedMilk: 0, options: ['soy', 'oat'].map(type => ({ scope: 'product' as const, availability: 'named-product-statement', options: [type], menuName: '제주 말차 라떼', checkedAt: '2026-12-07', sourcePublishedAt: '2026-01-28', sourceUrl: 'https://www.shinsegaegroupnewsroom.com/starbucks-tea-trend/' })) }]);
  setup('/cafe?q=제주말차&verifiedAlternativeMilk=true');
  const named = await screen.findByRole('group', { name: /(?:starbucks|스타벅스) 음료/ });
  expect(within(named).getByText('제주 말차 라떼')).toBeVisible();
  expect(within(named).getByText('두유 · 오트')).not.toBeVisible();
  fireEvent.click(within(named).getByText(/^출처 ·/, { selector: 'summary' }));
  expect(within(named).getByText('두유 · 오트')).toBeVisible();
  expect(within(named).getAllByRole('link', { name: '공식 안내 ↗' })).toHaveLength(1);
  const counts = screen.getByText('온도·크기별 우유 변경 확인 레시피 0개 · 공식 메뉴 안내 1개');
  expect(counts.compareDocumentPosition(named) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(screen.queryByRole('heading', { name: '온도·크기별 비교 자료가 없습니다.' })).toBeNull();
});

it.each(['verifiedAlternativeMilk=true', 'milkOption=soy'])('keeps typed zero-result match tabs for %s alongside named official cards', async milkQuery => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([{ brandSlug: 'starbucks', finishedAt: '2026-12-07T00:00:00Z', menuStatus: 'ok', milkStatus: 'partial', changedRows: 0, publishedMilk: 0, options: [{ scope: 'product', availability: 'named-product-statement', options: ['soy'], menuName: '제주 말차 라떼', checkedAt: '2026-12-07', sourcePublishedAt: '2026-01-28', sourceUrl: 'https://example.com/named' }] }]);
  setup(`/cafe?q=녹차&${milkQuery}`);
  await screen.findByRole('group', { name: /(?:starbucks|스타벅스) 음료/ });
  expect(screen.getByRole('button', { name: '전체 · 비교 가능한 레시피 0개' })).toBeEnabled();
});
it.each(['exact', 'similar', 'related'])('keeps an empty active %s match clearable in a milk search', async match => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  setup(`/cafe?q=라떼&milkOption=soy&match=${match}`);
  const all = await screen.findByRole('button', { name: '전체 · 비교 가능한 레시피 0개' });
  expect(all).toBeEnabled();
  fireEvent.click(all);
  await waitFor(() => expect(all).toHaveAttribute('aria-pressed', 'true'));
});
it('names milk match counts as comparable recipes and keeps counts for switching an empty active match', async () => {
  const milkOptions = { status: 'verified' as const, options: ['soy'], sourceUrl: 'https://example.com/milk', checkedAt: '2026-12-07' };
  const rows = [recipe('exact', { milkOptions }), recipe('similar', { matchType: 'SIMILAR', milkOptions })];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: rows, totalElements: rows.length, page: 0, size: 200 });
  setup('/cafe?q=라떼&milkOption=soy&match=related');
  const tabs = screen.getByRole('group', { name: '검색 일치 범위' });
  expect(await within(tabs).findByRole('button', { name: '전체 · 비교 가능한 레시피 2개' })).toBeEnabled();
  const exact = within(tabs).getByRole('button', { name: '정확히 일치 · 비교 가능한 레시피 1개' });
  expect(within(tabs).getByRole('button', { name: '별칭·유사 메뉴 · 비교 가능한 레시피 1개' })).toBeEnabled();
  fireEvent.click(exact);
  await waitFor(() => expect(exact).toHaveAttribute('aria-pressed', 'true'));
  expect(await screen.findByRole('link', { name: /라떼 ICE/ })).toHaveAttribute('href', '/cafe/drinks/exact?basis=serving');
});
it('keeps the original match tab labels on an ordinary search and drops the tabs when nothing matched', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [recipe('exact', { matchType: 'EXACT' })], totalElements: 1, page: 0, size: 200 });
  setup('/cafe?q=라떼');
  const tabs = screen.getByRole('group', { name: '검색 일치 범위' });
  expect(await within(tabs).findByRole('button', { name: '전체 1' })).toHaveAttribute('aria-pressed', 'true');
});
it('shows no match tabs, sort or condition reset on a name search with no results', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  setup('/cafe?q=흑임자빙수');
  expect(await screen.findByRole('heading', { name: '‘흑임자빙수’ 검색 결과가 없습니다.' })).toBeVisible();
  expect(screen.queryByRole('group', { name: '검색 일치 범위' })).toBeNull();
  expect(screen.queryByRole('button', { name: /^정렬:/ })).toBeNull();
  expect(screen.queryByRole('button', { name: '상세 조건 초기화' })).toBeNull();
  expect(screen.getByText('검색어 수정')).toBeVisible();
});
it('keeps the condition wording and the reset button when a condition narrowed the search to nothing', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  setup('/cafe?q=라떼&maxSugar=0');
  expect(await screen.findByRole('heading', { name: '조건에 맞는 음료가 없습니다.' })).toBeVisible();
  expect(screen.getByRole('button', { name: '상세 조건 초기화' })).toBeVisible();
});


it.each(['verifiedAlternativeMilk=true', 'milkOption=soy'])('hides recipe match tabs for broad milk-only %s while retaining grouped milk navigation', async milkQuery => {
  const milkOptions = { status: 'verified' as const, options: ['soy'], sourceUrl: 'https://example.com/milk', checkedAt: '2026-12-07' };
  const row = recipe('soy', { milkOptions });
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [row], totalElements: 1, page: 0, size: 200 });
  setup(`/cafe?${milkQuery}`);
  await screen.findByRole('link', { name: /라떼 ICE/ });
  await waitFor(() => expect(screen.queryByRole('group', { name: '검색 일치 범위' })).toBeNull());
  expect(screen.getByRole('link', { name: '기본 대체유 음료' })).toBeVisible();
  expect(screen.getByRole('link', { name: '우유 변경 음료' })).toBeVisible();
});

it.each(['q=라떼', 'drinkName=라떼', 'match=exact'])('retains usable match tabs for a milk search with %s', async search => {
  const milkOptions = { status: 'verified' as const, options: ['soy'], sourceUrl: 'https://example.com/milk', checkedAt: '2026-12-07' };
  const row = recipe('soy', { milkOptions });
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [row], totalElements: 1, page: 0, size: 200 });
  setup(`/cafe?milkOption=soy&${search}`);
  expect(await screen.findByRole('button', { name: '전체 · 비교 가능한 레시피 1개' })).toBeEnabled();
  fireEvent.click(screen.getByRole('button', { name: '별칭·유사 메뉴 · 비교 가능한 레시피 0개' }));
  await waitFor(() => expect(screen.getByRole('button', { name: '별칭·유사 메뉴 · 비교 가능한 레시피 0개' })).toHaveAttribute('aria-pressed', 'true'));
});


it('keeps zero-result match tabs for a selected canonical drink name', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  setup('/cafe?milkOption=soy&drinkName=라떼');
  expect(await screen.findByRole('button', { name: '전체 · 비교 가능한 레시피 0개' })).toBeEnabled();
});

it.each([['당류 낮은 음료', 'sugar'], ['카페인 낮은 음료', 'caffeine'], ['칼로리 낮은 음료', 'kcal']])('loads %s in ascending order without an upper limit', async (label, metric) => {
  setup('/cafe');
  fireEvent.click(screen.getByRole('button', { name: label }));
  await screen.findByRole('table');
  expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ maxSugar: undefined, maxCaffeine: undefined, maxKcal: undefined }));
  expect(screen.getByRole('button', { name: /정렬:/ })).toHaveTextContent(({ sugar: '당류', caffeine: '카페인', kcal: '칼로리' } as Record<string, string>)[metric] + ' 낮은 순');
});
it('keeps the explicit sugar cap distinct from ascending shortcut and distance-only nearby discovery', async () => {
  setup('/cafe');
  fireEvent.click(screen.getByRole('button', { name: '당류 10g 이하' }));
  await screen.findByRole('table');
  expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ maxSugar: 10, sort: undefined }));
});
it('does not fetch the full catalogue for a distance-only nearby map', () => {
  setup('/cafe?view=nearby&priorities=distance%3Aasc');
  expect(api.fetchCafeDrinks).not.toHaveBeenCalled();
});
it('keeps a chosen HOT/ICE recipe through unit, sorting and compatible filtering changes', async () => {
  setup('/cafe?q=라떼');
  let selector = await screen.findByRole('combobox', { name: 'A브랜드 라떼 레시피 선택' });
  const options = within(selector).getAllByRole('option');
  const hotOption = options.find(option => option.textContent?.includes('HOT'))!;
  fireEvent.change(selector, { target: { value: hotOption.getAttribute('value') } });
  expect(document.querySelector('#drink-hot')).toBeInTheDocument();
  const iceOption = options.find(option => option.textContent?.includes('ICE'))!;
  fireEvent.change(selector, { target: { value: iceOption.getAttribute('value') } });
  fireEvent.change(screen.getByRole('combobox', { name: '영양정보 기준' }), { target: { value: '100ml' } });
  await waitFor(() => expect(document.querySelector('#drink-ice')).toHaveAttribute('href', '/cafe/drinks/ice?basis=100ml'));
  expect(screen.getAllByText('산출 불가').length).toBeGreaterThan(0);
  fireEvent.click(screen.getByRole('button', { name: /정렬:/ }));
  fireEvent.click(screen.getByRole('radio', { name: '당류 낮은 순' }));
  selector = await screen.findByRole('combobox', { name: 'A브랜드 라떼 레시피 선택' });
  expect(selector).toHaveValue(iceOption.getAttribute('value'));
  fireEvent.change(screen.getByRole('combobox', { name: '영양정보 기준' }), { target: { value: 'serving' } });
  await waitFor(() => expect(document.querySelector('#drink-ice')).toHaveAttribute('href', '/cafe/drinks/ice?basis=serving'));
  fireEvent.change(screen.getByRole('combobox', { name: '온도' }), { target: { value: 'ICE' } });
  await waitFor(() => expect(document.querySelector('#drink-ice')).toHaveAttribute('href', '/cafe/drinks/ice?basis=serving'));
  expect(screen.getByRole('combobox', { name: 'A브랜드 라떼 레시피 선택' })).toHaveValue(iceOption.getAttribute('value'));
  fireEvent.click(screen.getByRole('button', { name: /정렬:/ }));
  fireEvent.keyDown(screen.getByRole('dialog'), { key: 'Escape' });
  expect(screen.getByRole('button', { name: /정렬:/ })).toHaveFocus();
});
it('supports active autocomplete options, Escape and keyboard brand selection', async () => {
  setup('/cafe');
  const input = screen.getByRole('combobox', { name: '메뉴 검색' });
  fireEvent.focus(input); fireEvent.change(input, { target: { value: 'A브랜드' } });
  const option = await screen.findByRole('option', { name: 'A브랜드 · 브랜드' });
  fireEvent.keyDown(input, { key: 'ArrowDown' });
  expect(input).toHaveAttribute('aria-activedescendant', option.id);
  expect(option).toHaveAttribute('aria-selected', 'true');
  fireEvent.keyDown(input, { key: 'Escape' });
  expect(screen.queryByRole('listbox')).toBeNull();
  fireEvent.focus(input); fireEvent.keyDown(input, { key: 'ArrowDown' }); fireEvent.keyDown(input, { key: 'Enter' });
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ brand: ['a'], q: undefined })));
});
it('hides drink matching tabs for a brand query and recovers an old exact-match URL', async () => {
  setup('/cafe?q=A브랜드&match=exact');
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ match: 'all' })));
  await waitFor(() => expect(screen.queryByRole('group', { name: '검색 일치 범위' })).toBeNull());
  expect(screen.getAllByRole('table').length).toBeGreaterThan(0);
});

it('reuses the complete catalogue when a second home nutrition shortcut chooses a different local sort', async () => {
  setup('/cafe');
  fireEvent.click(screen.getByRole('button', { name: '당류 낮은 음료' }));
  await screen.findByRole('table');
  expect(api.fetchCafeDrinks).toHaveBeenCalledTimes(1);
  fireEvent.click(screen.getByRole('button', { name: '검색 홈으로' }));
  fireEvent.click(screen.getByRole('button', { name: '칼로리 낮은 음료' }));
  await screen.findByRole('table');
  expect(screen.getByRole('button', { name: '정렬: 칼로리 낮은 순' })).toBeInTheDocument();
  expect(api.fetchCafeDrinks).toHaveBeenCalledTimes(1);
});

it('keeps keyboard sort focus inside the control through asynchronous result reload', async () => {
  setup('/cafe?q=라떼');
  await screen.findAllByRole('table');
  const trigger = screen.getByRole('button', { name: /정렬:/ });
  trigger.focus(); fireEvent.click(trigger);
  fireEvent.keyDown(screen.getByRole('radio', { name: '검색 관련도 순' }), { key: 'ArrowDown' });
  await waitFor(() => expect(screen.getByRole('radio', { name: '당류 낮은 순' })).toHaveFocus());
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ sort: 'sugar' })));
  expect(screen.getByRole('dialog', { name: '정렬 옵션' })).toBeInTheDocument();
  fireEvent.keyDown(screen.getByRole('dialog'), { key: 'Escape' });
  expect(screen.getByRole('button', { name: '정렬: 당류 낮은 순' })).toHaveFocus();
});
it('draws the first cards of a long brand row and the rest as the row is scrolled, and a short row at once', async () => {
  const menus = (slug: string, name: string, length: number) => Array.from({ length }, (_, index) => recipe(`${slug}${index}`, { brandSlug: slug, brandName: name, menuName: `라떼 ${index + 1}` }));
  const long = menus('a', 'A브랜드', 14), short = menus('b', 'B브랜드', 6);
  const group = (drinks: CafeDrink[]) => ({ brandSlug: drinks[0].brandSlug, brandName: drinks[0].brandName, menus: drinks.map(drink => ({ brandSlug: drink.brandSlug, brandName: drink.brandName, representative: drink, variants: [drink] })) });
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [...long, ...short], totalElements: 20, page: 0, size: 200, brandGroups: [group(long), group(short)] });
  setup('/cafe?q=라떼');
  const rail = await screen.findByRole('group', { name: 'A브랜드 음료' });
  expect(within(rail).getAllByRole('table')).toHaveLength(4);
  expect(screen.getByText('음료 14개')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'A브랜드 다음 음료' })).toBeEnabled();
  expect(within(screen.getByRole('group', { name: 'B브랜드 음료' })).getAllByRole('table')).toHaveLength(6);
  Object.defineProperties(rail, { clientWidth: { value: 300, configurable: true }, scrollWidth: { value: 1200, configurable: true }, scrollLeft: { value: 700, writable: true, configurable: true } });
  fireEvent.scroll(rail);
  await waitFor(() => expect(within(rail).getAllByRole('table')).toHaveLength(8));
});
it('keeps one card for a menu whose name carries its size and temperature, and a separate card for its decaf', async () => {
  const variants = [['(L) ICED 초콜릿', 'ICE', 'L'], ['(EX) ICED 초콜릿', 'ICE', 'EX'], ['(L) HOT 초콜릿', 'HOT', 'L'], ['(EX) HOT 초콜릿', 'HOT', 'EX']].map(([menuName, temperature, sizeLabel], index) => recipe(`choco${index}`, { menuName, drinkName: '초콜릿', temperature, sizeLabel, sugarG: 35 + index }));
  const decaf = recipe('decaf', { menuName: '(L) ICED 초콜릿', drinkName: '초콜릿', sizeLabel: 'L', caffeineStatus: 'DECAF', sugarG: 50 });
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [...variants, decaf], totalElements: 5, page: 0, size: 200, brandGroups: [{ brandSlug: 'a', brandName: 'A브랜드', menus: [{ brandSlug: 'a', brandName: 'A브랜드', representative: variants[0], variants: [...variants, decaf] }] }] });
  setup('/cafe?q=초콜릿');
  const rail = await screen.findByRole('group', { name: 'A브랜드 음료' });
  expect(within(rail).getAllByRole('table')).toHaveLength(2);
  expect(screen.getByText('음료 2개')).toBeInTheDocument();
  const choice = within(rail).getByRole('combobox', { name: 'A브랜드 초콜릿 레시피 선택' }) as HTMLSelectElement;
  expect(choice.options).toHaveLength(4);
  const other = [...choice.options].find(option => option.value !== choice.value)!.value;
  choice.focus();
  fireEvent.change(choice, { target: { value: other } });
  await waitFor(() => expect(within(rail).getAllByRole('table')[0].querySelector('a.cafe-compact-name')?.getAttribute('href')).toMatch(/^\/cafe\/drinks\/choco[1-3]\?basis=serving$/));
  // 선택지를 바꿔도 같은 선택 상자에 초점이 남는다.
  expect(within(rail).getByRole('combobox', { name: 'A브랜드 초콜릿 레시피 선택' })).toHaveFocus();
});
it('lists a brand with one card per drink, keeps its sizes as options on that card and pages by drink', async () => {
  const large = recipe('large', { menuName: '연유라떼 (라지/점보)', drinkName: '연유라떼', sizeLabel: '라지', sugarG: 40 });
  const jumbo = recipe('jumbo', { menuName: '연유라떼 (라지/점보)', drinkName: '연유라떼', sizeLabel: '점보', sugarG: 73 });
  const decaf = recipe('decaf', { menuName: '디카페인 연유라떼 (라지/점보)', drinkName: '연유라떼', sizeLabel: '라지', caffeineStatus: 'DECAF', sugarG: 41 });
  const tea = recipe('tea', { menuName: '얼그레이', drinkName: '얼그레이', sugarG: 0 });
  const all = [large, jumbo, decaf, tea];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: all, totalElements: 4, page: 0, size: 200, brandGroups: [{ brandSlug: 'a', brandName: 'A브랜드', menus: [{ brandSlug: 'a', brandName: 'A브랜드', representative: large, variants: all }] }] });
  setup('/cafe?brand=a&sort=sugar&size=2');
  const table = await screen.findByRole('table');
  // 당류 낮은 순: 얼그레이, 연유라떼(라지 40 · 점보 73), 디카페인 연유라떼. 점보는 자기 자리에 따로 나오지 않는다.
  expect(Array.from(table.querySelectorAll('a.cafe-compact-name')).map(link => link.getAttribute('href'))).toEqual(['/cafe/drinks/tea?basis=serving', '/cafe/drinks/large?basis=serving']);
  expect(within(table).getAllByLabelText(/^표시 순서 /).map(rank => rank.textContent)).toEqual(['1', '2']);
  expect(screen.getByText('음료 3개')).toBeInTheDocument();
  expect(screen.getByText('현재 조건의 레시피 4개')).toBeInTheDocument();
  const choice = within(table).getByRole('combobox', { name: 'A브랜드 연유라떼 (라지/점보) 레시피 선택' }) as HTMLSelectElement;
  expect([...choice.options].map(option => option.textContent)).toEqual(['ICE · 라지 · 용량 미표시', 'ICE · 점보 · 용량 미표시']);
  const pagination = screen.getByRole('navigation', { name: '빠른 비교 페이지' });
  expect(within(pagination).getByText('1 / 2')).toBeInTheDocument();
  choice.focus();
  fireEvent.change(choice, { target: { value: choice.options[1].value } });
  await waitFor(() => expect(table.querySelectorAll('a.cafe-compact-name')[1]).toHaveAttribute('href', '/cafe/drinks/jumbo?basis=serving'));
  expect(within(table).getByRole('combobox', { name: 'A브랜드 연유라떼 (라지/점보) 레시피 선택' })).toHaveFocus();
  fireEvent.click(within(pagination).getByRole('button', { name: '다음' }));
  await waitFor(() => expect(screen.getByRole('table').querySelector('a.cafe-compact-name')).toHaveAttribute('href', '/cafe/drinks/decaf?basis=serving'));
  expect(within(screen.getByRole('table')).getByLabelText('표시 순서 3')).toBeInTheDocument();
});
