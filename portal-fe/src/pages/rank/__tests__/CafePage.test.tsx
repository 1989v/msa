import { useEffect } from "react";
import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  MemoryRouter,
  Route,
  Routes,
  useLocation,
  useNavigate,
  type Location,
} from "react-router-dom";
import CafePage from "../CafePage";
import * as api from "../../../api/rankingApi";
import { cafeShortcutFallback } from "../cafeShortcuts";
import type { CafeDrink } from "../../../api/rankingApi";
import { pendingForTest, resetTrackerForTest } from "../../../analytics/tracker";
import { resetCafeTrackingForTest } from "../cafeTracking";
vi.mock("../../../api/rankingApi", () => ({
  fetchCafeShortcuts: vi.fn(),
  recordCafeShortcut: vi.fn(),
  fetchCafeNearbyCapability: vi.fn(),
  fetchCafeAreas: vi.fn(),
  searchCafeNearby: vi.fn(),
  fetchCafeDrinkNames: vi.fn(),
  fetchCafeSharedDrinkNames: vi.fn(),
  fetchCafeComparison: vi.fn(),
  fetchCafeBrands: vi.fn(),
  fetchCafeCollection: vi.fn(),
  fetchCafeGroups: vi.fn(),
  fetchCafeDrinks: vi.fn(),
  fetchCafeDrink: vi.fn(),
}));
vi.mock("../../../hooks/useResumeStatus", () => ({ useResumeStatus: () => false }));
vi.mock("../../../components/ThemeToggle", () => ({
  default: () => <span>테마</span>,
}));
vi.mock("../../../components/Footer", () => ({
  default: () => <footer>출처 안내</footer>,
}));
vi.mock("../../../hooks/useHeritageSurface", () => ({
  useHeritageSurface: () => {},
}));
const fixture = (patch: Partial<CafeDrink> = {}): CafeDrink => ({
  drinkKey: "key",
  drinkName: "바닐라라떼",
  brandSlug: "a",
  brandName: "브랜드",
  menuName: "바닐라라떼",
  menuNameEn: null,
  sourceCategory: "커피",
  temperature: "ICE",
  sizeLabel: "R",
  volumeMl: 414,
  servingBasis: "공식 414ml",
  kcal: 198.4,
  sugarG: 15.2,
  caffeineMg: 5,
  caffeineStatus: "DECAF",
  sodiumMg: null,
  carbsG: null,
  fatG: null,
  satFatG: null,
  proteinG: null,
  rawNutrition: { 카페인: "5 mg" },
  priceKrw: null,
  priceNote: null,
  allergens: null,
  sourceUrl: "https://example.com",
  checkedAt: "2026-10-20",
  notes: "기본 레시피",
  cupVolumeMl: 414,
  volumeSource: "ROW",
  drinkGroup: "바닐라라떼",
  sugarPer100ml: 3.6715,
  caffeinePer100ml: 1.2077,
  kcalPer100ml: 47.9227,
  ...patch,
});
function setup(path = "/cafe", props: Parameters<typeof CafePage>[0] = {}) {
  // MemoryRouter, not createMemoryRouter: the data router builds a fetch Request with jsdom's AbortSignal,
  // which Node 24's undici rejects, so every navigation silently failed in CI while passing on Node 22.
  const router = {
    state: { location: undefined as unknown as Location },
    navigate: (() => {}) as ReturnType<typeof useNavigate>,
  };
  function LocationProbe() {
    const location = useLocation();
    const navigate = useNavigate();
    useEffect(() => {
      router.state.location = location;
      router.navigate = navigate;
    }, [location, navigate]);
    return null;
  }
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <LocationProbe />
        <Routes>
          <Route path="/cafe/search" element={<CafePage {...props} />} />
          <Route path="/cafe/filter" element={<CafePage {...props} />} />
          <Route path="/cafe/results" element={<CafePage {...props} />} />
          <Route path="/cafe" element={<CafePage {...props} />} />
          <Route
            path="/cafe/drink/:drinkName"
            element={<CafePage {...props} />}
          />
          <Route
            path="/cafe/drinks/:drinkKey"
            element={<CafePage {...props} />}
          />
          <Route path="/cafe/brand/:brandSlug" element={<CafePage {...props} />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
  return router;
}
beforeEach(() => {
  sessionStorage.removeItem('cafe:summary-open');
  vi.mocked(api.fetchCafeSharedDrinkNames).mockResolvedValue([]);
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([]);
  vi.mocked(api.fetchCafeShortcuts).mockResolvedValue({
    source: "COLD_START",
    asOf: "2026-12-04",
    entries: cafeShortcutFallback,
  });
  vi.mocked(api.recordCafeShortcut).mockResolvedValue(undefined);
  vi.mocked(api.fetchCafeNearbyCapability).mockResolvedValue({
    nearbyEnabled: false,
    reason: "SOURCE_NOT_READY",
    sourceAsOf: null,
    fetchedAt: null,
  });
  vi.mocked(api.fetchCafeAreas).mockResolvedValue([]);
  vi.mocked(api.fetchCafeDrinkNames).mockResolvedValue([]);
  vi.mocked(api.fetchCafeComparison).mockResolvedValue([
    {
      brandSlug: "a",
      brandName: "브랜드",
      representative: fixture(),
      variants: [fixture()],
    },
  ]);
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([
    {
      brandSlug: "a",
      brandName: "브랜드",
      count: 5,
      checkedAt: "2026-10-20",
      sourceUrls: ["https://example.com"],
    },
  ]);
  vi.mocked(api.fetchCafeGroups).mockResolvedValue([
    { group: "바닐라라떼", count: 5 },
  ]);
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: [fixture()],
    totalElements: 1,
    page: 0,
    size: 20,
    sizeLabels: ["R", "Tall(톨)"],
  });
  vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture());
  localStorage.clear();
  sessionStorage.clear();
  vi.spyOn(window, "scrollTo").mockImplementation(() => {});
});
afterEach(() => {
  vi.clearAllMocks();
  vi.useRealTimers();
});

describe("reference screens", () => {
  it("uses a search-only home, real utility actions and nutrient shortcuts", () => {
    setup();
    expect(screen.getByRole("switch", { name: "내 주변" })).toHaveAttribute("aria-checked", "false");
    expect(
      screen.getByRole("heading", { name: "오늘 마실 음료, 더 쉽고 똑똑하게 비교하세요." }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "영양정보 업데이트" }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /당류 낮은 음료/ }),
    ).toBeInTheDocument();
  });
  it("keeps typing after a debounce pause and commits on Enter", async () => {
    setup();
    const input = screen.getByRole("combobox", { name: "메뉴 검색" });
    fireEvent.focus(input);
    fireEvent.change(input, { target: { value: "연" } });
    await waitFor(() =>
      expect(api.fetchCafeDrinks).toHaveBeenCalledWith(
        expect.objectContaining({ q: "연" }),
      ),
    );
    expect(input).toBeInTheDocument();
    fireEvent.change(input, { target: { value: "연유라떼" } });
    fireEvent.submit(input.closest("form")!);
    await screen.findByRole("heading", { name: "연유라떼 비교" });
    expect(screen.getByRole("combobox", { name: "메뉴 검색" })).toBe(input);
    expect(input).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "검색어 수정" }));
    expect(input).toHaveFocus();
    expect(screen.getByRole("combobox", { name: "메뉴 검색" })).toHaveValue(
      "연유라떼",
    );
  });
  it("selects eligible similar alternatives before choosing the brand recipe", async () => {
    const exact = fixture({ drinkKey: "exact", matchType: "EXACT" }),
      similar = fixture({
        drinkKey: "similar",
        menuName: "돌체라떼",
        matchType: "SIMILAR",
      });
    vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
      content: [exact, similar],
      totalElements: 2,
      page: 0,
      size: 20,
      brandGroups: [
        {
          brandSlug: "a",
          brandName: "브랜드",
          menus: [
            {
              brandSlug: "a",
              brandName: "브랜드",
              representative: exact,
              variants: [exact],
            },
            {
              brandSlug: "a",
              brandName: "브랜드",
              representative: similar,
              variants: [similar],
            },
          ],
        },
      ],
    });
    setup("/cafe?q=연유라떼");
    const tabs = screen.getByRole("group", { name: "검색 일치 범위" });
    await within(tabs).findByRole("button", { name: "전체 2" });
    expect(
      within(tabs).getByRole("button", { name: "정확히 일치 1" }),
    ).toBeInTheDocument();
    fireEvent.click(within(tabs).getByRole("button", { name: "별칭·유사 메뉴 1" }));
    await waitFor(() =>
      expect(
        screen.getByRole("link", { name: /돌체라떼/ }),
      ).toHaveAttribute("href", "/cafe/drinks/similar?basis=serving"),
    );
  });
  it("normalizes named URLs while retaining query compatibility", async () => {
    const router = setup("/cafe/drink/바닐라라떼?temperature=HOT&basis=100ml");
    await waitFor(() => expect(router.state.location.pathname).toBe("/cafe"));
    const query = new URLSearchParams(router.state.location.search);
    expect(query.get("q")).toBe("바닐라라떼");
    expect(query.get("temperature")).toBe("HOT");
    expect(query.get("basis")).toBe("100ml");
  });
  it("keeps the drink title, canonical and index rule after a named URL is normalized", async () => {
    vi.mocked(api.fetchCafeDrinkNames).mockImplementation(async (q) => [
      { drinkName: q, brandCount: 16, rowCount: 40 },
    ]);
    const router = setup("/cafe/drink/바닐라라떼");
    await waitFor(() => expect(router.state.location.pathname).toBe("/cafe"));
    await waitFor(() =>
      expect(document.title).toBe(
        "바닐라라떼 카페인·당류·칼로리 카페별 비교 | 1989v 랭킹",
      ),
    );
    expect(document.head.querySelector('link[rel="canonical"]')).toHaveAttribute(
      "href",
      `https://rank.1989v.com/cafe/drink/${encodeURIComponent("바닐라라떼")}`,
    );
    expect(document.head.querySelector('meta[name="robots"]')).toBeNull();
    await act(async () =>
      router.navigate(`/cafe${router.state.location.search}&temperature=HOT`),
    );
    await waitFor(() =>
      expect(document.head.querySelector('meta[name="robots"]')).toHaveAttribute(
        "content",
        "noindex, follow",
      ),
    );
  });
  it("keeps a drink sold by few cafes out of the index", async () => {
    vi.mocked(api.fetchCafeDrinkNames).mockImplementation(async (q) => [
      { drinkName: q, brandCount: 2, rowCount: 3 },
    ]);
    setup("/cafe/drink/바닐라라떼");
    await waitFor(() =>
      expect(document.head.querySelector('meta[name="robots"]')).toHaveAttribute(
        "content",
        "noindex, follow",
      ),
    );
  });
  it("saves the actual search and exposes it in My", async () => {
    const router = setup("/cafe?q=라떼");
    fireEvent.click(screen.getByRole("button", { name: "이 검색 찜하기" }));
    expect(
      screen.getByRole("button", { name: "이 검색 찜 해제" }),
    ).toHaveAttribute("aria-pressed", "true");
    await act(async () => router.navigate("/cafe?view=my"));
    expect(
      screen.getByRole("link", { name: "라떼 비교 ›" }),
    ).toBeInTheDocument();
  });
  it("opens official update evidence and closes with Escape", async () => {
    vi.mocked(api.fetchCafeCollection).mockResolvedValue([{
      brandSlug: "coffeebean", finishedAt: "2026-12-07T00:00:00Z", menuStatus: "ok", milkStatus: "partial", changedRows: 0, publishedMilk: 0,
      options: [{ scope: "store", availability: "listed-at-store", options: ["soy"], checkedAt: "2026-12-07", storeId: "140", storeName: "테헤란로비젼타워점", sourceUrl: "https://www.coffeebeankorea.com/store/store_mobile_popup.asp?StoreNo=140" }],
    }]);
    setup();
    fireEvent.click(screen.getByRole("button", { name: "영양정보 업데이트" }));
    const dialog = screen.getByRole("dialog", {
      name: "영양정보 출처 · 업데이트",
    });
    expect(
      await within(dialog).findByRole("link", { name: "브랜드 공식 홈페이지 ↗" }),
    ).toHaveAttribute("href", "https://example.com");
    expect(await within(dialog).findByText(/테헤란로비젼타워점 안내 · 다른 매장 미확인/)).toBeVisible();
    expect(within(dialog).getByRole("link", { name: "공식 안내 ↗" })).toHaveAttribute("href", "https://www.coffeebeankorea.com/store/store_mobile_popup.asp?StoreNo=140");
    fireEvent.keyDown(dialog, { key: "Escape" });
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });
  it("shows compact facts and a genuine favorite on detail", async () => {
    setup("/cafe/drinks/key");
    await screen.findByRole("heading", { name: "바닐라라떼" });
    const heart = screen.getByRole("button", { name: "이 음료 찜" });
    fireEvent.click(heart);
    expect(heart).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByText("메뉴명")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "주변 매장에서 보기" }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("tab")).not.toBeInTheDocument();
  });
  it("carries HOT, size, caffeine and basis into the nearby selected recipe", async () => {
    vi.mocked(api.fetchCafeDrink).mockResolvedValue(
      fixture({ temperature: "HOT", sizeLabel: "L", drinkKey: "hot-large" }),
    );
    const router = setup("/cafe/drinks/hot-large?basis=100ml", {
      nearbyEnabled: true,
    });
    fireEvent.click(
      await screen.findByRole("button", { name: "주변 매장에서 보기" }),
    );
    await waitFor(() => expect(router.state.location.pathname).toBe("/cafe"));
    const query = new URLSearchParams(router.state.location.search);
    expect(query.get("recipe")).toBe("hot-large");
    expect(query.get("temperature")).toBe("HOT");
    expect(query.get("sizeLabel")).toBe("L");
    expect(query.get("basis")).toBe("100ml");
    expect(query.getAll("caffeineStatus")).toEqual(["DECAF"]);
  });
  it("exits nearby when browser history returns to a plain café URL", async () => {
    const router = setup("/cafe?view=nearby", { nearbyEnabled: true });
    expect(
      screen.getByRole("heading", { name: "내 주변 카페" }),
    ).toBeInTheDocument();
    await act(async () => router.navigate("/cafe"));
    expect(
      await screen.findByRole("heading", {
        name: "오늘 마실 음료, 더 쉽고 똑똑하게 비교하세요.",
      }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("heading", { name: "내 주변 카페" }),
    ).not.toBeInTheDocument();
  });
  it("keeps filter trailing slash and result action working", async () => {
    const router = setup("/cafe/filter/");
    expect(
      screen.getByRole("heading", { name: "조건으로 찾기" }),
    ).toBeInTheDocument();
    // 들어오자마자 걸리는 조건은 없다 — 고른 조건만 주소에 실린다.
    expect(screen.getByRole("button", { name: "조건을 골라 주세요" })).toBeDisabled();
    expect(api.fetchCafeDrinks).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "10g 이하" }));
    fireEvent.click(
      await screen.findByRole("button", {
        name: "조건에 맞는 음료 찾기 (1개)",
      }),
    );
    await waitFor(() => expect(router.state.location.pathname).toBe("/cafe"));
    const applied = new URLSearchParams(router.state.location.search);
    expect(applied.get("maxSugar")).toBe("10");
    expect(applied.get("maxCaffeine")).toBeNull();
    expect(applied.get("maxKcal")).toBeNull();
  });
});

describe("preserved comparison contracts", () => {
  it("keeps count errors retryable and never fabricates a count", async () => {
    vi.mocked(api.fetchCafeDrinks).mockRejectedValue(new Error("offline"));
    setup("/cafe/filter");
    fireEvent.click(screen.getByRole("button", { name: "50mg 이하" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "개수를 불러오지 못했습니다",
    );
    expect(screen.getByRole("button", { name: /조회 실패/ })).toBeDisabled();
    vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
      content: [],
      totalElements: 0,
      page: 0,
      size: 1,
    });
    fireEvent.click(screen.getByRole("button", { name: "다시 시도" }));
    expect(
      await screen.findByRole("button", {
        name: "조건에 맞는 음료 찾기 (0개)",
      }),
    ).toBeEnabled();
  });
  it("labels estimated volumes honestly and excludes estimates from concentration", async () => {
    vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
      content: [
        fixture({
          volumeSource: "WEIGHT_ESTIMATE",
          cupVolumeMl: 360,
          volumeMl: null,
          sizeLabel: "S",
        }),
      ],
      totalElements: 1,
      page: 0,
      size: 20,
    });
    setup("/cafe?q=라떼");
    await screen.findByRole("table");
    expect(
      screen.getByText("ICE · S · 용량 미표시 · 디카페인"),
    ).toBeInTheDocument();
    fireEvent.change(screen.getByRole("combobox", { name: "영양정보 기준" }), {
      target: { value: "100ml" },
    });
    await waitFor(() =>
      expect(screen.getAllByText("공개 수치 없음")).toHaveLength(3),
    );
  });
  it("counts successful committed aliases once and excludes typing and empty results", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date("2040-01-02T01:00:00Z"));
    setup();
    let input = screen.getByRole("combobox", { name: "메뉴 검색" });
    fireEvent.focus(input);
    fireEvent.change(input, { target: { value: "말차라테" } });
    await waitFor(() =>
      expect(api.fetchCafeDrinks).toHaveBeenCalledWith(
        expect.objectContaining({ q: "말차라테" }),
      ),
    );
    expect(api.recordCafeShortcut).not.toHaveBeenCalled();
    fireEvent.submit(input.closest("form")!);
    await waitFor(() =>
      expect(api.recordCafeShortcut).toHaveBeenCalledWith(
        "green-tea",
        "SEARCH",
      ),
    );
    fireEvent.click(screen.getByRole("button", { name: "검색어 수정" }));
    input = screen.getByRole("combobox", { name: "메뉴 검색" });
    fireEvent.submit(input.closest("form")!);
    await act(async () => Promise.resolve());
    expect(api.recordCafeShortcut).toHaveBeenCalledTimes(1);
    vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
      content: [],
      totalElements: 0,
      page: 0,
      size: 200,
    });
    fireEvent.click(screen.getByRole("button", { name: "검색어 수정" }));
    input = screen.getByRole("combobox", { name: "메뉴 검색" });
    fireEvent.change(input, { target: { value: "딸기" } });
    fireEvent.submit(input.closest("form")!);
    await screen.findByText("‘딸기’ 검색 결과가 없습니다.");
    expect(api.recordCafeShortcut).toHaveBeenCalledTimes(1);
  });
  it("retains all-page ties and opt-in maxima across pagination and basis", async () => {
    const rows = [
      fixture({
        drinkKey: "a",
        brandSlug: "a",
        brandName: "A",
        sugarG: 0,
        caffeineMg: 0,
        caffeineStatus: "ZERO",
        cupVolumeMl: 100,
      }),
      fixture({
        drinkKey: "b",
        brandSlug: "b",
        brandName: "B",
        sugarG: 0,
        cupVolumeMl: 100,
      }),
      fixture({
        drinkKey: "c",
        brandSlug: "c",
        brandName: "C",
        sugarG: 20,
        cupVolumeMl: 100,
      }),
    ];
    vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
      content: rows,
      totalElements: 3,
      page: 0,
      size: 200,
    });
    setup("/cafe?q=라떼&size=1&sort=sugar");
    const table = await screen.findByRole("table");
    expect(within(table).getByLabelText("당류 최저")).toBeInTheDocument();
    const summary = screen.getByRole("region", {
      name: "선택 레시피 영양 요약",
    });
    fireEvent.click(within(summary).getByRole("button", { name: "자세히" }));
    expect(summary).toHaveTextContent("공동 최저 2개");
    expect(summary).toHaveTextContent("현재 조건의 레시피 3개");
    fireEvent.click(within(summary).getByText("비교 기준 · 최고 수치"));
    fireEvent.click(screen.getByRole("checkbox", { name: "최고 수치도 보기" }));
    expect(screen.getByRole("heading", { name: "당류 최고" })).toBeVisible();
    fireEvent.click(
      within(
        screen.getByRole("navigation", { name: "브랜드 페이지" }),
      ).getByRole("button", { name: "다음" }),
    );
    await waitFor(() =>
      expect(
        within(screen.getByRole("table")).getByRole("link"),
      ).toHaveAttribute("href", "/cafe/drinks/b?basis=serving"),
    );
    fireEvent.change(screen.getByRole("combobox", { name: "영양정보 기준" }), {
      target: { value: "100ml" },
    });
    await waitFor(() =>
      expect(
        within(screen.getByRole("table")).getByLabelText("당류 최저"),
      ).toBeInTheDocument(),
    );
    expect(
      screen.getByRole("checkbox", { name: "최고 수치도 보기" }),
    ).toBeChecked();
  });
  it("applies user priorities across exact and similar globally before pagination", async () => {
    const rows = [
      fixture({
        drinkKey: "exact",
        brandSlug: "a",
        sugarG: 20,
        matchType: "EXACT",
      }),
      fixture({
        drinkKey: "similar",
        brandSlug: "b",
        sugarG: 0,
        matchType: "SIMILAR",
      }),
    ];
    vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
      content: rows,
      totalElements: 2,
      page: 0,
      size: 200,
    });
    const router = setup("/cafe?q=녹차&size=1");
    await screen.findByRole("table");
    fireEvent.click(screen.getByRole("button", { name: /정렬:/ }));
    fireEvent.click(screen.getByRole("radio", { name: "당류 낮은 순" }));
    await waitFor(() =>
      expect(
        within(screen.getByRole("table")).getByRole("link"),
      ).toHaveAttribute("href", "/cafe/drinks/similar?basis=serving"),
    );
    fireEvent.click(screen.getByRole("button", { name: /정렬:/ }));
    fireEvent.click(screen.getByText("정렬 우선순위"));
    fireEvent.change(
      screen.getByRole("combobox", { name: "정렬 우선순위 2" }),
      { target: { value: "caffeine:desc" } },
    );
    expect(
      new URLSearchParams(router.state.location.search).getAll("priorities"),
    ).toEqual(["sugar:asc", "caffeine:desc"]);
  });
  it("keeps Korean IME composition out of queries and commit events", async () => {
    setup();
    const input = screen.getByRole("combobox", { name: "메뉴 검색" });
    fireEvent.focus(input);
    fireEvent.compositionStart(input);
    fireEvent.change(input, { target: { value: "ㅁ" } });
    fireEvent.submit(input.closest("form")!);
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 300));
    });
    expect(api.fetchCafeDrinks).not.toHaveBeenCalled();
    expect(api.recordCafeShortcut).not.toHaveBeenCalled();
    fireEvent.compositionEnd(input);
    fireEvent.change(input, { target: { value: "말차" } });
    fireEvent.submit(input.closest("form")!);
    await screen.findByRole("heading", { name: "말차 비교" });
  });
});

describe("viewport-safe comparison filters", () => {
  it.each([320, 390, 1280])(
    "uses one viewport dialog at %ipx and preserves filters after dismissal",
    async (width) => {
      const originalWidth = window.innerWidth;
      Object.defineProperty(window, "innerWidth", {
        configurable: true,
        value: width,
      });
      try {
        vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
          content: [fixture()],
          totalElements: 1,
          page: 0,
          size: 20,
          brandCounts: [{ brandSlug: "a", brandName: "브랜드", count: 1 }],
        });
        const router = setup("/cafe?q=라떼&temperature=ICE&basis=100ml");
        await screen.findByRole("table");
        const trigger = screen.getByRole("button", { name: "비교 조건: 전체" });
        trigger.focus();
        fireEvent.click(trigger);
        const dialog = screen.getByRole("dialog", { name: "비교 조건" });
        expect(trigger).toHaveAttribute("aria-expanded", "true");
        expect(screen.getAllByRole("dialog")).toHaveLength(1);
        expect(dialog.closest(".cafe-essential-controls")).toBeNull();
        expect(dialog.parentElement).toHaveClass("cafe-sheet-backdrop");
        expect(document.querySelector(".cafe-popover-panel")).toBeNull();
        expect(
          within(dialog).getAllByRole("combobox", { name: "카페인 조건" }),
        ).toHaveLength(1);
        fireEvent.click(
          await within(dialog).findByRole("button", { name: "브랜드" }),
        );
        fireEvent.change(
          within(dialog).getByRole("combobox", { name: "카페인 조건" }),
          { target: { value: "decaf" } },
        );
        await waitFor(() =>
          expect(
            new URLSearchParams(router.state.location.search).get("caffeine"),
          ).toBe("decaf"),
        );
        expect(
          within(dialog).getByRole("link", { name: "영양 수치 조건 ›" }),
        ).toHaveAttribute("href", expect.stringContaining("caffeine=decaf"));
        const first = within(dialog).getByRole("button", { name: "닫기" });
        const last = within(dialog).getByRole("link", {
          name: "영양 수치 조건 ›",
        });
        last.focus();
        fireEvent.keyDown(dialog, { key: "Tab" });
        expect(first).toHaveFocus();
        fireEvent.keyDown(dialog, { key: "Tab", shiftKey: true });
        expect(last).toHaveFocus();
        fireEvent.keyDown(dialog, { key: "Escape" });
        expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
        expect(trigger).toHaveFocus();
        expect(trigger).toHaveAttribute("aria-expanded", "false");
        fireEvent.click(trigger);
        const reopened = screen.getByRole("dialog", { name: "비교 조건" });
        expect(
          within(reopened).getByRole("combobox", { name: "카페인 조건" }),
        ).toHaveValue("decaf");
        expect(
          within(reopened).getByRole("button", { name: "브랜드" }),
        ).toHaveAttribute("aria-pressed", "true");
        fireEvent.click(
          within(reopened).getByRole("button", {
            name: "연관 메뉴 별도로 보기",
          }),
        );
        expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
        const query = new URLSearchParams(router.state.location.search);
        expect(query.get("match")).toBe("related");
        expect(query.get("includeRelated")).toBe("true");
        expect(query.get("temperature")).toBe("ICE");
        expect(query.get("basis")).toBe("100ml");
      } finally {
        Object.defineProperty(window, "innerWidth", {
          configurable: true,
          value: originalWidth,
        });
      }
    },
  );
});

it("keeps desktop search and brand conditions visible without a dialog or duplicate inputs", async () => {
  vi.stubGlobal('matchMedia', () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
  try {
    setup('/cafe?q=바닐라라떼');
    expect(await screen.findByRole('combobox', { name: '메뉴 검색' })).toBeVisible();
    const conditions = screen.getByRole('complementary', { name: '비교 조건' });
    expect(within(conditions).getByRole('button', { name: '전체 브랜드' })).toBeVisible();
    expect(screen.getAllByRole('combobox', { name: '메뉴 검색' })).toHaveLength(1);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    fireEvent.change(screen.getByRole('combobox', { name: '온도' }), { target: { value: 'HOT' } });
    await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenLastCalledWith(expect.objectContaining({ temperature: 'HOT' })));
  } finally { vi.unstubAllGlobals(); }
});

it('offers a desktop home heading and official updates from the masthead', async () => {
  vi.stubGlobal('matchMedia', () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
  try {
    setup();
    expect(screen.getByRole('heading', { level: 1, name: '오늘 마실 음료, 더 쉽고 똑똑하게 비교하세요.' })).toBeVisible();
    const masthead = screen.getByRole('navigation', { name: '사이트 내비게이션' });
    fireEvent.click(within(masthead).getByRole('button', { name: '영양정보 업데이트', hidden: true }));
    expect(await screen.findByRole('dialog', { name: '영양정보 출처 · 업데이트' })).toBeVisible();
  } finally { vi.unstubAllGlobals(); }
});

it('removes stale autocomplete immediately before a changed query can be tapped', async () => {
  vi.stubGlobal('matchMedia', () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
  vi.mocked(api.fetchCafeDrinkNames).mockImplementation(async q => [{ drinkName: q, brandCount: 16, rowCount: 16 }]);
  try {
    const router = setup('/cafe?q=연유라떼');
    const input = screen.getByRole('combobox', { name: '메뉴 검색' });
    fireEvent.focus(input);
    const oldSuggestion = await screen.findByRole('option', { name: '연유라떼' });
    fireEvent.change(input, { target: { value: '녹차' } });
    // This assertion is synchronous: the previous result must disappear before the debounce.
    expect(screen.queryByRole('listbox', { name: '음료명 자동완성' })).not.toBeInTheDocument();
    fireEvent.click(oldSuggestion);
    expect(new URLSearchParams(router.state.location.search).get('drinkName')).toBeNull();
    const currentSuggestion = await screen.findByRole('option', { name: '녹차' });
    fireEvent.click(currentSuggestion);
    await waitFor(() => {
      const query = new URLSearchParams(router.state.location.search);
      expect(query.get('q')).toBe('녹차');
      expect(query.get('drinkName')).toBe('녹차');
    });
  } finally { vi.unstubAllGlobals(); }
});


it('uses the shared desktop header and footer on every cafe view while preserving live navigation context', async () => {
  vi.stubGlobal('matchMedia', () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
  try {
    const router = setup('/cafe?q=라떼&brand=a&basis=100ml&recipe=key&radius=3000');
    const header = screen.getByRole('navigation', { name: '사이트 내비게이션' });
    expect(within(header).getByRole('link', { name: '1989v 홈', hidden: true })).toHaveAttribute('href', '/');
    expect(within(header).getByRole('link', { name: '통합 검색', hidden: true })).toHaveAttribute('href', '/search');
    expect(within(header).getByRole('link', { name: '음료 비교' })).toHaveAttribute('aria-current', 'page');
    expect(screen.queryByRole('navigation', { name: '카페 메뉴' })).not.toBeInTheDocument();
    expect(within(header).queryByText('게임 닉네임')).not.toBeInTheDocument();
    for (const label of ['찜', '마이', '내 주변', '음료 비교']) {
      const link = within(header).getByRole('link', { name: label });
      const target = new URL(link.getAttribute('href')!, 'https://example.test');
      expect(target.searchParams.get('recipe')).toBe('key');
      expect(target.searchParams.get('radius')).toBe('3000');
      expect(target.searchParams.get('basis')).toBe('100ml');
      fireEvent.click(link);
      expect(router.state.location.pathname).toBe('/cafe');
      expect(link).toHaveAttribute('aria-current', 'page');
      expect(screen.getByRole('contentinfo')).toBeInTheDocument();
    }
  } finally { vi.unstubAllGlobals(); }
});

it('scales only disclosed extra nutrients with 100ml and keeps daily caffeine based on the whole serving', async () => {
  vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture({ cupVolumeMl: 400, volumeMl: 400, caffeineMg: 200, sodiumMg: 40, proteinG: null }));
  setup('/cafe/drinks/key?basis=100ml');
  await screen.findByRole('heading', { name: '바닐라라떼' });
  expect(screen.getByText('10mg')).toBeInTheDocument();
  expect(screen.queryByText(/컵 용량\(ml\)이 없어/)).not.toBeInTheDocument();
  expect(screen.queryByText('단백질')).not.toBeInTheDocument();
  expect(screen.getByText(/한 잔 전체 200mg/)).toHaveTextContent('성인 최대량의 50%');
  expect(screen.getByText(/2025 한국인/)).toHaveTextContent('총당류이므로 이 기준의 비율로 환산하지 않습니다');
});

it('removes base nutrition and comparison selection for an unreported milk change and restores the base', async () => {
  vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture({ milkOptions: { status: 'verified', options: ['low-fat', 'lactose-free', 'oat'], sourceUrl: 'https://example.com/option', checkedAt: '2026-12-06' } }));
  setup('/cafe/drinks/key');
  await screen.findByRole('heading', { name: '바닐라라떼' });
  fireEvent.click(screen.getByRole('button', { name: '저지방' }));
  expect(screen.getByText('변경 후 영양정보 미공개')).toBeInTheDocument();
  expect(screen.queryByText('198.4')).not.toBeInTheDocument();
  expect(screen.getByText(/이 선택의 카페인이 공개되지/)).toBeInTheDocument();
  expect(screen.getByText(/추가 비용 정보 없음/)).toBeInTheDocument();
  expect(screen.getByRole('button', { name: '기본 메뉴 찜' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: '기본 메뉴 주변 매장' })).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: '기본 레시피' }));
  expect(screen.getByText('198.4')).toBeInTheDocument();
});

it('shows named lactose-free nutrition only after fetching the matching official serving', async () => {
  const base = fixture({ milkOptions: { status: 'verified', options: ['lactose-free'], sourceUrl: 'https://example.com/option', checkedAt: '2026-12-06', lactoseFreeRecipeKey: 'lactose' } });
  vi.mocked(api.fetchCafeDrink).mockImplementation(async key => key === 'lactose' ? fixture({ drinkKey: 'lactose', menuName: '락토프리 카페 라떼', kcal: 123, sugarG: 9 }) : base);
  const router = setup('/cafe/drinks/key');
  await screen.findByRole('heading', { name: '바닐라라떼' });
  fireEvent.click(screen.getByRole('button', { name: '락토프리' }));
  expect(await screen.findByText('123')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: '락토프리 카페 라떼' })).toHaveAttribute('href', '/cafe/drinks/lactose?basis=serving');
  expect(screen.getByText(/주문 옵션의 실제 영양과 다를 수/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: '공식 참고 메뉴 찜' }));
  expect(screen.getByRole('button', { name: '공식 참고 메뉴 찜' })).toHaveAttribute('aria-pressed', 'true');
  fireEvent.click(screen.getByRole('button', { name: '공식 참고 메뉴 주변 매장' }));
  await waitFor(() => expect(new URLSearchParams(router.state.location.search).get('recipe')).toBe('lactose'));
});

it('keeps desktop home actions together and omits empty brand disclosure after loading', async () => {
  vi.stubGlobal('matchMedia', () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([]);
  try {
    setup();
    const nearby = screen.getByRole('button', { name: /내 주변 카페 찾기/ });
    expect(nearby.parentElement).toHaveClass('cafe-home-actions');
    expect(screen.getByRole('navigation', { name: '빠른 메뉴' }).parentElement).toHaveClass('cafe-home-popular');
    expect(screen.getByRole('button', { name: '당류 낮은 음료' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '카페인 낮은 음료' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '칼로리 낮은 음료' })).toBeInTheDocument();
    await waitFor(() => expect(screen.queryByText('브랜드로 둘러보기')).not.toBeInTheDocument());
    expect(nearby).toBeInTheDocument();
  } finally { vi.unstubAllGlobals(); }
});

it('keeps typed milk selection in URL/back state and excludes low-fat, native and unknown recipes from actual results', async () => {
  const recipe = (key: string, status: 'verified' | 'native' | 'unavailable' | undefined, options: string[]) => fixture({ drinkKey: key, brandSlug: key, brandName: key, milkOptions: status ? { status, options, sourceUrl: 'https://example.com/exact', checkedAt: '2026-12-06' } : undefined });
  const rows = [recipe('oat', 'verified', ['oat']), recipe('lactose', 'verified', ['lactose-free']), recipe('lowfat', 'verified', ['low-fat']), recipe('native', 'native', ['oat']), recipe('unavailable', 'unavailable', ['oat']), recipe('unknown', undefined, [])];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: rows, totalElements: rows.length, page: 0, size: 200 });
  const router = setup('/cafe?verifiedAlternativeMilk=true');
  const selector = screen.getByRole('combobox', { name: '우유 종류' });
  expect(selector).toHaveValue('any');
  await screen.findAllByRole('table');
  const table = screen.getByRole('region', { name: '검색 결과' });
  expect(table.querySelectorAll('a.cafe-compact-name')).toHaveLength(2);
  expect(table.querySelector('a[href="/cafe/drinks/lowfat?basis=serving"]')).toBeNull();
  fireEvent.change(selector, { target: { value: 'oat' } });
  await waitFor(() => expect(new URLSearchParams(router.state.location.search).get('milkOption')).toBe('oat'));
  await waitFor(() => expect(within(screen.getByRole('table')).getAllByRole('link')).toHaveLength(1));
  expect(screen.getByText('오트 변경 가능')).toBeInTheDocument();
  fireEvent.change(selector, { target: { value: 'soy' } });
  expect(await screen.findByText('온도·크기별 우유 변경 확인 레시피 0개 · 공식 메뉴 안내 0개')).toBeInTheDocument();
  expect(screen.queryByRole('table')).not.toBeInTheDocument();
  act(() => router.navigate(-1));
  await waitFor(() => expect(screen.getByRole('combobox', { name: '우유 종류' })).toHaveValue('oat'));
  await screen.findByRole('table');
  fireEvent.change(screen.getByRole('combobox', { name: '우유 종류' }), { target: { value: '' } });
  await waitFor(() => expect(new URLSearchParams(router.state.location.search).has('milkOption')).toBe(false));
  expect(new URLSearchParams(router.state.location.search).has('verifiedAlternativeMilk')).toBe(false);
});

it('keeps one search and nearby switch visible on mobile deep-link results and uses the heading to focus it', async () => {
  setup('/cafe?q=카페라떼');
  const input = screen.getByRole('combobox', { name: '메뉴 검색' });
  expect(input).toBeVisible();
  const toggle = screen.getByRole('switch', { name: '내 주변' });
  expect(toggle).toBeVisible();
  fireEvent.click(screen.getByRole('button', { name: '검색어 수정' }));
  expect(input).toHaveFocus();
  fireEvent.click(toggle);
  expect(screen.getByRole('combobox', { name: '메뉴 검색' })).toBe(input);
  expect(screen.getAllByRole('switch', { name: '내 주변' })).toHaveLength(1);
  expect(toggle).toHaveAttribute('aria-checked', 'true');
});

it('composes rapid scope and milk changes in both directions without restoring a stale view', async () => {
  const router = setup('/cafe?view=nearby&q=라떼&milkOption=soy');
  act(() => {
    fireEvent.click(screen.getByRole('switch', { name: '내 주변' }));
    fireEvent.change(screen.getByRole('combobox', { name: '우유 종류' }), { target: { value: '' } });
  });
  await waitFor(() => expect(new URLSearchParams(router.state.location.search).get('view')).toBe('compare'));
  expect(screen.getByRole('switch', { name: '내 주변' })).toHaveAttribute('aria-checked', 'false');
  expect(new URLSearchParams(router.state.location.search).has('milkOption')).toBe(false);
  act(() => {
    fireEvent.click(screen.getByRole('switch', { name: '내 주변' }));
    fireEvent.change(screen.getByRole('combobox', { name: '우유 종류' }), { target: { value: 'oat' } });
  });
  await waitFor(() => expect(new URLSearchParams(router.state.location.search).get('view')).toBe('nearby'));
  expect(new URLSearchParams(router.state.location.search).get('milkOption')).toBe('oat');
  expect(screen.getByRole('switch', { name: '내 주변' })).toHaveAttribute('aria-checked', 'true');
});

it('retains nearby scope and both serving controls when temperature and basis change rapidly', async () => {
  const router = setup('/cafe?view=nearby&q=라떼');
  expect(screen.queryByRole('group', { name: '검색 일치 범위' })).not.toBeInTheDocument();
  act(() => {
    fireEvent.change(screen.getByRole('combobox', { name: '온도' }), { target: { value: 'HOT' } });
    fireEvent.change(screen.getByRole('combobox', { name: '영양정보 기준' }), { target: { value: '100ml' } });
  });
  await waitFor(() => expect(api.fetchCafeDrinks).toHaveBeenCalledWith(expect.objectContaining({ temperature: 'HOT', basis: '100ml' })));
  expect(new URLSearchParams(router.state.location.search).get('view')).toBe('nearby');
  expect(screen.getByRole('combobox', { name: '온도' })).toHaveValue('HOT');
  expect(screen.getByRole('combobox', { name: '영양정보 기준' })).toHaveValue('100ml');
});

it('joins equivalent temperatures before national pagination and retains the active ICE identity across pages and single-temp filtering', async () => {
  const base = fixture({ brandSlug: 'hollys', brandName: '할리스', menuName: '아메리카노', sizeLabel: 'Regular', volumeMl: 354, cupVolumeMl: 354, volumeSource: 'ROW', kcal: 12, sugarG: 0, caffeineMg: 114, caffeineStatus: 'DISCLOSED' });
  const hot = { ...base, drinkKey: 'a-hot', temperature: 'HOT', sourceUrl: 'https://example.com/hot' };
  const other = { ...base, drinkKey: 'm-other', brandSlug: 'other', brandName: '다른 카페', menuName: '다른 음료', temperature: 'HOT' };
  const ice = { ...base, drinkKey: 'z-ice', temperature: 'ICE', sourceUrl: 'https://example.com/ice' };
  const rows = [hot, other, ice];
  vi.mocked(api.fetchCafeDrinks).mockImplementation(async filters => {
    const content = filters.temperature ? rows.filter(row => row.temperature === filters.temperature) : rows;
    return { content, totalElements: content.length, page: 0, size: 200 };
  });
  setup('/cafe?q=아메리카노&size=1');
  await screen.findByRole('table');
  expect(screen.getByText('현재 조건의 레시피 2개')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'ICE' }));
  expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/z-ice?basis=serving');
  const pagination = screen.getByRole('navigation', { name: '브랜드 페이지' });
  fireEvent.click(within(pagination).getByRole('button', { name: '다음' }));
  expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/m-other?basis=serving');
  fireEvent.click(within(pagination).getByRole('button', { name: '이전' }));
  expect(screen.getByRole('button', { name: 'ICE' })).toHaveAttribute('aria-pressed', 'true');
  expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/z-ice?basis=serving');
  fireEvent.change(screen.getByRole('combobox', { name: '온도' }), { target: { value: 'ICE' } });
  await waitFor(() => expect(screen.getByText('현재 조건의 레시피 1개')).toBeInTheDocument());
  expect(screen.queryByRole('button', { name: 'HOT' })).not.toBeInTheDocument();
  expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/z-ice?basis=serving');
});

it('shows official named milk evidence before the empty exact-serving comparison for a tea alias', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  vi.mocked(api.fetchCafeCollection).mockResolvedValue([{ brandSlug: 'starbucks', finishedAt: '2026-12-07T00:00:00Z', menuStatus: 'ok', milkStatus: 'partial', changedRows: 0, publishedMilk: 0, options: [{ scope: 'product', availability: 'named-product-statement', options: ['soy', 'oat'], menuName: '제주 말차 라떼', checkedAt: '2026-12-07', sourcePublishedAt: '2026-01-28', sourceUrl: 'https://www.shinsegaegroupnewsroom.com/starbucks-tea-trend/' }] }]);
  setup('/cafe?q=녹차&milkOption=soy');
  const named = await screen.findByRole('group', { name: /(?:starbucks|스타벅스) 음료/ });
  expect(within(named).getByText('제주 말차 라떼')).toBeVisible();
  const counts = screen.getByText('온도·크기별 우유 변경 확인 레시피 0개 · 공식 메뉴 안내 1개');
  expect(counts.compareDocumentPosition(named) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(screen.queryByRole('heading', { name: '온도·크기별 비교 자료가 없습니다.' })).toBeNull();
  expect(screen.queryByText('조건에 맞는 음료가 없습니다.')).toBeNull();
});

it('groups alternative milk cards before national pagination while preserving global sorted order and fetch budget', async () => {
  const milkOptions = { status: 'verified' as const, options: ['oat'], sourceUrl: 'https://example.com/milk', checkedAt: '2026-12-07' };
  const rows = [
    fixture({ drinkKey: 'a-low', brandSlug: 'a', brandName: 'A', sugarG: 0, milkOptions }),
    fixture({ drinkKey: 'b-mid', brandSlug: 'b', brandName: 'B', sugarG: 1, milkOptions }),
    fixture({ drinkKey: 'a-high', brandSlug: 'a', brandName: 'A', sugarG: 20, milkOptions }),
  ];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: rows, totalElements: rows.length, page: 0, size: 200 });
  setup('/cafe?milkOption=oat&size=1&sort=sugar');
  const a = await screen.findByRole('region', { name: 'A 대체 우유 안내' });
  expect(within(a).getAllByRole('table').map(table => table.querySelector('a.cafe-compact-name')?.getAttribute('href'))).toEqual(['/cafe/drinks/a-low?basis=serving']);
  const recipeSelect = within(a).getByRole('combobox', { name: /레시피 선택/ }) as HTMLSelectElement;
  expect(recipeSelect.options).toHaveLength(2);
  fireEvent.change(recipeSelect, { target: { value: recipeSelect.options[1].value } });
  expect(within(a).getByRole('table').querySelector('a.cafe-compact-name')).toHaveAttribute('href', '/cafe/drinks/a-high?basis=serving');
  expect(screen.queryByRole('region', { name: 'B 대체 우유 안내' })).toBeNull();
  const calls = vi.mocked(api.fetchCafeDrinks).mock.calls.length;
  const navigation = screen.getByRole('navigation', { name: '브랜드 페이지' });
  fireEvent.click(within(navigation).getByRole('button', { name: '다음' }));
  const b = await screen.findByRole('region', { name: 'B 대체 우유 안내' });
  expect(screen.queryByRole('region', { name: 'A 대체 우유 안내' })).toBeNull();
  expect(within(b).queryByRole('img', { name: '당류 최저' })).toBeNull();
  expect(api.fetchCafeDrinks).toHaveBeenCalledTimes(calls);
});

it('groups keyword menus before brand pagination without milk evidence requests', async () => {
  const rows = [
    fixture({ drinkKey: 'keyword-a-low', brandSlug: 'a', brandName: 'A', menuName: '아메리카노', drinkName: '아메리카노', caffeineStatus: 'DISCLOSED', sugarG: 0 }),
    fixture({ drinkKey: 'keyword-b', brandSlug: 'b', brandName: 'B', menuName: '아메리카노', drinkName: '아메리카노', caffeineStatus: 'DISCLOSED', sugarG: 1 }),
    fixture({ drinkKey: 'keyword-a-large', brandSlug: 'a', brandName: 'A', menuName: '아메리카노', drinkName: '아메리카노', caffeineStatus: 'DISCLOSED', sizeLabel: 'L', volumeMl: 600, sugarG: 2 }),
    fixture({ drinkKey: 'keyword-a-decaf', brandSlug: 'a', brandName: 'A', menuName: '디카페인 아메리카노', drinkName: '아메리카노', sugarG: 3 }),
  ];
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: rows, totalElements: rows.length, page: 0, size: 200 });
  const router = setup('/cafe?q=아메리카노&size=1&sort=sugar&temperature=ICE');
  const a = await screen.findByRole('region', { name: 'A 검색 결과' });
  expect(within(a).getAllByRole('table')).toHaveLength(2);
  expect(within(a).getByText('음료 2개')).toBeVisible();
  const recipe = within(a).getByRole('combobox', { name: 'A 아메리카노 레시피 선택' }) as HTMLSelectElement;
  expect(recipe.options).toHaveLength(2);
  fireEvent.change(recipe, { target: { value: recipe.options[1].value } });
  expect(within(a).getAllByRole('table')[0].querySelector('a.cafe-compact-name')).toHaveAttribute('href', '/cafe/drinks/keyword-a-large?basis=serving');
  expect(screen.queryByRole('region', { name: 'B 검색 결과' })).toBeNull();
  expect(screen.queryByRole('heading', { name: '우유 변경 음료' })).toBeNull();
  expect(api.fetchCafeCollection).not.toHaveBeenCalled();
  expect(screen.queryByRole('navigation', { name: '빠른 비교 페이지' })).toBeNull();
  const calls = vi.mocked(api.fetchCafeDrinks).mock.calls.length;
  fireEvent.click(within(screen.getByRole('navigation', { name: '브랜드 페이지' })).getByRole('button', { name: '다음' }));
  const b = await screen.findByRole('region', { name: 'B 검색 결과' });
  expect(within(b).getAllByRole('table')).toHaveLength(1);
  expect(within(b).queryByRole('img', { name: '당류 최저' })).toBeNull();
  await waitFor(() => expect(new URLSearchParams(router.state.location.search).get('page')).toBe('1'));
  expect(new URLSearchParams(router.state.location.search).get('temperature')).toBe('ICE');
  expect(api.fetchCafeDrinks).toHaveBeenCalledTimes(calls);
  fireEvent.click(within(screen.getByRole('navigation', { name: '브랜드 페이지' })).getByRole('button', { name: '이전' }));
  const restored = await screen.findByRole('region', { name: 'A 검색 결과' });
  expect(within(restored).getAllByRole('table')[0].querySelector('a.cafe-compact-name')).toHaveAttribute('href', '/cafe/drinks/keyword-a-large?basis=serving');
});

it('explains why a withheld brand has no drinks instead of suggesting broader conditions', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200 });
  setup('/cafe?q=스타벅스');
  expect(await screen.findByRole('heading', { name: '스타벅스 음료 영양정보는 지금 볼 수 없습니다.' })).toBeVisible();
  expect(screen.queryByText('조건에 맞는 음료가 없습니다.')).toBeNull();
});

it('shows the survey date on a public-data card and leaves out labels that say nothing', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: [fixture({ notes: '자료 기준일 2022-06-24', sourceUrl: 'https://www.data.go.kr/data/15127578/openapi.do', checkedAt: '2026-12-27', matchType: 'EXACT', matchReason: 'EXACT_NAME' })],
    totalElements: 1, page: 0, size: 20,
  });
  setup('/cafe?q=바닐라라떼');
  expect(await screen.findByText('출처 · 자료 기준일 2022-06-24')).toBeInTheDocument();
  expect(screen.queryByText('출처 · 2026-12-27')).toBeNull();
  expect(screen.queryByText('대체 우유 변경 여부 미확인')).toBeNull();
  expect(screen.queryByText('이름 일치')).toBeNull();
});

it('keeps the milk section off a detail whose official source says nothing about milk', async () => {
  setup('/cafe/drinks/key');
  await screen.findByRole('heading', { name: '바닐라라떼' });
  expect(screen.queryByRole('heading', { name: '우유 선택' })).toBeNull();
  expect(screen.queryByText(/공식 확인 전입니다/)).toBeNull();
});

it('puts the trademark notice and policy links on the mobile home', () => {
  setup();
  expect(screen.getByText('상호와 로고는 각 권리자의 상표이며 브랜드와 제휴하지 않습니다.')).toBeInTheDocument();
  const policy = screen.getByRole('navigation', { name: '정책과 출처' });
  expect(within(policy).getByRole('link', { name: '개인정보처리방침' })).toHaveAttribute('href', '/privacy');
  expect(within(policy).getByRole('link', { name: '데이터 출처' })).toHaveAttribute('href', '/data-sources');
});

it('offers the near-identical names the search returned instead of the fixed three when nothing matched', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 200, suggestions: ['아메리카노'] });
  setup('/cafe?q=아메리카느');
  const similar = await screen.findByRole('navigation', { name: '비슷한 이름의 음료' });
  expect(within(similar).getAllByRole('button').map(button => button.textContent)).toEqual(['아메리카노']);
  expect(screen.queryByRole('navigation', { name: '다른 음료 추천' })).toBeNull();
});

it('says a menu states no temperature only while a temperature is chosen, and drops a size and temperature prefix repeated on the same card', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: [
      fixture({ drinkKey: 'plain', menuName: '딸기 스무디', drinkName: '딸기스무디', temperature: null, caffeineStatus: 'DISCLOSED' }),
      fixture({ drinkKey: 'prefixed', brandSlug: 'b', brandName: '이디야', menuName: '(L) ICED 딸기 스무디', drinkName: '딸기스무디', sizeLabel: 'L', caffeineStatus: 'DISCLOSED' }),
    ],
    totalElements: 2, page: 0, size: 20,
  });
  setup('/cafe?q=딸기&temperature=ICE');
  expect(await screen.findByText('온도 미표시 · R · 414ml')).toBeInTheDocument();
  expect(screen.getByText('ICE · L · 414ml')).toBeInTheDocument();
  expect(screen.queryByText('(L) ICED 딸기 스무디')).toBeNull();
});

it('leaves the temperature unsaid on a card when no temperature is chosen', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [fixture({ menuName: '딸기 스무디', temperature: null, caffeineStatus: 'DISCLOSED' })], totalElements: 1, page: 0, size: 20 });
  setup('/cafe?q=딸기');
  expect(await screen.findByText('R · 414ml')).toBeInTheDocument();
  expect(screen.queryByText('온도 미표시 · R · 414ml')).toBeNull();
});

it('links a drink comparison to other drink comparisons, closest names first', async () => {
  vi.mocked(api.fetchCafeSharedDrinkNames).mockResolvedValue([
    { drinkName: '카페라떼', brandCount: 32, rowCount: 127 }, { drinkName: '아메리카노', brandCount: 29, rowCount: 110 }, { drinkName: '꿀아메리카노', brandCount: 5, rowCount: 9 },
  ]);
  setup('/cafe/drink/아메리카노');
  const related = await screen.findByRole('navigation', { name: '다른 음료 비교' });
  expect(within(related).getAllByRole('link').map(link => [link.textContent, link.getAttribute('href')])).toEqual([
    ['꿀아메리카노', `/cafe/drink/${encodeURIComponent('꿀아메리카노')}`], ['카페라떼', `/cafe/drink/${encodeURIComponent('카페라떼')}`],
  ]);
  expect(api.fetchCafeSharedDrinkNames).toHaveBeenCalledWith(5);
});

it('titles a drink detail with its brand and menu while keeping it out of the index', async () => {
  setup('/cafe/drinks/key');
  await waitFor(() => expect(document.title).toBe('브랜드 바닐라라떼 카페인·당류·칼로리 | 1989v 랭킹'));
  expect(document.querySelector('meta[name="robots"]')?.getAttribute('content')).toContain('noindex');
});

it('names the cafe once above the list instead of on every card when a single cafe is chosen', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: [fixture({ drinkKey: 'one', menuName: '딸기 스무디', drinkName: '딸기스무디' }), fixture({ drinkKey: 'two', menuName: '말차 라떼', drinkName: '말차라떼' })],
    totalElements: 2, page: 0, size: 20,
  });
  setup('/cafe?brand=a');
  const table = await screen.findByRole('table', { name: /카페별 영양정보 비교/ });
  expect(screen.getByRole('heading', { level: 2, name: '브랜드' })).toBeVisible();
  expect(screen.getByText('음료 2개')).toBeInTheDocument();
  expect(within(table).queryByText('브랜드')).toBeNull();
  expect(within(table).getByText('딸기 스무디').tagName).toBe('STRONG');
  expect(screen.queryByText(/브랜드 · (딸기 스무디|말차 라떼)/)).toBeNull();
});

it('keeps the cafe name on each card when more than one cafe is chosen', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: [fixture({ drinkKey: 'one', menuName: '딸기 스무디' }), fixture({ drinkKey: 'two', brandSlug: 'b', brandName: '다른 카페', menuName: '말차 라떼' })],
    totalElements: 2, page: 0, size: 20,
  });
  setup('/cafe?brand=a&brand=b');
  const table = await screen.findByRole('table', { name: /카페별 영양정보 비교/ });
  expect(within(table).getByText('브랜드').tagName).toBe('STRONG');
  expect(within(table).getByText('다른 카페')).toBeInTheDocument();
  expect(screen.queryByRole('heading', { level: 2, name: '브랜드' })).toBeNull();
});

it('orders tied cafes by store count and follows the closeness rank the search returned', async () => {
  vi.mocked(api.fetchCafeBrands).mockResolvedValue([
    { brandSlug: 'angelinus', brandName: '엔제리너스', count: 1, sourceUrls: [], checkedAt: '2026-12-01', storeCount: 196 },
    { brandSlug: 'mega', brandName: '메가MGC커피', count: 1, sourceUrls: [], checkedAt: '2026-12-01', storeCount: 4292 },
    { brandSlug: 'starbucks', brandName: '스타벅스', count: 1, sourceUrls: [], checkedAt: '2026-12-01', storeCount: 2261 },
    { brandSlug: 'paik', brandName: '빽다방', count: 1, sourceUrls: [], checkedAt: '2026-12-01', storeCount: 9999 },
  ]);
  const americano = (brandSlug: string, brandName: string, patch: Partial<CafeDrink> = {}) =>
    fixture({ drinkKey: brandSlug, brandSlug, brandName, menuName: '아메리카노', drinkName: '아메리카노', sugarG: 0, caffeineStatus: 'DISCLOSED', matchType: 'EXACT', matchReason: 'EXACT_NAME', matchRank: 0, ...patch });
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: [
      americano('angelinus', '엔제리너스'), americano('mega', '메가MGC커피'),
      americano('starbucks', '스타벅스', { menuName: '카페 아메리카노', drinkName: '카페아메리카노', matchType: 'SIMILAR', matchReason: 'REGISTERED_ALIAS' }),
      americano('paik', '빽다방', { menuName: '롱블랙', drinkName: '롱블랙', matchType: 'SIMILAR', matchReason: 'REGISTERED_ALIAS', matchRank: 1 }),
    ],
    totalElements: 4, page: 0, size: 20,
  });
  setup('/cafe?q=아메리카노');
  await screen.findByRole('region', { name: '메가MGC커피 검색 결과' });
  await waitFor(() => expect(screen.getAllByRole('region', { name: / 검색 결과$/ }).map(section => section.getAttribute('aria-label'))).toEqual([
    '메가MGC커피 검색 결과', '스타벅스 검색 결과', '엔제리너스 검색 결과', '빽다방 검색 결과',
  ]));
});

it('shows the page out of the total on a single cafe list', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: Array.from({ length: 45 }, (_, index) => fixture({ drinkKey: `drink-${index}`, menuName: `음료 ${index}`, drinkName: `음료${index}`, sugarG: index })),
    totalElements: 45, page: 0, size: 20,
  });
  setup('/cafe?brand=a');
  const pager = await screen.findByRole('navigation', { name: '빠른 비교 페이지' });
  expect(within(pager).getByText('1 / 3')).toBeInTheDocument();
});

it('keeps a sugar value that contradicts the calories and a shared bottle out of the lowest and highest', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: [
      fixture({ drinkKey: 'doubt', menuName: '믹스커피', drinkName: '믹스커피', sugarG: 230, kcal: 228, caffeineStatus: 'DISCLOSED', sugarDoubtful: true }),
      fixture({ drinkKey: 'bottle', menuName: '콜드브루 원액', drinkName: '콜드브루원액', sugarG: 0, kcal: 51, caffeineMg: 937.6, caffeineStatus: 'DISCLOSED', multiServing: true }),
      fixture({ drinkKey: 'plain', menuName: '카페라떼', drinkName: '카페라떼', sugarG: 12, kcal: 150, caffeineMg: 100, caffeineStatus: 'DISCLOSED' }),
    ],
    totalElements: 3, page: 0, size: 20,
  });
  setup('/cafe?brand=a&sort=sugar&direction=desc');
  const table = await screen.findByRole('table', { name: /카페별 영양정보 비교/ });
  expect(within(table).getAllByRole('link').map(link => link.querySelector('strong')?.textContent)).toEqual(['카페라떼', '콜드브루 원액', '믹스커피']);
  expect(within(table).getByLabelText(/당류 확인 필요/)).toBeInTheDocument();
  expect(within(table).queryByText('230')).toBeNull();
  expect(within(table).getByText(/여러 잔 분량/)).toBeInTheDocument();
  expect(within(table).getByLabelText(/카페인 937.6mg/)).toBeInTheDocument();
  const summary = screen.getByRole('region', { name: '선택 레시피 영양 요약' });
  expect(within(summary).getByRole('heading', { level: 2, name: '영양정보 한눈에 보기' })).toBeVisible();
  expect(within(summary).getByRole('heading', { level: 3, name: '당류 확인 수치' })).toBeVisible();
  fireEvent.click(within(summary).getByRole('button', { name: '자세히' }));
  expect(within(summary).getAllByText('수치 확인 1 / 3개').length).toBe(1);
  expect(within(summary).getAllByText('수치 확인 2 / 3개').length).toBe(2);
});

it('explains on the detail why the sugar is not compared and shows the published values', async () => {
  vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture({ menuName: '믹스커피', drinkName: '믹스커피', sugarG: 230, kcal: 228, caffeineStatus: 'DISCLOSED', sugarDoubtful: true }));
  setup('/cafe/drinks/key');
  expect(await screen.findByText('공식 자료의 당류 230g은 칼로리 228kcal와 맞지 않아 비교에서 뺐습니다. 정확한 값은 공식 홈페이지에서 확인해 주세요.')).toBeInTheDocument();
});

it('links the home to the drinks most cafes share', async () => {
  vi.mocked(api.fetchCafeSharedDrinkNames).mockResolvedValue([
    { drinkName: '카페라떼', brandCount: 33, rowCount: 127 }, { drinkName: '아메리카노', brandCount: 32, rowCount: 128 },
  ]);
  setup();
  const drinks = await screen.findByRole('navigation', { name: '많이 비교하는 음료' });
  expect(within(drinks).getAllByRole('link').map(link => [link.textContent, link.getAttribute('href')])).toEqual([
    ['카페라떼', `/cafe/drink/${encodeURIComponent('카페라떼')}`], ['아메리카노', `/cafe/drink/${encodeURIComponent('아메리카노')}`],
  ]);
});

it('keeps the search help on the home only and labels a brand list with its real order', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [fixture({ drinkKey: 'one', menuName: '딸기 스무디', drinkName: '딸기스무디' })], totalElements: 1, page: 0, size: 20 });
  setup('/cafe?brand=a');
  await screen.findByRole('table', { name: /카페별 영양정보 비교/ });
  expect(screen.queryByText(/브랜드명으로도 검색할 수 있어요/)).toBeNull();
  expect(screen.getByRole('combobox', { name: '메뉴 검색' })).not.toHaveAccessibleDescription();
  expect(screen.getByRole('button', { name: '정렬: 당류 낮은 순' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: '정렬: 당류 낮은 순' }).closest('.cafe-result-toolbar')).toContainElement(screen.getByRole('combobox', { name: '우유 종류' }));
});

it('starts the list summary with the three values and remembers that it was opened', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [fixture({ drinkKey: 'one', menuName: '딸기 스무디', drinkName: '딸기스무디' }), fixture({ drinkKey: 'two', menuName: '말차 라떼', drinkName: '말차라떼', sugarG: 3 })], totalElements: 2, page: 0, size: 20 });
  setup('/cafe?brand=a');
  const summary = await screen.findByRole('region', { name: '선택 레시피 영양 요약' });
  expect(within(summary).getByRole('heading', { level: 3, name: '당류 최저' })).toBeVisible();
  expect(within(summary).getByText('3')).toBeVisible();
  expect(within(summary).queryByText(/수치 확인/)).toBeNull();
  expect(within(summary).queryByText(/조건에 맞는 음료 전체/)).toBeNull();
  const toggle = within(summary).getByRole('button', { name: '자세히' });
  expect(toggle).toHaveAttribute('aria-expanded', 'false');
  fireEvent.click(toggle);
  expect(within(summary).getByText(/조건에 맞는 음료 전체 · 1회 제공량 기준/)).toBeVisible();
  expect(within(summary).getAllByText('수치 확인 2 / 2개').length).toBe(3);
  expect(sessionStorage.getItem('cafe:summary-open')).toBe('true');
  fireEvent.click(within(summary).getByRole('button', { name: '접기' }));
  expect(within(summary).queryByText(/수치 확인/)).toBeNull();
});

it('lets each condition be left unlimited and only searches once one is chosen', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 987, page: 0, size: 1 });
  setup('/cafe/filter');
  expect(screen.getAllByRole('button', { name: '제한 없음' }).map(button => button.getAttribute('aria-pressed'))).toEqual(['true', 'true', 'true']);
  expect(screen.getByRole('button', { name: '조건을 골라 주세요' })).toBeDisabled();
  fireEvent.click(screen.getByRole('button', { name: '10g 이하' }));
  expect(await screen.findByRole('button', { name: '조건에 맞는 음료 찾기 (987개)' })).toBeEnabled();
  expect(vi.mocked(api.fetchCafeDrinks).mock.calls.at(-1)![0]).toMatchObject({ maxSugar: 10 });
  expect(vi.mocked(api.fetchCafeDrinks).mock.calls.at(-1)![0].maxCaffeine).toBeUndefined();
  expect(vi.mocked(api.fetchCafeDrinks).mock.calls.at(-1)![0].maxKcal).toBeUndefined();
  fireEvent.click(screen.getAllByRole('button', { name: '제한 없음' })[0]);
  expect(screen.getByRole('button', { name: '조건을 골라 주세요' })).toBeDisabled();
});

it('opens the detail nutrition by default and offers lower-sugar drinks of the same cafe and kind', async () => {
  vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture({ drinkKey: 'key', menuName: '바닐라라떼', drinkName: '바닐라라떼', drinkGroup: '바닐라라떼', sugarG: 30, cupVolumeMl: 500, volumeMl: 500, volumeSource: 'ROW', temperature: 'ICE', sodiumMg: 120 }));
  const other = (drinkKey: string, patch: Partial<CafeDrink>) => fixture({ drinkKey, drinkGroup: '바닐라라떼', cupVolumeMl: 500, volumeMl: 500, volumeSource: 'ROW', temperature: 'ICE', ...patch });
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({
    content: [
      other('tiny', { menuName: '바닐라 샷', drinkName: '바닐라샷', sugarG: 2, cupVolumeMl: 100, volumeMl: 100 }),
      other('doubt', { menuName: '수상한 라떼', drinkName: '수상한라떼', sugarG: 1, sugarDoubtful: true }),
      other('same', { menuName: '바닐라라떼', drinkName: '바닐라라떼', sugarG: 10, sizeLabel: 'S' }),
      other('hot', { menuName: '따뜻한 바닐라', drinkName: '따뜻한바닐라', sugarG: 5, temperature: 'HOT' }),
      other('regular', { menuName: '일반 라떼', drinkName: '일반라떼', sugarG: 3, caffeineStatus: 'DISCLOSED' }),
      other('light', { menuName: '라이트 바닐라라떼', drinkName: '라이트바닐라라떼', sugarG: 12 }),
      other('oat', { menuName: '오트 바닐라라떼', drinkName: '오트바닐라라떼', sugarG: 18 }),
      other('sweet', { menuName: '더블 바닐라라떼', drinkName: '더블바닐라라떼', sugarG: 45 }),
    ],
    totalElements: 8, page: 0, size: 200,
  });
  setup('/cafe/drinks/key');
  const lower = await screen.findByRole('region', { name: '당류가 더 낮은 브랜드 음료' });
  expect(within(lower).getAllByRole('link').map(link => [link.querySelector('span')?.firstChild?.textContent, link.querySelector('strong')?.textContent, link.getAttribute('href')])).toEqual([
    ['라이트 바닐라라떼', '당류 12g', '/cafe/drinks/light?basis=serving'], ['오트 바닐라라떼', '당류 18g', '/cafe/drinks/oat?basis=serving'],
  ]);
  expect(vi.mocked(api.fetchCafeDrinks).mock.calls.at(-1)![0]).toMatchObject({ brand: ['a'], group: ['라떼', '바닐라라떼', '카라멜마끼아또', '카페모카', '카푸치노'], sort: 'sugar', direction: 'asc' });
  expect(within(lower).getByText('같은 종류(커피 라떼)에서 1회 제공량 기준으로 골랐습니다.')).toBeVisible();
  expect(screen.getByText('나트륨')).toBeVisible();
});

it('shows a way back to the top only after a long scroll down a result list', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [fixture({ drinkKey: 'one', menuName: '딸기 스무디', drinkName: '딸기스무디' })], totalElements: 1, page: 0, size: 20 });
  const scrollTo = vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
  setup('/cafe?brand=a');
  await screen.findByRole('table', { name: /카페별 영양정보 비교/ });
  expect(screen.queryByRole('button', { name: '맨 위로' })).toBeNull();
  Object.defineProperty(window, 'scrollY', { configurable: true, value: window.innerHeight * 2 });
  fireEvent.scroll(window);
  fireEvent.click(await screen.findByRole('button', { name: '맨 위로' }));
  expect(scrollTo).toHaveBeenCalledWith({ top: 0 });
  Object.defineProperty(window, 'scrollY', { configurable: true, value: 0 });
  scrollTo.mockRestore();
});

it('opens a brand address as that cafe list with its own title, canonical and index rule', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [fixture({ drinkKey: 'one', menuName: '딸기 스무디', drinkName: '딸기스무디' })], totalElements: 1, page: 0, size: 20 });
  const router = setup('/cafe/brand/a');
  await waitFor(() => expect(router.state.location.pathname).toBe('/cafe'));
  expect(new URLSearchParams(router.state.location.search).getAll('brand')).toEqual(['a']);
  await waitFor(() => expect(document.title).toBe('브랜드 음료 칼로리·카페인·당류 | 1989v 랭킹'));
  expect(document.head.querySelector('link[rel="canonical"]')).toHaveAttribute('href', 'https://rank.1989v.com/cafe/brand/a');
  expect(document.head.querySelector('meta[name="robots"]')).toBeNull();
  expect(await screen.findByRole('heading', { level: 1, name: /브랜드 음료 비교/ })).toBeVisible();
  await act(async () => router.navigate(`/cafe${router.state.location.search}&temperature=HOT`));
  await waitFor(() => expect(document.head.querySelector('meta[name="robots"]')).toHaveAttribute('content', 'noindex, follow'));
});

it('keeps a brand address that is not in the brand list out of the index', async () => {
  vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 20 });
  setup('/cafe/brand/unknown-cafe');
  await waitFor(() => expect(document.head.querySelector('meta[name="robots"]')).toHaveAttribute('content', 'noindex, follow'));
  expect(document.title).toBe('조건별 음료 비교 · 카페 음료 성분 비교 | 1989v 랭킹');
});

it('puts the screen heading first in the tab title on screens that are kept out of the index', async () => {
  const router = setup('/cafe?q=초콜릿');
  await waitFor(() => expect(document.title).toBe('초콜릿 비교 · 카페 음료 성분 비교 | 1989v 랭킹'));
  for (const [path, heading] of [['/cafe?view=saved', '찜한 음료'], ['/cafe?view=my', '마이'], ['/cafe/filter', '조건으로 찾기'], ['/cafe?view=nearby&q=라떼', '내 주변 카페']]) {
    await act(async () => router.navigate(path));
    expect(await screen.findByRole('heading', { level: 1, name: heading })).toBeInTheDocument();
    await waitFor(() => expect(document.title).toBe(`${heading} · 카페 음료 성분 비교 | 1989v 랭킹`));
  }
  await act(async () => router.navigate('/cafe'));
  await waitFor(() => expect(document.title).toBe('카페 음료 성분 비교 · 커피 카페인·당류·칼로리 | 1989v 랭킹'));
});

it('lets a keyboard user go past the desktop menu straight to the content, and shows no such link without that menu', async () => {
  setup('/cafe');
  expect(screen.queryByRole('link', { name: '본문 바로가기' })).not.toBeInTheDocument();
  cleanup();
  vi.stubGlobal('matchMedia', () => ({ matches: true, addEventListener() {}, removeEventListener() {} }));
  try {
    setup('/cafe');
    const skip = screen.getByRole('link', { name: '본문 바로가기' });
    expect(skip.compareDocumentPosition(screen.getAllByRole('navigation')[0]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    fireEvent.click(skip);
    expect(document.activeElement).toBe(screen.getByRole('main'));
  } finally { vi.unstubAllGlobals(); }
});

it('places the milk choice under the nearby heading', async () => {
  setup('/cafe?view=nearby&q=라떼');
  const heading = screen.getByRole('heading', { level: 1, name: '내 주변 카페' });
  expect(heading.compareDocumentPosition(screen.getByRole('combobox', { name: '우유 종류' })) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(screen.getAllByRole('combobox', { name: '우유 종류' })).toHaveLength(1);
});

it('links the detail brand row and the home brand list to the brand page', async () => {
  setup('/cafe/drinks/key');
  expect(await screen.findByRole('link', { name: '브랜드 음료 전체' })).toHaveAttribute('href', '/cafe/brand/a');
});


it('keeps a typed search as one history entry when Enter confirms it', async () => {
  const router = setup('/cafe');
  const input = screen.getByRole('combobox', { name: '메뉴 검색' });
  fireEvent.focus(input);
  fireEvent.change(input, { target: { value: '라떼' } });
  await waitFor(() => expect(new URLSearchParams(router.state.location.search).get('q')).toBe('라떼'));
  fireEvent.submit(input.closest('form')!);
  act(() => { void router.navigate(-1); });
  await waitFor(() => expect(router.state.location.search).toBe(''));
});

it('searches for the suggested drink itself when a suggestion is picked', async () => {
  vi.mocked(api.fetchCafeDrinkNames).mockResolvedValue([{ drinkName: '바닐라라떼', brandCount: 16, rowCount: 16 }]);
  const router = setup('/cafe');
  const input = screen.getByRole('combobox', { name: '메뉴 검색' });
  fireEvent.focus(input);
  fireEvent.change(input, { target: { value: '바닐' } });
  fireEvent.click(await screen.findByRole('option', { name: '바닐라라떼' }));
  await waitFor(() => {
    const query = new URLSearchParams(router.state.location.search);
    expect(query.get('q')).toBe('바닐라라떼');
    expect(query.get('drinkName')).toBe('바닐라라떼');
  });
  expect(screen.getByRole('combobox', { name: '메뉴 검색' })).toHaveValue('바닐라라떼');
});

it('marks drink comparison as the current place in the cafe menu on a result list', async () => {
  setup('/cafe?q=라떼');
  const menu = screen.getByLabelText('카페 메뉴');
  expect(within(menu).getByRole('link', { name: '음료 비교', hidden: true })).toHaveAttribute('aria-current', 'page');
  expect(within(menu).getByRole('link', { name: '홈', hidden: true })).not.toHaveAttribute('aria-current');
});

it('says why 100ml values are missing when the official data has no cup volume', async () => {
  vi.mocked(api.fetchCafeDrink).mockResolvedValue(fixture({ cupVolumeMl: null, volumeMl: null, volumeSource: undefined, servingBasis: '355g' }));
  setup('/cafe/drinks/key?basis=100ml');
  await screen.findByRole('heading', { name: '바닐라라떼' });
  expect(screen.getAllByText('산출 불가').length).toBeGreaterThan(0);
  expect(screen.getByText(/컵 용량\(ml\)이 없어 100ml 기준 수치를 계산하지 못했습니다/)).toBeInTheDocument();
});

it('names the detail back button after where it goes when the drink was opened directly', async () => {
  const router = setup('/cafe/drinks/key');
  await screen.findByRole('heading', { name: '바닐라라떼' });
  expect(screen.queryByRole('button', { name: '비교로 돌아가기' })).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: '카페 홈으로' }));
  await waitFor(() => expect(router.state.location.pathname + router.state.location.search).toBe('/cafe'));
});

describe('visit records after the visitor has pressed something', () => {
  beforeEach(() => { resetTrackerForTest(); resetCafeTrackingForTest(true); });
  afterEach(() => { resetTrackerForTest(); resetCafeTrackingForTest(); });
  const opened = () => pendingForTest().filter(event => event.action === 'IMPRESSION').map(event => [event.entityId, event.screenRef]);

  it('records each screen once with the drink or brand it shows, not the address it passed through and never the search text', async () => {
    const router = setup('/cafe?q=초콜릿');
    await waitFor(() => expect(opened()).toEqual([['cafe-results', '']]));
    await act(async () => router.navigate('/cafe?q=초콜릿라떼&temperature=HOT'));
    await act(async () => router.navigate('/cafe/drinks/key'));
    await waitFor(() => expect(opened()).toEqual([['cafe-results', ''], ['cafe-detail', 'key']]));
    await act(async () => router.navigate('/cafe/brand/a'));
    await waitFor(() => expect(opened().at(-1)).toEqual(['cafe-results', 'a']));
    await act(async () => router.navigate('/cafe?view=nearby&q=라떼'));
    await waitFor(() => expect(opened().at(-1)).toEqual(['cafe-nearby', '']));
    await act(async () => router.navigate('/cafe'));
    await waitFor(() => expect(opened().at(-1)).toEqual(['cafe-home', '']));
    expect(opened().map(([screenId]) => screenId)).toEqual(['cafe-results', 'cafe-detail', 'cafe-results', 'cafe-nearby', 'cafe-home']);
    expect(JSON.stringify(pendingForTest())).not.toMatch(/초콜릿|라떼|HOT/);
  });

  it('leaves out a brand that is not in the brand list', async () => {
    vi.mocked(api.fetchCafeDrinks).mockResolvedValue({ content: [], totalElements: 0, page: 0, size: 20 });
    setup('/cafe/brand/unknown-cafe');
    await waitFor(() => expect(opened()).toEqual([['cafe-results', '']]));
  });

  it('records a confirmed search by how many results it had, and a favorite without the drink', async () => {
    setup('/cafe');
    const input = screen.getByRole('combobox', { name: '메뉴 검색' });
    fireEvent.focus(input);
    fireEvent.change(input, { target: { value: '라떼' } });
    fireEvent.submit(input.closest('form')!);
    await waitFor(() => expect(pendingForTest().filter(event => event.action === 'SEARCH')).toMatchObject([{ entityId: 'cafe-search', screenType: 'CAFE_RESULTS', payload: { results: '1', empty: 'false' } }]));
    // 찜 목록은 테스트 사이에 남는다. 이미 찜해 둔 상태면 먼저 푼다 — 푸는 것은 남기지 않는다.
    const heart = await screen.findByRole('button', { name: /^브랜드 바닐라라떼 찜/ });
    if (heart.getAttribute('aria-pressed') === 'true') fireEvent.click(heart);
    expect(pendingForTest().filter(event => event.action === 'CLICK')).toEqual([]);
    fireEvent.click(screen.getByRole('button', { name: '브랜드 바닐라라떼 찜' }));
    const pressed = pendingForTest().filter(event => event.action === 'CLICK');
    expect(pressed).toMatchObject([{ entityType: 'PAGE', entityId: 'cafe-favorite', screenType: 'CAFE_RESULTS' }]);
    expect(JSON.stringify(pendingForTest())).not.toMatch(/라떼|"key"/);
    fireEvent.click(screen.getByRole('button', { name: '브랜드 바닐라라떼 찜 해제' }));
    expect(pendingForTest().filter(event => event.action === 'CLICK')).toHaveLength(1);
  });

  it('holds everything back while the visitor has not pressed anything', async () => {
    resetCafeTrackingForTest();
    setup('/cafe/drinks/key');
    await screen.findByRole('heading', { name: '바닐라라떼' });
    fireEvent.click(screen.getByRole('button', { name: '카페 홈으로' }));
    expect(pendingForTest()).toEqual([]);
  });
});
