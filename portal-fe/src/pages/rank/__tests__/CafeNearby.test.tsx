import { useState } from "react";
import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import CafeNearby from "../CafeNearby";
import CafeMilkFilter from "../CafeMilkFilter";
import pageCss from "../CafePage.css?raw";
import nearbyCss from "../CafeNearby.css?raw";
import * as api from "../../../api/rankingApi";
import * as places from "../cafeLocalities";
import type {
  CafeNearbyResult,
  CafeNearbyBranch,
} from "../../../api/rankingApi";
vi.mock("../CafeNearbyMap", () => ({
  default: ({
    stores,
    onSelect,
  }: {
    stores: CafeNearbyBranch[];
    onSelect?: (store: CafeNearbyBranch) => void;
  }) => (
    <div aria-label="매장 위치 지도">
      {stores.map((store) => (
        <button key={store.storeKey} onClick={() => onSelect?.(store)}>
          {store.displayName} 핀
        </button>
      ))}
    </div>
  ),
}));
vi.mock("../cafeLocalities", () => ({ searchCafeLocalities: vi.fn() }));
vi.mock("../../../api/rankingApi", () => ({
  fetchCafeDrinkNames: vi.fn(),
  fetchCafeBrands: vi.fn(),
  fetchCafeCollection: vi.fn(),
  searchCafeNearby: vi.fn(),
}));
const gps = vi.fn();
const empty: CafeNearbyResult = {
  basis: "serving",
  sort: "distance",
  radiusKm: 0.5,
  locationKind: "MANUAL",
  areaLabel: null,
  coverage: { status: "SUPPORTED", reason: "", brands: [] },
  storeSource: "상가정보",
  storeSourceAsOf: null,
  storeFetchedAt: "2026-12-01",
  projectionAsOf: "2026-12-01",
  mappingRuleVersion: "v1",
  totalStores: 0,
  matchedBrands: 0,
  page: 0,
  size: 20,
  hasNext: false,
  items: [],
};
const hangdong = {
  code: "1153080000",
  province: "서울특별시",
  district: "구로구",
  name: "항동",
  latitude: 37.47912423084833,
  longitude: 126.82241115261101,
  level: "neighborhood" as const,
};
function setup(props: Partial<Parameters<typeof CafeNearby>[0]> = {}) {
  return render(
    <MemoryRouter>
      <QueryClientProvider
        client={
          new QueryClient({ defaultOptions: { queries: { retry: false } } })
        }
      >
        <CafeNearby
          filters={{}}
          quickRanking="distance"
          embedded
          close={vi.fn()}
          {...props}
        />
      </QueryClientProvider>
    </MemoryRouter>,
  );
}
beforeEach(() => {
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([]);
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([]);
  window.dispatchEvent(new Event("pagehide"));
  gps.mockReset();
  Object.defineProperty(navigator, "geolocation", {
    configurable: true,
    value: { getCurrentPosition: gps },
  });
  vi.mocked(api.searchCafeNearby).mockResolvedValue(empty);
  vi.mocked(api.fetchCafeDrinkNames).mockResolvedValue([
    { drinkName: "연유라떼", brandCount: 3, rowCount: 4 },
  ]);
  vi.mocked(places.searchCafeLocalities).mockResolvedValue([hangdong]);
});
afterEach(() => {
  vi.clearAllMocks();
  vi.restoreAllMocks();
});
async function selectPlace() {
  const dialog = screen.getByRole("dialog", { name: "검색 위치 선택" });
  fireEvent.change(
    within(dialog).getByRole("searchbox", { name: "지역 검색" }),
    { target: { value: "항동" } },
  );
  fireEvent.click(
    await within(dialog).findByRole("button", {
      name: /항동 서울특별시 구로구/,
    }),
  );
}
describe("location sheet and private lifecycle", () => {
  it("offers searchable localities without cascade forms or automatic GPS", () => {
    setup();
    expect(
      screen.getByRole("dialog", { name: "검색 위치 선택" }),
    ).toBeInTheDocument();
    expect(gps).not.toHaveBeenCalled();
    expect(screen.queryByRole("combobox")).not.toBeInTheDocument();
  });
  it("selects 항동 once and browses real stores using its actual point in the POST body", async () => {
    setup();
    await selectPlace();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "구로구 항동" }),
    ).toBeInTheDocument();
    await waitFor(() =>
      expect(api.searchCafeNearby).toHaveBeenCalledWith(
        expect.objectContaining({
          location: {
            kind: "MANUAL",
            lat: hangdong.latitude,
            lng: hangdong.longitude,
          },
          browseStores: true,
          radiusKm: 0.5,
        }),
        expect.any(AbortSignal),
      ),
    );
  });
  it("retains only public manually chosen location across same-tab screen changes", async () => {
    const view = setup();
    await selectPlace();
    view.unmount();
    setup();
    expect(
      screen.getByRole("button", { name: "구로구 항동" }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });
  it("invalidates GPS when a sheet is dismissed before its callback", async () => {
    setup();
    fireEvent.click(screen.getByRole("button", { name: "현재 위치 사용" }));
    expect(gps).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole("button", { name: "닫기" }));
    await act(async () =>
      gps.mock.calls[0][0]({
        coords: {
          latitude: 37.51234567,
          longitude: 127.01234567,
          accuracy: 10,
        },
      }),
    );
    expect(api.searchCafeNearby).not.toHaveBeenCalled();
    expect(
      screen.getByRole("button", { name: "위치 선택" }),
    ).toBeInTheDocument();
  });
  it("aborts on exit and never retains actual GPS across views or in storage", async () => {
    const writes = vi.spyOn(Storage.prototype, "setItem");
    const view = setup();
    fireEvent.click(screen.getByRole("button", { name: "현재 위치 사용" }));
    await act(async () =>
      gps.mock.calls[0][0]({
        coords: {
          latitude: 37.51234567,
          longitude: 127.01234567,
          accuracy: 10,
        },
      }),
    );
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalled());
    const [, signal] = vi.mocked(api.searchCafeNearby).mock.calls[0];
    expect(writes).not.toHaveBeenCalled();
    view.unmount();
    expect(signal.aborted).toBe(true);
    setup();
    expect(
      screen.getByRole("dialog", { name: "검색 위치 선택" }),
    ).toBeInTheDocument();
  });
  it("recovers from denied GPS through locality search", async () => {
    setup();
    fireEvent.click(screen.getByRole("button", { name: "현재 위치 사용" }));
    await act(async () => gps.mock.calls[0][1]({ code: 1 }));
    expect(screen.getByText(/위치 권한이 거부되었습니다/)).toBeInTheDocument();
    await selectPlace();
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalled());
  });
  it("switches map/list without resetting location", async () => {
    setup();
    await selectPlace();
    fireEvent.click(screen.getByRole("button", { name: "목록" }));
    expect(screen.getByLabelText("매장 위치 지도")).not.toBeVisible();
    expect(screen.getByRole("button", { name: "목록" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    fireEvent.click(screen.getByRole("button", { name: "지도" }));
    expect(screen.getByLabelText("매장 위치 지도")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "구로구 항동" }),
    ).toBeInTheDocument();
  });
  it("asks for a drink before nutrient sorting store browse", async () => {
    setup();
    await selectPlace();
    fireEvent.click(screen.getByRole("button", { name: "당류 낮은 순" }));
    expect(
      screen.getByRole("dialog", { name: "비교할 음료 선택" }),
    ).toBeInTheDocument();
    fireEvent.click(await screen.findByRole("button", { name: "연유라떼" }));
    await waitFor(() =>
      expect(api.searchCafeNearby).toHaveBeenLastCalledWith(
        expect.objectContaining({ browseStores: false, drinkName: "연유라떼" }),
        expect.any(AbortSignal),
      ),
    );
  });
  it("keeps radius manual in POST only", async () => {
    const writes = vi.spyOn(Storage.prototype, "setItem");
    setup();
    fireEvent.click(screen.getByRole("button", { name: "3km" }));
    await selectPlace();
    await waitFor(() =>
      expect(api.searchCafeNearby).toHaveBeenCalledWith(
        expect.objectContaining({ radiusKm: 3 }),
        expect.any(AbortSignal),
      ),
    );
    expect(window.location.href).not.toContain(String(hangdong.latitude));
    expect(writes).not.toHaveBeenCalled();
  });
  it("reveals a late map pin, requests its brand page, and keeps the selected branch expanded", async () => {
    const branches = Array.from({ length: 25 }, (_, index) => ({
      storeKey: `s${index}`,
      brandSlug: `b${index}`,
      brandName: `브랜드${index}`,
      displayName: `지점${index}`,
      address: "서울 구로구",
      latitude: 37.48 + index / 10000,
      longitude: 126.82,
      distanceM: index + 10,
    }));
    vi.mocked(api.searchCafeNearby).mockImplementation(async (body) => {
      const page = (body as { page: number }).page;
      return {
        ...empty,
        totalStores: 25,
        matchedBrands: 25,
        mapStores: branches,
        brandGroups: branches
          .slice(page * 20, (page + 1) * 20)
          .map((branch) => ({
            brandSlug: branch.brandSlug,
            brandName: branch.brandName,
            selectedDrink: null,
            variants: [],
            branches: [branch],
          })),
      };
    });
    setup();
    await selectPlace();
    fireEvent.click(await screen.findByRole("button", { name: "지점24 핀" }));
    await waitFor(() =>
      expect(api.searchCafeNearby).toHaveBeenLastCalledWith(
        expect.objectContaining({ page: 1 }),
        expect.any(AbortSignal),
      ),
    );
    const list = screen.getByRole("list", { name: "주변 매장 목록" });
    expect(
      await within(list).findByRole("button", { name: /지점24/ }),
    ).toHaveAttribute("aria-pressed", "true");
    expect(
      within(list).getByRole("link", { name: "매장 정보 · 길찾기 ↗" }),
    ).toHaveAttribute(
      "href",
      "https://map.naver.com/p/search/" + encodeURIComponent("지점24"),
    );
  });
  it("restores trigger focus when Escape dismisses the chooser", () => {
    setup({ autoLocate: false });
    const pill = screen.getByRole("button", { name: "위치 선택" });
    pill.focus();
    fireEvent.click(pill);
    fireEvent.keyDown(screen.getByRole("dialog"), { key: "Escape" });
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(pill).toHaveFocus();
  });
});

describe("retained nearby response and source contracts", () => {
  it("aborts a superseded search and ignores its late response after a locality changes", async () => {
    let resolve!: (value: CafeNearbyResult) => void;
    vi.mocked(api.searchCafeNearby).mockImplementationOnce(
      () =>
        new Promise((done) => {
          resolve = done;
        }),
    );
    setup();
    await selectPlace();
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalled());
    const signal = vi.mocked(api.searchCafeNearby).mock.calls[0][1];
    fireEvent.click(screen.getByRole("button", { name: "구로구 항동" }));
    fireEvent.change(screen.getByRole("searchbox", { name: "지역 검색" }), {
      target: { value: "항동" },
    });
    fireEvent.click(
      await screen.findByRole("button", { name: /항동 서울특별시 구로구/ }),
    );
    expect(signal.aborted).toBe(true);
    await act(async () =>
      resolve({ ...empty, matchedBrands: 999, totalStores: 999 }),
    );
    await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalledTimes(2));
    expect(screen.queryByText(/999/)).not.toBeInTheDocument();
  });
  it("distinguishes missing nutrition from a physically empty radius", async () => {
    vi.mocked(api.searchCafeNearby).mockResolvedValue({
      ...empty,
      nearbyStoresWithoutNutrition: 3,
    });
    setup({ filters: { q: "라떼" } });
    await selectPlace();
    expect(
      await screen.findByText(/매장은 있으나 비교할 영양 자료가 없습니다/),
    ).toBeInTheDocument();
    expect(
      screen.queryByText("조건에 맞는 주변 매장이 없습니다."),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "매장 출처: 상가정보 ↗" }),
    ).toHaveAttribute(
      "href",
      "https://www.data.go.kr/data/15012005/openapi.do",
    );
  });
  it("publishes public branch directions without any user origin", async () => {
    const branch = {
      storeKey: "s",
      brandSlug: "a",
      brandName: "브랜드",
      displayName: "공개지점",
      address: "서울",
      latitude: 37.5,
      longitude: 127,
      distanceM: 100,
    };
    vi.mocked(api.searchCafeNearby).mockResolvedValue({
      ...empty,
      totalStores: 1,
      mapStores: [branch],
    });
    setup();
    await selectPlace();
    fireEvent.click(
      await within(
        screen.getByRole("list", { name: "주변 매장 목록" }),
      ).findByRole("button", { name: /공개지점/ }),
    );
    const target = new URL(
      screen.getByRole("link", { name: "길찾기 ↗" }).getAttribute("href")!,
    );
    expect(target.searchParams.get("destination")).toBe("37.5,127");
    expect(target.searchParams.has("origin")).toBe(false);
  });
  it("retains exact-size, calorie and recipe scope filters only in the request body", async () => {
    setup({
      filters: {
        q: "라떼",
        maxKcal: 200,
        sizeLabel: "Tall",
        match: "similar",
        includeRelated: true,
        basis: "100ml",
      },
      initialSelection: { a: "specific-recipe" },
    });
    await selectPlace();
    await waitFor(() =>
      expect(api.searchCafeNearby).toHaveBeenCalledWith(
        expect.objectContaining({
          q: "라떼",
          maxKcal: 200,
          sizeLabel: "Tall",
          match: "similar",
          includeRelated: true,
          basis: "100ml",
          selectedDrinkKeys: ["specific-recipe"],
        }),
        expect.any(AbortSignal),
      ),
    );
  });
});

it('deduplicates all eligible nearby recipes for extrema and explicitly labels radius scope', async () => {
  const recipe = (drinkKey: string, temperature: string, sugarG: number) => ({ drinkKey, temperature, sugarG, caffeineMg: null, kcal: null, caffeineStatus: 'UNDISCLOSED', brandSlug: 'a', brandName: 'A', menuName: '라떼' } as import('../../../api/rankingApi').CafeDrink);
  const ice = recipe('ice', 'ICE', 10), hot = recipe('hot', 'HOT', 0);
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, comparisonScope: 'ALL_ELIGIBLE_NEARBY_RECIPES', comparisonDrinks: [ice], comparisonMetrics: [ice, hot, hot] });
  setup({ filters: { q: '라떼', verifiedAlternativeMilk: true, milkOption: 'oat' } });
  await selectPlace();
  await waitFor(() => expect(api.searchCafeNearby).toHaveBeenCalledWith(expect.objectContaining({ verifiedAlternativeMilk: true, milkOption: 'oat' }), expect.any(AbortSignal)));
  fireEvent.click(screen.getByText('라떼 · 영양 비교와 조건'));
  expect(await screen.findByText('현재 조건의 메뉴 2개')).toBeInTheDocument();
  expect(screen.getByText(/반경 500m 내 조건 일치 매장 브랜드의 전체 레시피/)).toBeInTheDocument();
  expect(screen.getByText(/ICE 1개 · HOT 1개/)).toBeInTheDocument();
});


it('says drinks are not ready only for a brand without published drinks', async () => {
  const store = (brandSlug: string, brandName: string): CafeNearbyBranch => ({ storeKey: brandSlug, brandSlug, brandName, displayName: `${brandName} 항동점`, address: '서울', latitude: 37.48, longitude: 126.82, distanceM: 10 });
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([{ brandSlug: 'mega', brandName: '메가MGC커피', count: 1, sourceUrls: [], checkedAt: '2026-12-07' }]);
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, totalStores: 2, mapStores: [store('mega', '메가MGC커피'), store('banapresso', '바나프레소')] });
  setup(); await selectPlace();
  const list = within(await screen.findByRole('list', { name: '주변 매장 목록' }));
  expect(await list.findByText('음료 영양정보 준비 중')).toBeInTheDocument();
  expect(list.getByRole('link', { name: '메가MGC커피 음료 보기' })).toBeInTheDocument();
  expect(list.queryByRole('link', { name: '바나프레소 음료 보기' })).not.toBeInTheDocument();
});

it('moves card selection to the retained map and pin selection back to the matching card', async () => {
  const branches = Array.from({ length: 8 }, (_, index) => ({ storeKey: `branch-${index}`, brandSlug: 'a', brandName: 'A', displayName: `매장${index + 1}`, address: '서울', latitude: 37.48, longitude: 126.82, distanceM: index + 10 }));
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, totalStores: 8, mapStores: branches });
  const scroll = vi.fn();
  const original = HTMLElement.prototype.scrollIntoView;
  HTMLElement.prototype.scrollIntoView = scroll;
  try {
    setup(); await selectPlace();
    const map = screen.getByLabelText('매장 위치 지도');
    fireEvent.click(screen.getByRole('button', { name: '목록' }));
    expect(map).not.toBeVisible();
    fireEvent.click(await screen.findByRole('button', { name: /매장 더 보기/ }));
    const card = within(screen.getByRole('list', { name: '주변 매장 목록' })).getByRole('button', { name: /매장7/ });
    fireEvent.click(card);
    await waitFor(() => expect(map.parentElement).toHaveFocus());
    expect(map).toBeVisible();
    expect(screen.getByLabelText('매장 위치 지도')).toBe(map);
    expect(scroll.mock.contexts.at(-1)).toBe(map.parentElement);
    fireEvent.click(screen.getByRole('button', { name: '매장7 핀' }));
    await waitFor(() => expect(card).toHaveFocus());
    expect(scroll.mock.contexts.at(-1)).toBe(card);
  } finally { HTMLElement.prototype.scrollIntoView = original; }
});

it('keeps one nearby card per drink with its sizes as options, and counts pages by drink', async () => {
  const recipe = (drinkKey: string, patch: Partial<import('../../../api/rankingApi').CafeDrink> = {}) => ({ drinkKey, brandSlug: 'a', brandName: 'A', menuName: '연유라떼 (라지/점보)', drinkName: '연유라떼', sugarG: 40, caffeineMg: 20, kcal: 100, caffeineStatus: 'DISCLOSED', temperature: 'ICE', sizeLabel: '라지', volumeMl: 600, cupVolumeMl: 600, volumeSource: 'ROW', checkedAt: '2026-12-06', ...patch } as import('../../../api/rankingApi').CafeDrink);
  const large = recipe('large'), jumbo = recipe('jumbo', { sizeLabel: '점보', volumeMl: 960, cupVolumeMl: 960, sugarG: 73 }), decaf = recipe('decaf', { menuName: '디카페인 연유라떼 (라지/점보)', caffeineStatus: 'DECAF', sugarG: 41 });
  const rows = [large, decaf, jumbo];
  const branch: CafeNearbyBranch = { storeKey: 'branch', brandSlug: 'a', brandName: 'A', displayName: 'A 항동점', address: '항동', latitude: 37.48, longitude: 126.82, distanceM: 50 };
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, totalStores: 1, mapStores: [branch], comparisonMetrics: rows, comparisonDrinks: [large], comparisonScope: 'ALL_ELIGIBLE_NEARBY_RECIPES', brandGroups: [{ brandSlug: 'a', brandName: 'A', branches: [branch], selectedDrink: large, variants: [large] }] });
  setup({ filters: { q: '연유라떼', size: 1 }, catalogueRows: rows, quickRanking: 'sugar' });
  await selectPlace();
  const region = await screen.findByRole('region', { name: '주변 음료 비교' });
  const table = within(region).getByRole('table');
  // 라지와 점보는 한 카드의 선택지이고, 디카페인은 다음 쪽의 다른 카드다.
  expect(Array.from(table.querySelectorAll('a.cafe-compact-name')).map(link => link.getAttribute('href'))).toEqual(['/cafe/drinks/large?basis=serving']);
  const choice = within(table).getByRole('combobox', { name: 'A 연유라떼 (라지/점보) 레시피 선택' }) as HTMLSelectElement;
  expect([...choice.options].map(option => option.textContent)).toEqual(['ICE · 라지 · 600ml', 'ICE · 점보 · 960ml']);
  expect(within(region).getByText('현재 조건의 레시피 3개')).toBeInTheDocument();
  const pagination = within(region).getByRole('navigation', { name: '주변 음료 페이지' });
  expect(within(pagination).getByText('1 / 2')).toBeInTheDocument();
  fireEvent.change(choice, { target: { value: choice.options[1].value } });
  await waitFor(() => expect(table.querySelector('a.cafe-compact-name')).toHaveAttribute('href', '/cafe/drinks/jumbo?basis=serving'));
  expect(within(table).getByLabelText('표시 순서 1')).toBeInTheDocument();
  fireEvent.click(within(pagination).getByRole('button', { name: '다음' }));
  expect(within(region).getByRole('table').querySelector('a.cafe-compact-name')).toHaveAttribute('href', '/cafe/drinks/decaf?basis=serving');
  expect(within(region).getByLabelText('표시 순서 2')).toBeInTheDocument();
  expect(within(region).queryByRole('combobox')).toBeNull();
  expect(within(pagination).getByRole('button', { name: '다음' })).toBeDisabled();
});

it.each([390, 1440])('shows the map before shared recipe cards with full-scope minima, distinct pagination and visible nearest-map actions at width %i', async width => {
  vi.stubGlobal('innerWidth', width);
  const style = document.createElement('style'); style.textContent = pageCss + nearbyCss; document.head.append(style);
  const recipe = (drinkKey: string, sugarG: number) => ({ drinkKey, brandSlug: 'a', brandName: 'A', menuName: drinkKey, sugarG, caffeineMg: 20, kcal: 100, caffeineStatus: 'DISCLOSED', temperature: 'ICE', sizeLabel: 'R', volumeMl: 300, cupVolumeMl: 300, volumeSource: 'ROW', checkedAt: '2026-12-06', milkOptions: { status: 'verified', options: ['oat'], sourceUrl: 'https://example.com/menu', checkedAt: '2026-12-06' } } as import('../../../api/rankingApi').CafeDrink);
  const recipes = [recipe('first', 10), recipe('second', 5), recipe('minimum', 0)];
  const branch: CafeNearbyBranch = { storeKey: 'branch', brandSlug: 'a', brandName: 'A', displayName: 'A 항동점', address: '항동', latitude: 37.48, longitude: 126.82, distanceM: 50 };
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, totalStores: 1, mapStores: [branch], comparisonMetrics: recipes, comparisonDrinks: recipes.slice(0, 1), comparisonScope: 'ALL_ELIGIBLE_NEARBY_RECIPES', brandGroups: [{ brandSlug: 'a', brandName: 'A', branches: [branch], selectedDrink: recipes[0], variants: recipes.slice(0, 1) }] });
  const scroll = vi.fn(); const original = HTMLElement.prototype.scrollIntoView; HTMLElement.prototype.scrollIntoView = scroll;
  try {
    const { container } = setup({ filters: { q: '라떼', size: 2 }, catalogueRows: recipes, quickRanking: 'sugar' });
    container.classList.add('cafe-page');
    await selectPlace();
    const region = await screen.findByRole('region', { name: '주변 음료 비교' });
    const table = within(region).getByRole('table');
    expect(Array.from(table.querySelectorAll('a.cafe-compact-name')).map(link => link.getAttribute('href'))).toEqual(['/cafe/drinks/first?basis=serving', '/cafe/drinks/second?basis=serving']);
    expect(within(table).queryByRole('img', { name: '당류 최저' })).not.toBeInTheDocument();
    expect(within(region).getByText('현재 조건의 레시피 3개')).toBeInTheDocument();
    const mapAction = within(region).getAllByRole('button', { name: 'A 항동점 지도에서 보기' })[0];
    expect(mapAction).toBeVisible();
    expect(getComputedStyle(mapAction.closest('.cafe-compact-secondary')!).display).toBe('block');
    const map = screen.getByLabelText('매장 위치 지도');
    expect(screen.getByRole('link', { name: 'A 음료 보기' })).toHaveAttribute('href', '/cafe?brand=a&view=compare');
    expect(map.compareDocumentPosition(region) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    fireEvent.click(mapAction);
    await waitFor(() => expect(map.parentElement).toHaveFocus());
    fireEvent.click(within(screen.getByRole('navigation', { name: '주변 음료 페이지' })).getByRole('button', { name: '다음' }));
    expect(within(region).getByRole('img', { name: '당류 최저' })).toBeInTheDocument();
    expect(within(region).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/minimum?basis=serving');
    fireEvent.click(screen.getByRole('button', { name: '지도' }));
    await waitFor(() => expect(map.parentElement).toHaveFocus());
    expect(scroll.mock.contexts.at(-1)).toBe(map.parentElement);
    fireEvent.click(screen.getByRole('button', { name: 'A 항동점 핀' }));
    const branchButton = within(screen.getByRole('list', { name: '주변 매장 목록' })).getByRole('button', { name: /A 항동점/ });
    expect(branchButton).toHaveAttribute("aria-pressed", "true");
    expect(within(map.parentElement!).getByText("A 항동점")).toBeInTheDocument();
    expect(within(map.parentElement!).getByText(/지점 판매 미확인/)).toBeInTheDocument();
    expect(within(map.parentElement!).getByRole("link", { name: "이 브랜드 음료 보기" })).toHaveAttribute("href", "/cafe?brand=a&view=compare");
    expect(screen.queryByRole('link', { name: '선택 음료 영양정보 ›' })).not.toBeInTheDocument();
    expect(screen.queryByText(/ICE\/HOT · 사이즈별 레시피/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '목록' }));
    await waitFor(() => expect(screen.getByRole('list', { name: '주변 매장 목록' })).toHaveFocus());
  } finally { style.remove(); HTMLElement.prototype.scrollIntoView = original; vi.unstubAllGlobals(); }
});

it('joins nearby temperatures before paging, keeps exact ICE actions and avoids a lookup for local selection or equivalent selection objects', async () => {
  const recipe = (drinkKey: string, temperature: 'HOT' | 'ICE', menuName = '아메리카노') => ({ drinkKey, temperature, menuName, brandSlug: 'a', brandName: 'A', sizeLabel: 'L', volumeMl: 473, cupVolumeMl: 473, volumeSource: 'ROW', kcal: 12, sugarG: 0, caffeineMg: 114, caffeineStatus: 'DISCLOSED', sourceUrl: `https://example.com/${drinkKey}`, checkedAt: '2026-12-07' } as import('../../../api/rankingApi').CafeDrink);
  const hot = recipe('hot', 'HOT'), other = recipe('other', 'HOT', '다른 음료'), ice = recipe('ice', 'ICE');
  const rows = [hot, other, ice];
  const filters = { q: '아메리카노', size: 1 };
  const branch: CafeNearbyBranch = { storeKey: 'branch', brandSlug: 'a', brandName: 'A', displayName: 'A 항동점', address: '항동', latitude: 37.48, longitude: 126.82, distanceM: 50 };
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, totalStores: 1, mapStores: [branch], comparisonMetrics: rows, comparisonDrinks: [hot], comparisonScope: 'ALL_ELIGIBLE_NEARBY_RECIPES', brandGroups: [{ brandSlug: 'a', brandName: 'A', branches: [branch], selectedDrink: hot, variants: [hot] }] });
  function Harness() {
    const [selected, setSelected] = useState<Record<string, string>>({});
    return <CafeNearby filters={filters} catalogueRows={rows} quickRanking="sugar" embedded close={() => {}} initialSelection={{ a: 'hot' }} temperatureControl={{ selected, select: (key, drinkKey) => setSelected(previous => ({ ...previous, [key]: drinkKey })) }} />;
  }
  render(<MemoryRouter><QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><Harness /></QueryClientProvider></MemoryRouter>);
  await selectPlace();
  const region = await screen.findByRole('region', { name: '주변 음료 비교' });
  expect(within(region).getByText('현재 조건의 레시피 2개')).toBeInTheDocument();
  const calls = vi.mocked(api.searchCafeNearby).mock.calls.length;
  fireEvent.click(within(region).getByRole('button', { name: 'ICE' }));
  await waitFor(() => expect(within(region).getByRole('button', { name: 'ICE' })).toHaveAttribute('aria-pressed', 'true'));
  expect(within(within(region).getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/ice?basis=serving');
  expect(api.searchCafeNearby).toHaveBeenCalledTimes(calls);
  const pagination = within(region).getByRole('navigation', { name: '주변 음료 페이지' });
  fireEvent.click(within(pagination).getByRole('button', { name: '다음' }));
  expect(within(within(region).getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/other?basis=serving');
  fireEvent.click(within(pagination).getByRole('button', { name: '이전' }));
  expect(within(region).getByRole('button', { name: 'ICE' })).toHaveAttribute('aria-pressed', 'true');
  expect(api.searchCafeNearby).toHaveBeenCalledTimes(calls);
  fireEvent.click(within(region).getByRole('button', { name: 'A 항동점 지도에서 보기' }));
  await waitFor(() => expect(screen.getByLabelText('매장 위치 지도').parentElement).toHaveFocus());
  expect(screen.getByRole('button', { name: 'A 항동점 핀' })).toBeInTheDocument();
});

it('limits an empty milk result to nearby serving comparisons rather than denying named evidence', async () => {
  setup({ filters: { q: '녹차', milkOption: 'soy' } });
  await selectPlace();
  expect(await screen.findByText('선택한 주변 범위에서 두유 변경에 대해 현재 조건의 온도·크기별 비교 자료가 없습니다.')).toBeVisible();
  expect(screen.queryByText(/로 변경 가능한 메뉴가 현재 조건의 공식 자료에서 확인되지 않았습니다/)).toBeNull();
});

it('keeps named official brand guidance before the nearby empty serving state', async () => {
  const filters = { q: '녹차', milkOption: 'soy' as const };
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([{ brandSlug: 'starbucks', brandName: '스타벅스', count: 1, sourceUrls: [], checkedAt: '2026-12-07' }]);
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([{ brandSlug: 'starbucks', finishedAt: '2026-12-07T00:00:00Z', menuStatus: 'ok', milkStatus: 'partial', changedRows: 0, publishedMilk: 0, options: [{ scope: 'product', availability: 'named-product-statement', options: ['soy'], menuName: '제주 말차 라떼', checkedAt: '2026-12-07', sourcePublishedAt: '2026-01-28', sourceUrl: 'https://www.shinsegaegroupnewsroom.com/starbucks-tea-trend/' }] }]);
  render(<MemoryRouter><QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
    <CafeMilkFilter filters={filters} nearby update={vi.fn()} />
    <CafeNearby filters={filters} quickRanking="distance" embedded close={vi.fn()} />
  </QueryClientProvider></MemoryRouter>);
  const named = await screen.findByRole('region', { name: '메뉴 이름으로 확인된 우유 변경' });
  expect(within(named).getByText('제주 말차 라떼')).toBeVisible();
  expect(screen.getByText('브랜드 공식 안내입니다. 현재 위치 주변 매장의 제공 여부와 재고는 확인되지 않았습니다.')).toBeVisible();
  await selectPlace();
  const emptyState = await screen.findByText('선택한 주변 범위에서 두유 변경에 대해 현재 조건의 온도·크기별 비교 자료가 없습니다.');
  expect(named.compareDocumentPosition(emptyState) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
});

it('keeps all milk recipes in one nearby brand carousel without losing branch/map actions or requerying on paging', async () => {
  const rows = Array.from({ length: 23 }, (_, index) => ({ drinkKey: `a-${index}`, temperature: 'ICE', menuName: `오트 음료 ${index}`, brandSlug: 'a', brandName: 'A', kcal: index, sugarG: index, caffeineMg: 10, caffeineStatus: 'DISCLOSED', sourceUrl: 'https://example.com/drink', checkedAt: '2026-12-07' } as import('../../../api/rankingApi').CafeDrink));
  const other = { ...rows[0], drinkKey: 'b-one', brandSlug: 'b', brandName: 'B' };
  const branch: CafeNearbyBranch = { storeKey: 'branch', brandSlug: 'a', brandName: 'A', displayName: 'A 항동점', address: '항동', latitude: 37.48, longitude: 126.82, distanceM: 50 };
  const branchB = { ...branch, storeKey: 'branch-b', brandSlug: 'b', brandName: 'B', displayName: 'B 항동점', distanceM: 100 };
  vi.mocked(api.searchCafeNearby).mockResolvedValue({ ...empty, totalStores: 2, mapStores: [branch, branchB], comparisonMetrics: [...rows, other], comparisonScope: 'ALL_ELIGIBLE_NEARBY_RECIPES', brandGroups: [{ brandSlug: 'a', brandName: 'A', branches: [branch], selectedDrink: rows[0], variants: rows }, { brandSlug: 'b', brandName: 'B', branches: [branchB], selectedDrink: other, variants: [other] }] });
  render(<MemoryRouter><QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><CafeNearby filters={{ milkOption: 'oat', size: 1 }} catalogueRows={[...rows, other]} quickRanking="sugar" embedded close={vi.fn()} /></QueryClientProvider></MemoryRouter>);
  await selectPlace();
  const a = await screen.findByRole('region', { name: 'A 대체 우유 안내' });
  expect(within(a).getAllByRole('table')).toHaveLength(23);
  expect(within(a).getByRole('link', { name: /오트 음료 22/ })).toHaveAttribute('href', '/cafe/drinks/a-22?basis=serving');
  expect(screen.getByRole('list', { name: '주변 매장 목록' })).toBeInTheDocument();
  const calls = vi.mocked(api.searchCafeNearby).mock.calls.length;
  const navigation = screen.getByRole('navigation', { name: '주변 브랜드 페이지' });
  fireEvent.click(within(navigation).getByRole('button', { name: '다음' }));
  const b = await screen.findByRole('region', { name: 'B 대체 우유 안내' });
  expect(screen.queryByRole('region', { name: 'A 대체 우유 안내' })).toBeNull();
  fireEvent.click(within(b).getByRole('button', { name: 'B 항동점 지도에서 보기' }));
  await waitFor(() => expect(screen.getByLabelText('매장 위치 지도').parentElement).toHaveFocus());
  expect(screen.getByRole('button', { name: 'B 항동점 핀' })).toBeInTheDocument();
  expect(api.searchCafeNearby).toHaveBeenCalledTimes(calls);
});

it('asks for a place first without an empty map, view tabs or sort chips', () => {
  setup();
  expect(screen.getByRole('heading', { name: '내 주변 카페' })).toBeVisible();
  expect(screen.getByRole('button', { name: '지역 선택하기' })).toBeVisible();
  expect(screen.queryByRole('navigation', { name: '주변 보기' })).toBeNull();
  expect(screen.queryByRole('group', { name: '주변 빠른 정렬' })).toBeNull();
  expect(screen.queryByText('지역을 선택하면 가까운 카페를 보여드려요.')).toBeNull();
});

