import { useCallback, useLayoutEffect, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Link, useLocation, useSearchParams, type NavigateOptions } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  fetchCafeDrinks,
  fetchCafeDrinkNames,
  fetchCafeShortcuts,
  fetchCafeBrands,
} from "../../api/rankingApi";
import type { CafeDrink, CafeFilters } from "../../api/rankingApi";
import CafeNearby from "./CafeNearby";
import CafeNearbyToggle from "./CafeNearbyToggle";
import { cafeTemperatureCards, type CafeTemperatureControl } from "./cafeTemperatureCards";
import { cafeMenuGroups } from "./cafeView";
import CafeCompactRows from "./CafeCompactRows";
import CafeMilkBrandResults from "./CafeMilkBrandResults";
import CafeKeywordBrandResults from "./CafeKeywordBrandResults";
import CafeNativeMilkResults from "./CafeNativeMilkResults";
import CafeMilkNavigation from "./CafeMilkNavigation";
import { CafeIcon, CafeCup } from "./CafeArt";
import { useCafeDesktop } from "./useCafeDesktop";
import { useCafeSavedSearches } from "./cafeSavedSearches";
import { saveNearbyOptIn } from "./cafeNearbyPreferences";
import { readCafeFilters, writeCafeFilters } from "./cafeUrl";
import { trackCafeSearch } from "./cafeTracking";
import {
  compareCafeRows,
  cafePriorities,
  loadCafeCatalogue,
} from "./cafeComparison";
import CafePopover from "./CafePopover";
import CafeSheet from "./CafeSheet";
import CafeSortControls from "./CafeSortControls";
import {
  ArrowLeft,
  ArrowUp,
  MapPin,
  ChevronRight,
  ChevronDown,
  Heart,
} from "lucide-react";
import CafeHomeCuration from "./CafeHomeCuration";
import { cafeBrandPath } from "../../seo/copy.mjs";
import CafeRelatedDrinks from "./CafeRelatedDrinks";
import { cafeSearchMatchLabel } from "./cafeSearchMatch";
import { matchesCafeMilkFilter, cafeMilkEmptyMessage } from "./cafeMilkOptions";
import CafeMilkFilter from "./CafeMilkFilter";
import { surveyOnlyCoverage, withheldCafeBrand } from "./cafeWithheldBrands";
import "./CafeCompareSelection.css";
import {
  cafeShortcutFallback,
  resolveCafeShortcut,
  countCommittedCafeShortcut,
  millisecondsUntilNextCafeDay,
} from "./cafeShortcuts";
import { cafeResultPositions } from "./cafeComparison";

// Private coordinates never enter URLs, persistent storage, or this detail-return state.
let detailReturn:
  { context: string; choices: Record<string, string>; temperatures?: Record<string, string> } | undefined;

/** One URL-backed catalogue search; nearby replaces only the result presentation. */
export default function CafeQuickCompare({
  nearbyEnabled,
  onNearbyOpen,
}: {
  nearbyEnabled: boolean;
  onNearbyOpen?: () => void;
}) {
  const desktop = useCafeDesktop();
  const HomeHeading = desktop ? "h1" : "h2";
  const [params, setRouteParams] = useSearchParams();
  const latestParams = useRef(params);
  useLayoutEffect(() => { latestParams.current = params; }, [params]);
  // Router search-param updaters close over the rendered URL. Record each intended
  // URL synchronously so rapid independent controls compose before that render commits.
  const setParams = useCallback((next: URLSearchParams, options?: NavigateOptions) => {
    latestParams.current = next;
    setRouteParams(next, options);
  }, [setRouteParams]);
  const [comparisonFiltersOpen, setComparisonFiltersOpen] = useState(false);
  const location = useLocation();
  const identity = location.pathname + location.search;
  const filters = useMemo(() => readCafeFilters(params), [params]);
  const scope = params.get("view") === "nearby";
  const [requestedLocation, setRequestedLocation] = useState(
    params.get("view") === "nearby",
  );
  const searchInput = useRef<HTMLInputElement>(null);
  const savedSearches = useCafeSavedSearches();
  const savedHref = `/cafe?${writeCafeFilters(filters)}`;
  const searchIsSaved = savedSearches.saved.some(
    (item) => item.href === savedHref,
  );
  const [text, setText] = useState(filters.q ?? "");
  const [previousQuery, setPreviousQuery] = useState(filters.q);
  // Restore URL/back-navigation text before committing a render, while keeping
  // an in-progress draft when the URL query itself has not changed.
  if (previousQuery !== filters.q) { setPreviousQuery(filters.q); setText(filters.q ?? ""); }
  const [nameQuery, setNameQuery] = useState(filters.q ?? "");
  const composing = useRef(false);
  const typingHistory = useRef({ editing: false, pushed: false });
  const resultsRef = useRef<HTMLElement>(null);
  const scrollSelection = useRef<string | null>(null);
  const [searchFocused, setSearchFocused] = useState(false);
  const [activeSuggestion, setActiveSuggestion] = useState(-1);
  const [ime, setIme] = useState(false);
  const context = JSON.stringify({
    ...filters,
    page: 0,
    sort: undefined,
    priorities: undefined,
    nearbySort: undefined,
    basis: undefined,
    direction: undefined,
  });
  const [choiceState, setChoices] = useState(() =>
    detailReturn?.context === context
      ? detailReturn
      : { context, choices: {} as Record<string, string> },
  );
  const choices = useMemo(
    () => (choiceState.context === context ? choiceState.choices : {}),
    [choiceState, context],
  );
  const [temperatureChoices, setTemperatureChoices] = useState<Record<string, string>>(() => detailReturn?.context === context ? detailReturn.temperatures ?? {} : {});
  const temperatureControl: CafeTemperatureControl = { selected: temperatureChoices, select: (key, drinkKey) => setTemperatureChoices(previous => ({ ...previous, [key]: drinkKey })) };
  const filterParams = (next: CafeFilters) => {
    const current = latestParams.current;
    const value = writeCafeFilters(next);
    if (current.get("recipe") && next.q === readCafeFilters(current).q)
      value.set("recipe", current.get("recipe")!);
    if (current.get("view")) value.set("view", current.get("view") === "home" ? "compare" : current.get("view")!);
    return value;
  };
  const sortedQuery = (query: URLSearchParams) => { const copy = new URLSearchParams(query); copy.sort(); return copy.toString(); };
  const update = (patch: Partial<CafeFilters>, replace = false) => {
    const current = readCafeFilters(latestParams.current);
    const next = filterParams({ ...current, ...patch, page: 0 });
    // 같은 조건을 다시 확정하면 뒤로 가기에 같은 화면이 한 번 더 쌓이지 않도록 지금 이력을 바꿔 쓴다.
    setParams(next, { replace: replace || sortedQuery(next) === sortedQuery(filterParams(current)) });
  };
  const latest = useRef({ setParams });
  useLayoutEffect(() => { latest.current = { setParams }; }, [setParams]);
  useEffect(() => {
    if (ime) return;
    const timer = setTimeout(() => {
      const q = text.trim();
      setNameQuery(q);
      const current = latestParams.current;
      const currentFilters = readCafeFilters(current);
      if (q !== (currentFilters.q ?? "")) {
        const next = writeCafeFilters({
          ...currentFilters,
          q: q || undefined,
          drinkName: undefined,
          page: 0,
        });
        if (current.get("view")) next.set("view", current.get("view") === "home" ? "compare" : current.get("view")!);
        latest.current.setParams(next, {
          replace: typingHistory.current.pushed,
        });
      }
      if (q !== (currentFilters.q ?? ""))
        typingHistory.current.pushed = true;
    }, 250);
    return () => clearTimeout(timer);
  }, [text, ime]);
  const brands = useQuery({ queryKey: ["cafe", "brands"], queryFn: fetchCafeBrands, staleTime: 300000 });
  const brandSuggestions = searchFocused && !ime && text.trim() ? (brands.data ?? []).filter(brand => brand.brandName.toLowerCase().includes(text.trim().toLowerCase()) || brand.brandSlug.includes(text.trim().toLowerCase())).slice(0, 4) : [];
  const chooseBrand = (slug: string) => { setSearchFocused(false); setText(""); setNameQuery(""); update({ q: undefined, drinkName: undefined, brand: [slug], match: "all", includeRelated: false }); };
  const shortcuts = useQuery({
    queryKey: ["cafe", "shortcuts"],
    queryFn: fetchCafeShortcuts,
    staleTime: 60000,
    retry: false,
    refetchInterval: () => millisecondsUntilNextCafeDay(),
  });
  const shortcutEntries = shortcuts.data?.entries ?? cafeShortcutFallback;
  const [commit, setCommit] = useState<{
    query: string;
    action: "SEARCH" | "SHORTCUT";
  } | null>(null);
  const countedCommit = useRef<typeof commit>(null);
  const trackedCommit = useRef<typeof commit>(null);
  const names = useQuery({
    queryKey: ["cafe", "names", nameQuery],
    queryFn: () => fetchCafeDrinkNames(nameQuery),
    staleTime: 300000,
    enabled: !ime,
  });
  const hasCriteria = !!(
    filters.sort || filters.priorities?.some(value => !value.startsWith("distance:")) ||
    filters.q ||
    filters.group ||
    filters.brand?.length ||
    filters.temperature ||
    filters.caffeine ||
    filters.caffeineStatus?.length ||
    filters.maxSugar !== undefined ||
    filters.maxCaffeine !== undefined ||
    filters.maxKcal !== undefined ||
    filters.sizeLabel ||
    filters.verifiedAlternativeMilk || filters.milkOption
  );
  // Complete brand groups are needed before applying local serving choices and global sorting/paging.
  const catalogueFilters = useMemo(() => {
    const request = {
      ...filters,
      match:
        filters.match === "related" ? ("related" as const) : ("all" as const),
      page: 0,
      size: 200,
      grouped: true,
    };
    delete request.priorities;
    delete request.nearbySort;
    // Sort-only home browsing shares one complete catalogue; each metric is sorted locally.
    const unfiltered = !filters.q && !filters.drinkName && !filters.group && !filters.brand?.length && !filters.temperature && !filters.caffeine && !filters.caffeineStatus?.length && filters.maxSugar === undefined && filters.maxCaffeine === undefined && filters.maxKcal === undefined && !filters.sizeLabel && !filters.verifiedAlternativeMilk && !filters.milkOption;
    if (unfiltered) { delete request.sort; delete request.direction; delete request.basis; }
    return request;
  }, [filters]);
  const catalogue = useQuery({
    queryKey: ["cafe", "canonical-search", catalogueFilters],
    queryFn: () => loadCafeCatalogue(catalogueFilters, fetchCafeDrinks),
    enabled: hasCriteria,
    staleTime: 300000,
  });
  const baseCandidates = useMemo(
    () =>
      catalogue.data?.brandGroups
        ?.map((brand) => ({
          brandSlug: brand.brandSlug,
          brandName: brand.brandName,
          variants: brand.menus.flatMap((menu) => menu.variants),
          menus: brand.menus,
          representative: brand.menus[0]?.representative,
        }))
        .filter(
          (brand): brand is typeof brand & { representative: CafeDrink } =>
            !!brand.representative,
        ) ??
      catalogue.data?.content.map((drink) => ({
        brandSlug: drink.brandSlug,
        brandName: drink.brandName,
        variants: [drink],
        menus: [{ representative: drink, variants: [drink] }],
        representative: drink,
      })) ??
      [],
    [catalogue.data],
  );
  const candidates = useMemo(() => {
    const matchesScope = (drink: CafeDrink) =>
      matchesCafeMilkFilter(drink, filters) && (filters.match === "exact"
        ? drink.matchType === "EXACT"
        : filters.match === "similar"
          ? drink.matchType === "SIMILAR"
          : filters.match === "related" ? drink.matchType === "RELATED" : true);
    return baseCandidates.flatMap((brand) => {
      const menus = brand.menus
        .map((menu) => ({
          ...menu,
          variants: menu.variants.filter(matchesScope),
        }))
        .filter((menu) => menu.variants.length)
        .map((menu) => ({
          ...menu,
          representative:
            menu.variants.find(
              (drink) => drink.drinkKey === menu.representative.drinkKey,
            ) ?? menu.variants[0],
        }));
      const variants = menus.flatMap((menu) => menu.variants);
      return variants.length
        ? [
            {
              ...brand,
              menus,
              variants,
              representative:
                variants.find(
                  (drink) => drink.drinkKey === brand.representative.drinkKey,
                ) ?? variants[0],
            },
          ]
        : [];
    });
  }, [baseCandidates, filters]);
  const selection = useMemo(
    () =>
      Object.fromEntries(
        candidates.map((brand) => [
          brand.brandSlug,
          (
            brand.variants.find(
              (drink) => drink.drinkKey === choices[brand.brandSlug],
            ) ??
            brand.variants.find(
              (drink) => drink.drinkKey === params.get("recipe"),
            ) ??
            brand.representative
          ).drinkKey,
        ]),
      ),
    [candidates, choices, params],
  );
  const sort =
    filters.sort === "sugarPer100ml" ? "sugar" : (filters.sort ?? "sugar");
  const basis = filters.basis ?? "serving";
  const priorities = useMemo(() => cafePriorities(filters), [filters]);
  const storeCounts = useMemo(() => new Map((brands.data ?? []).map(brand => [brand.brandSlug, brand.storeCount ?? 0])), [brands.data]);
  const allRows = useMemo(() => {
    const rows = [...new Map(candidates.flatMap(brand => brand.variants).map(drink => [drink.drinkKey, drink])).values()];
    const matchOrder = { EXACT: 0, SIMILAR: 1, RELATED: 2 };
    const matchTier = (row: CafeDrink) => row.matchRank ?? (row.matchType ? matchOrder[row.matchType] : 3);
    const relevanceFirst = !filters.sort && !filters.priorities?.length;
    return rows.sort((a, b) => {
      const tier = relevanceFirst ? matchTier(a) - matchTier(b) : 0;
      return tier || compareCafeRows(a, b, basis, priorities, storeCounts);
    });
  }, [
    candidates,
    basis,
    priorities,
    storeCounts,
    filters.sort,
    filters.priorities,
  ]);
  const milkGrouped = !!(filters.verifiedAlternativeMilk || filters.milkOption);
  const keywordGrouped = !scope && !!filters.q?.trim() && !milkGrouped;
  const brandGrouped = milkGrouped || keywordGrouped;
  const ResultRows = milkGrouped ? CafeMilkBrandResults : keywordGrouped ? CafeKeywordBrandResults : CafeCompactRows;
  const size = filters.size ?? 20;
  const onlyBrand = !brandGrouped && filters.brand?.length === 1 ? filters.brand[0] : undefined;
  const onlyBrandName = onlyBrand && (brands.data?.find(brand => brand.brandSlug === onlyBrand)?.brandName ?? allRows.find(row => row.brandSlug === onlyBrand)?.brandName);
  const temperatureCards = useMemo(() => cafeTemperatureCards(allRows), [allRows]);
  const visibleRows = useMemo(() => temperatureCards.map(card => card.representative), [temperatureCards]);
  // 검색어 없이 나오는 목록도 같은 음료를 한 카드로 묶고, 쪽은 음료 수로 나눈다.
  const menuGroups = useMemo(() => cafeMenuGroups(visibleRows), [visibleRows]);
  const page = Math.min(filters.page ?? 0, Math.max(0, Math.ceil(menuGroups.length / size) - 1));
  const matchRows = useMemo(() => [...new Map(baseCandidates.flatMap(brand => brand.variants).filter(row => matchesCafeMilkFilter(row, filters)).map(row => [row.drinkKey, row])).values()], [baseCandidates, filters]);
  const matchCounts = useMemo(() => ({
    all: cafeTemperatureCards(matchRows).length,
    exact: cafeTemperatureCards(matchRows.filter(row => row.matchType === "EXACT")).length,
    similar: cafeTemperatureCards(matchRows.filter(row => row.matchType === "SIMILAR")).length,
  }), [matchRows]);
  const brandQuery = !!filters.q?.trim() && (brands.data ?? []).some(brand => [brand.brandName, brand.brandSlug].some(name => name.toLowerCase() === filters.q!.trim().toLowerCase()));
  const withheldBrand = withheldCafeBrand(filters.q, filters.brand, brands.data);
  const surveyNote = surveyOnlyCoverage(filters.q, filters.brand, brands.data, allRows);
  const brandSearch = brandQuery || (!!filters.brand?.length && !filters.q && !filters.drinkName);
  useEffect(() => {
    if (brandSearch && filters.match && filters.match !== 'all') {
      const next = new URLSearchParams(latestParams.current);
      next.set('match', 'all');
      setParams(next, { replace: true });
    }
  }, [brandSearch, filters.match, setParams]);
  const activeMatch = (filters.match ?? 'all') !== 'all';
  const searching = !!(filters.q?.trim() || filters.drinkName?.trim());
  // 이름 말고 다른 조건이 걸려 있는지. 결과가 없는 화면의 문구와 조건 초기화 버튼이 이 값으로 갈린다.
  const narrowed = !!(filters.brand?.length || filters.group || filters.temperature || filters.caffeine || filters.caffeineStatus?.length || filters.maxSugar !== undefined || filters.maxCaffeine !== undefined || filters.maxKcal !== undefined || filters.sizeLabel || activeMatch || filters.verifiedAlternativeMilk || filters.milkOption);
  const nameOnly = !!filters.q?.trim() && !narrowed;
  const noResults = catalogue.isSuccess && !visibleRows.length && !milkGrouped;
  const showMatchControls = !brandSearch && !(noResults && !activeMatch) && (!milkGrouped || activeMatch || searching);
  const pageRows = menuGroups.slice(page * size, (page + 1) * size).flat();
  // Recipe pagination is URL-backed; it must not change the nearby branch request.
  const nearbyFilterKey = JSON.stringify({ ...filters, page: 0 });
  const nearbyFilters = useMemo(() => JSON.parse(nearbyFilterKey) as CafeFilters, [nearbyFilterKey]);
  useEffect(() => {
    if (!catalogue.isSuccess || scope) return;
    const saved = cafeResultPositions.get(identity);
    if (!saved) return;
    const frame = requestAnimationFrame(() => {
      document.getElementById(saved.focus)?.focus({ preventScroll: true });
      window.scrollTo(0, saved.scroll);
    });
    return () => cancelAnimationFrame(frame);
  }, [catalogue.isSuccess, scope, identity]);
  useEffect(() => {
    if (
      !commit || commit === countedCommit.current ||
      commit.query !== filters.q ||
      !catalogue.isSuccess ||
      !catalogue.data.content.length
    )
      return;
    countedCommit.current = commit;
    const term = resolveCafeShortcut(commit.query, shortcutEntries);
    if (term) countCommittedCafeShortcut(term, commit.action);
  }, [commit, filters.q, catalogue.isSuccess, catalogue.data, shortcutEntries]);
  useEffect(() => {
    if (!commit || commit === trackedCommit.current || commit.query !== filters.q || !catalogue.isSuccess) return;
    trackedCommit.current = commit;
    // 화면의 「전체 N」 과 같은 수.
    trackCafeSearch(matchCounts.all);
  }, [commit, filters.q, catalogue.isSuccess, matchCounts]);
  const clear = () => {
    scrollSelection.current = null;
    setText("");
    setNameQuery("");
    setCommit(null);
    setParams(new URLSearchParams());
  };
  useEffect(() => {
    if (
      scrollSelection.current === null ||
      scrollSelection.current !== (filters.q ?? "") ||
      (!catalogue.isSuccess && !catalogue.isError)
    )
      return;
    const frame = requestAnimationFrame(() => {
      scrollSelection.current = null;
      document
        .getElementById("cafe-query-heading")
        ?.scrollIntoView?.({ block: "start", behavior: "auto" });
      resultsRef.current?.focus({ preventScroll: true });
    });
    return () => cancelAnimationFrame(frame);
  }, [commit, filters, catalogue.isSuccess, catalogue.isError]);
  const choose = (q: string, action: "SEARCH" | "SHORTCUT" = "SHORTCUT") => {
    setSearchFocused(false);
    scrollSelection.current = q;
    setCommit({ query: q, action });
    setText(q);
    setNameQuery(q);
    update({ q, drinkName: undefined });
  };
  const chooseScope = (checked: boolean) => {
    const currentFilters = readCafeFilters(latestParams.current);
    saveNearbyOptIn(checked);
    if (!checked) {
      const next = currentFilters.priorities?.filter(
        (value) => !value.startsWith("distance:"),
      );
      const [metric, direction] = next?.[0]?.split(":") ?? [];
      const query = writeCafeFilters({
        ...currentFilters,
        page: 0,
        nearbySort: undefined,
        priorities: next,
        ...(metric
          ? {
              sort: metric as CafeFilters["sort"],
              direction: direction as "asc" | "desc",
            }
          : {}),
      });
      query.set("view", "compare");
      setParams(query);
    } else {
      const query = writeCafeFilters({ ...currentFilters, page: 0 });
      query.set("view", "nearby");
      setParams(query);
      setRequestedLocation(true);
      onNearbyOpen?.();
    }
  };
  const remember = () => {
    detailReturn = { context, choices, temperatures: temperatureChoices };
  };
  const chips =
    searchFocused && !ime && text.trim() && nameQuery === text.trim()
      ? (names.data ?? []).slice(0, 3)
      : [];
  const suggestions = [...brandSuggestions.map(brand => ({ label: `${brand.brandName} · 브랜드`, hint: undefined, select: () => chooseBrand(brand.brandSlug) })), ...chips.map(name => ({ label: name.drinkName, hint: cafeSearchMatchLabel(name), select: () => {
    if (name.brandSlug) { chooseBrand(name.brandSlug); return; }
    setSearchFocused(false);
    setCommit({ query: name.drinkName, action: "SEARCH" });
    update({ q: name.drinkName, drinkName: name.drinkName });
  } }))];
  const suggestionOpen = searchFocused && suggestions.length > 0;
  const advancedControls = (
    <>
      <details className="cafe-advanced">
        <summary>브랜드 · 사이즈 · 상세 조건</summary>
        <div className="cafe-advanced-controls">
          <CafePopover label={filters.sizeLabel ?? "사이즈"}>
            {(close) => (
              <>
                {["", ...(catalogue.data?.sizeLabels ?? [])].map((value) => (
                  <button
                    key={value}
                    aria-pressed={(filters.sizeLabel ?? "") === value}
                    onClick={() => {
                      update({ sizeLabel: value || undefined });
                      close();
                    }}
                  >
                    {value || "전체 사이즈"}
                  </button>
                ))}
              </>
            )}
          </CafePopover>
          <CafePopover label="브랜드">
            {() => (
              <div
                className="cafe-quick-chips"
                role="group"
                aria-label="브랜드 보기"
              >
                <button
                  aria-pressed={!filters.brand?.length}
                  onClick={() => update({ brand: [] })}
                >
                  전체 브랜드
                </button>
                {(brands.data ?? catalogue.data?.brandCounts)?.map((item) => (
                  <button
                    key={item.brandSlug}
                    aria-pressed={filters.brand?.includes(item.brandSlug)}
                    onClick={() =>
                      update({
                        brand: filters.brand?.includes(item.brandSlug)
                          ? filters.brand.filter(
                              (slug) => slug !== item.brandSlug,
                            )
                          : [...(filters.brand ?? []), item.brandSlug],
                      })
                    }
                  >
                    {item.brandName}
                  </button>
                ))}
              </div>
            )}
          </CafePopover>
          <Link
            className="cafe-more-filters"
            to={`/cafe/filter?${writeCafeFilters(filters)}`}
          >
            영양 수치 조건
          </Link>
          <button
            type="button"
            onClick={() =>
              update({
                brand: [],
                sizeLabel: undefined,
                maxSugar: undefined,
                maxCaffeine: undefined,
                maxKcal: undefined,
                milkOption: undefined,
                verifiedAlternativeMilk: undefined,
              })
            }
          >
            상세 조건 초기화
          </button>
        </div>
      </details>
    </>
  );
  const comparisonControls = (
    <>
      <div className="cafe-essential-controls" aria-label="음료 비교 조건">
        <button
          className="cafe-comparison-filter-trigger"
          aria-label={`비교 조건: ${filters.brand?.length ? `브랜드 ${filters.brand.length}` : "전체"}`}
          aria-haspopup="dialog"
          aria-expanded={comparisonFiltersOpen}
          onClick={() => setComparisonFiltersOpen(true)}
        >
          <span>
            {filters.brand?.length ? `브랜드 ${filters.brand.length}` : "전체"}
          </span>
          <ChevronDown size={14} aria-hidden="true" />
        </button>
        <label className="cafe-control-select">
          <span className="cafe-sr-only">온도</span>
          <select
            aria-label="온도"
            value={filters.temperature ?? ""}
            onChange={(event) =>
              update({ temperature: event.target.value || undefined })
            }
          >
            <option value="">ICE/HOT</option>
            <option value="ICE">ICE</option>
            <option value="HOT">HOT</option>
          </select>
        </label>
        <label className="cafe-control-select">
          <span className="cafe-sr-only">영양정보 기준</span>
          <select
            aria-label="영양정보 기준"
            value={basis}
            onChange={(event) =>
              update({ basis: event.target.value as "serving" | "100ml" })
            }
          >
            <option value="serving">1회 제공량</option>
            <option value="100ml">100ml</option>
          </select>
        </label>
      </div>
      {(desktop || comparisonFiltersOpen) && (
        <ComparisonConditions desktop={desktop} close={() => setComparisonFiltersOpen(false)}>
          <div className="cafe-comparison-filter-sheet">
            <div className="cafe-quick-chips">
              <button
                aria-pressed={!filters.brand?.length}
                onClick={() => update({ brand: [] })}
              >
                전체 브랜드
              </button>
              {(brands.data ?? catalogue.data?.brandCounts)?.map((brand) => (
                <button
                  key={brand.brandSlug}
                  aria-pressed={
                    filters.brand?.includes(brand.brandSlug) ?? false
                  }
                  onClick={() =>
                    update({
                      brand: filters.brand?.includes(brand.brandSlug)
                        ? filters.brand.filter(
                            (slug) => slug !== brand.brandSlug,
                          )
                        : [...(filters.brand ?? []), brand.brandSlug],
                    })
                  }
                >
                  {brand.brandName}
                </button>
              ))}
            </div>
            <label>
              카페인
              <select
                aria-label="카페인 조건"
                value={filters.caffeine ?? ""}
                onChange={(event) =>
                  update({
                    caffeine:
                      (event.target.value as CafeFilters["caffeine"]) ||
                      undefined,
                    caffeineStatus: [],
                    category: undefined,
                  })
                }
              >
                <option value="">전체 카페인</option>
                <option value="positive">카페인 있음</option>
                <option value="zero">공식 0mg</option>
                <option value="decaf">디카페인</option>
              </select>
            </label>
            <button
              aria-pressed={filters.match === "related"}
              onClick={() => {
                update({
                  match: filters.match === "related" ? "all" : "related",
                  includeRelated: filters.match !== "related",
                });
                setComparisonFiltersOpen(false);
              }}
            >
              연관 메뉴 별도로 보기
            </button>
            <Link to={`/cafe/filter?${writeCafeFilters(filters)}`}>
              영양 수치 조건 ›
            </Link>
          </div>
        </ComparisonConditions>
      )}
    </>
  );
  return (
    <section
      className={`cafe-quick-compare ${hasCriteria || scope ? "cafe-quick-compare--results" : ""} ${scope ? "cafe-quick-compare--nearby" : ""}`}
      aria-label="음료 검색"
    >
      {!scope &&
        (hasCriteria ? (
          <header className="cafe-query-heading" id="cafe-query-heading">
            <button
              aria-label="검색 홈으로"
              onClick={() => {
                saveNearbyOptIn(false);
                clear();
              }}
            >
              <ArrowLeft size={22} />
            </button>
            <h1>
              <button
                aria-label="검색어 수정"
                onClick={() => {
                  searchInput.current?.focus();
                }}
              >
                {filters.q ?? (onlyBrandName ? `${onlyBrandName} 음료` : "조건별 음료")} 비교
              </button>
            </h1>
            <button
              className="cafe-search-heart"
              aria-label={searchIsSaved ? "이 검색 찜 해제" : "이 검색 찜하기"}
              aria-pressed={searchIsSaved}
              onClick={() =>
                savedSearches.toggle({
                  query: filters.q ?? (onlyBrandName ? `${onlyBrandName} 음료` : "조건별 음료"),
                  href: savedHref,
                })
              }
            >
              <Heart size={24} fill={searchIsSaved ? "currentColor" : "none"} />
            </button>
          </header>
        ) : (
          <section className="cafe-home-intro">
            <HomeHeading>오늘 마실 음료, 더 쉽고 똑똑하게 비교하세요.</HomeHeading>
            <p>
              카페별 음료의 칼로리·당류·카페인을 한눈에 비교해 보세요.
            </p>
          </section>
        ))}
      {(
        <div className="cafe-search-scope">
          <form
            role="search"
            className="cafe-search cafe-search--inline-scope"
            onSubmit={(event) => {
              event.preventDefault();
              if (!composing.current) choose(text.trim(), "SEARCH");
            }}
          >
            <CafeNearbyToggle checked={scope} onChange={chooseScope} />
            <CafeIcon kind="search" />
            <label className="cafe-sr-only" htmlFor="cafe-canonical-search">
              메뉴 검색
            </label>
            <input
              ref={searchInput}
              id="cafe-canonical-search"
              type="search"
              role="combobox"
              aria-autocomplete="list"
              aria-expanded={suggestionOpen}
              aria-controls={suggestionOpen ? "cafe-search-suggestions" : undefined}
              aria-activedescendant={suggestionOpen && activeSuggestion >= 0 && activeSuggestion < suggestions.length ? `cafe-suggestion-${activeSuggestion}` : undefined}
              value={text}
              placeholder="음료·브랜드 검색"
              aria-describedby={hasCriteria || scope ? undefined : "cafe-search-help"}
              onFocus={() => {
                setSearchFocused(true);
                typingHistory.current = { editing: true, pushed: false };
              }}
              onBlur={(event) => {
                if (!event.relatedTarget?.closest(".cafe-suggestions"))
                  setSearchFocused(false);
                typingHistory.current.editing = false;
              }}
              onChange={(event) => {
                setActiveSuggestion(-1);
                if (!typingHistory.current.editing) {
                  typingHistory.current = { editing: true, pushed: false };
                }
                if (!event.target.value) clear();
                else setText(event.target.value);
              }}
              onCompositionStart={() => {
                composing.current = true;
                setIme(true);
              }}
              onCompositionEnd={() => {
                composing.current = false;
                setIme(false);
              }}
              onKeyDown={(event) => {
                if (event.nativeEvent.isComposing || composing.current) { if (event.key === 'Enter') event.preventDefault(); return; }
                if (event.key === 'Escape') { event.preventDefault(); setSearchFocused(false); setActiveSuggestion(-1); }
                if (['ArrowDown', 'ArrowUp'].includes(event.key) && suggestions.length) {
                  event.preventDefault(); setSearchFocused(true);
                  setActiveSuggestion(previous => previous < 0 ? event.key === 'ArrowDown' ? 0 : suggestions.length - 1 : (previous + (event.key === 'ArrowDown' ? 1 : -1) + suggestions.length) % suggestions.length);
                }
                if (event.key === 'Enter' && suggestionOpen && activeSuggestion >= 0 && suggestions[activeSuggestion]) {
                  event.preventDefault(); suggestions[activeSuggestion].select(); setActiveSuggestion(-1);
                }
              }}
            />
            {text || hasCriteria ? (
              <button
                type="button"
                aria-label="검색과 조건 지우기"
                onClick={clear}
              >
                ×
              </button>
            ) : (
              <button type="submit">검색</button>
            )}
          </form>
          {!hasCriteria && !scope && <p id="cafe-search-help" className="cafe-search-help">어떤 음료를 찾으세요? 예: 녹차라떼, 바닐라라떼 · 브랜드명으로도 검색할 수 있어요.</p>}
        </div>
      )}

      {!hasCriteria && !scope && desktop && <div className="cafe-home-art" aria-hidden="true"><CafeCup name="카페라떼" eager /></div>}
      {!hasCriteria && !scope && (
        <>
          <section className="cafe-home-popular">
            <h2 className="cafe-popular-title">
              {shortcuts.data?.source === "SHARED_DAILY"
                ? "인기 검색어"
                : "추천 검색어"}
            </h2>
            <p className="cafe-shortcut-caption">
              {shortcuts.data?.source === "SHARED_DAILY"
                ? `전날 검색·메뉴 선택 순 · ${shortcuts.data.asOf} KST · 미집계 메뉴는 추천순`
                : null}
            </p>
            <nav className="cafe-shortcut-rail" aria-label="빠른 메뉴">
              {shortcutEntries.map((term) => (
                <button
                  key={term.key}
                  aria-pressed={filters.q === term.query}
                  onClick={() => choose(term.query)}
                >
                  {term.label}
                </button>
              ))}
            </nav>
          </section>
        </>
      )}
      {suggestionOpen && <div className="cafe-suggestions">
        <div id="cafe-search-suggestions" className="cafe-quick-chips" role="listbox" aria-label="음료명 자동완성">
          {suggestions.map((suggestion, index) => <button type="button" role="option" id={`cafe-suggestion-${index}`} aria-selected={activeSuggestion === index} key={`${index}:${suggestion.label}`} onClick={suggestion.select}>{suggestion.label}{suggestion.hint && <small> · {suggestion.hint}</small>}</button>)}
        </div>
      </div>}
      {hasCriteria && !scope && showMatchControls && (
        <div
          className="cafe-match-controls"
          role="group"
          aria-label="검색 일치 범위"
        >
          {(
            [
              { value: "all", label: "전체" },
              { value: "exact", label: "정확히 일치" },
              { value: "similar", label: "별칭·유사 메뉴" },
            ] as const
          ).map((option) => (
            <button
              key={option.value}
              aria-label={milkGrouped ? `${option.label} · 비교 가능한 레시피 ${catalogue.isSuccess ? `${matchCounts[option.value]}개` : '확인 중'}` : undefined}
              aria-pressed={(filters.match ?? "all") === option.value}
              onClick={() =>
                update({ match: option.value, includeRelated: false })
              }
            >
              {option.label}{" "}
              {catalogue.isSuccess ? matchCounts[option.value] : "…"}
            </button>
          ))}
        </div>
      )}
      {!scope && filters.match === "related" && (
        <p className="cafe-note">
          연관 메뉴를 별도로 보고 있습니다. 정확·유사 메뉴와 함께 합산하지
          않습니다.
        </p>
      )}
      {names.isError && (
        <p role="alert">
          메뉴를 불러오지 못했습니다.{" "}
          <button onClick={() => void names.refetch()}>다시 시도</button>
        </p>
      )}
      {!hasCriteria && !scope && (
        <>
          <CafeHomeCuration
            entries={shortcutEntries}
            observed={shortcuts.data?.source === "SHARED_DAILY"}
            choose={choose}
            filter={(patch) => update(patch)}
          />
          <div className="cafe-home-actions">
            <button
              className="cafe-location-cta"
              onClick={() => chooseScope(true)}
            >
              <MapPin size={32} />
              <span>
                <strong>내 주변 카페 찾기</strong>
                <small>지금 위치에서 가까운 매장 확인</small>
              </span>
              <ChevronRight size={22} />
            </button>
            <CafeRelatedDrinks title="많이 비교하는 음료" limit={12} />
            {(!desktop || brands.isPending || brands.isError || !!brands.data?.length) && <details className="cafe-brand-browse"><summary>브랜드로 둘러보기</summary><nav className="cafe-brand-links" aria-label="전체 브랜드 둘러보기">{brands.data?.map(brand => <Link key={brand.brandSlug} to={cafeBrandPath(brand.brandSlug)}>{brand.brandName}</Link>)}</nav>{brands.isPending && <p role="status">브랜드를 불러오는 중…</p>}{brands.isError && <button onClick={() => void brands.refetch()}>브랜드 다시 불러오기</button>}</details>}
          </div>
        </>
      )}
      {hasCriteria && comparisonControls}
      <div className="cafe-condition-chips" aria-label="적용된 조건">
        {(
          [
            { key: "maxSugar", label: "당류", unit: "g" },
            { key: "maxCaffeine", label: "카페인", unit: "mg" },
            { key: "maxKcal", label: "칼로리", unit: "kcal" },
          ] as const
        ).map(
          (chip) =>
            filters[chip.key] !== undefined && (
              <button
                key={chip.key}
                onClick={() => update({ [chip.key]: undefined })}
              >
                {chip.label} ≤ {filters[chip.key]}
                {chip.unit}
                <span aria-label="조건 삭제">×</span>
              </button>
            ),
        )}
      </div>
      {(hasCriteria || scope) && (
        <section
          ref={resultsRef}
          tabIndex={-1}
          aria-label="검색 결과"
          className="cafe-current-results"
        >
          {!scope && hasCriteria && !milkGrouped
            ? <div className="cafe-result-toolbar">
                <CafeMilkFilter filters={filters} update={update} grouped />
                {!noResults && <div className="cafe-result-sort"><CafeSortControls filters={filters} nearby={false} searching={searching} onChange={update} /></div>}
              </div>
            : <>
                {!scope && hasCriteria && <CafeMilkFilter filters={filters} update={update} grouped />}
                {!scope && milkGrouped && <CafeMilkNavigation />}
                {!scope && milkGrouped && <CafeNativeMilkResults filters={filters} onOpen={remember} />}
                {!scope && hasCriteria && <div className="cafe-result-sort"><CafeSortControls filters={filters} nearby={false} searching={searching} onChange={update} /></div>}
              </>}
          {surveyNote && !catalogue.isPending && <p className="cafe-note">{surveyNote}</p>}
          {scope ? (
            <>
              {hasCriteria && catalogue.isPending && (
                <p role="status">비교 자료를 불러오는 중…</p>
              )}
              {hasCriteria && catalogue.isError && (
                <p role="alert">
                  비교 자료를 불러오지 못했습니다.{" "}
                  <button onClick={() => void catalogue.refetch()}>
                    비교 자료 다시 시도
                  </button>
                </p>
              )}
              {!nearbyEnabled && (
                <p role="status">
                  주변 매장 정보를 준비하고 있습니다.{" "}
                  <button onClick={() => chooseScope(false)}>
                    선택 메뉴 전국 비교
                  </button>
                </p>
              )}
              <CafeNearby
                embedded
                afterHeading={<CafeMilkFilter filters={filters} update={update} nearby grouped />}
                onFiltersChange={update}
                selectionError={catalogue.isError}
                onRequestDrinkSearch={() => { requestAnimationFrame(() => searchInput.current?.focus()); }}
                autoLocate={requestedLocation && nearbyEnabled}
                onOpenDrink={remember}
                onSelectionChange={(brandSlug, key) =>
                  setChoices({
                    context,
                    choices: { ...choices, [brandSlug]: key },
                  })
                }
                filters={nearbyFilters}
                initialSelection={selection}
                catalogueRows={allRows}
                temperatureControl={temperatureControl}
                sharedRecipePage={milkGrouped ? filters.page ?? 0 : page}
                onRecipePageChange={nextPage => setParams(filterParams({ ...filters, page: nextPage }))}
                quickRanking={filters.nearbySort === "distance" || filters.priorities?.[0] === "distance:asc" ? "distance" : sort}
                selectionReady={
                  nearbyEnabled && (!hasCriteria || catalogue.isSuccess)
                }
                close={() => chooseScope(false)}
              />
            </>
          ) : !hasCriteria ? (
            <p role="status">음료를 입력하거나 추천 메뉴를 선택해 주세요.</p>
          ) : catalogue.isPending ? (
            <p role="status">음료를 불러오는 중…</p>
          ) : catalogue.isError ? (
            <p role="alert">
              음료를 불러오지 못했습니다.{" "}
              <button onClick={() => void catalogue.refetch()}>
                다시 시도
              </button>
            </p>
          ) : !visibleRows.length && !milkGrouped ? (
            <div className="cafe-empty-state" role="status">
              <CafeIcon kind="search" />
              <h2>{withheldBrand ? `${withheldBrand} 음료 영양정보는 지금 볼 수 없습니다.` : filters.verifiedAlternativeMilk || filters.milkOption ? "온도·크기별 비교 자료가 없습니다." : nameOnly ? `‘${filters.q!.trim()}’ 검색 결과가 없습니다.` : "조건에 맞는 음료가 없습니다."}</h2>
              <p>{withheldBrand ? `자료 이용 조건을 확인하고 있습니다. 영양정보는 ${withheldBrand} 홈페이지에서 확인해 주세요.` : filters.verifiedAlternativeMilk || filters.milkOption ? cafeMilkEmptyMessage(filters) : nameOnly ? "철자를 확인하거나 더 짧은 이름으로 찾아보세요." : "다른 음료 이름이나 조금 더 넓은 조건으로 찾아보세요."}</p>
              <button
                onClick={() => {
                  requestAnimationFrame(() => searchInput.current?.focus());
                }}
              >
                검색어 수정
              </button>
              {narrowed && <button
                onClick={() =>
                  update({
                    brand: [],
                    group: undefined,
                    temperature: undefined,
                    caffeine: undefined,
                    caffeineStatus: [],
                    maxSugar: undefined,
                    maxCaffeine: undefined,
                    maxKcal: undefined,
                    sizeLabel: undefined,
                    match: "all",
                    includeRelated: false,
                    milkOption: undefined,
                    verifiedAlternativeMilk: undefined,
                  })
                }
              >
                상세 조건 초기화
              </button>}
              {catalogue.data?.suggestions?.length ? (
                <nav className="cafe-quick-chips" aria-label="비슷한 이름의 음료">
                  {catalogue.data.suggestions.map((name) => (
                    <button key={name} onClick={() => choose(name)}>
                      {name}
                    </button>
                  ))}
                </nav>
              ) : (
                <nav className="cafe-quick-chips" aria-label="다른 음료 추천">
                  {shortcutEntries.slice(0, 3).map((term) => (
                    <button key={term.key} onClick={() => choose(term.query)}>
                      {term.label}
                    </button>
                  ))}
                </nav>
              )}
            </div>
          ) : (
            <>
              <ResultRows
                filters={filters} page={filters.page ?? 0} size={size} onPage={next => setParams(filterParams({ ...filters, page: next }))}
                collapseDetails
                collapseSummary
                rankOffset={brandGrouped ? 0 : page * size}
                singleBrand={onlyBrand && onlyBrandName ? { slug: onlyBrand, name: onlyBrandName } : undefined}
                onOpen={remember}
                rows={brandGrouped ? visibleRows : pageRows}
                menuTotal={brandGrouped ? undefined : menuGroups.length}
                temperatureCards={temperatureCards}
                temperatureControl={temperatureControl}
                minimumRows={visibleRows}
                total={visibleRows.length}
                scope={
                  catalogue.data &&
                  catalogue.data.totalElements > baseCandidates.length
                    ? "조건에 맞는 음료 일부만 비교"
                    : "조건에 맞는 음료 전체"
                }
                basis={basis}

              />
              {advancedControls}
              <button
                className="cafe-secondary-nearby"
                onClick={() => chooseScope(true)}
              >
                <MapPin size={18} />이 음료를 주변 카페에서 찾기
              </button>
              {!brandGrouped && <nav className="cafe-pagination" aria-label="빠른 비교 페이지">
                <button
                  disabled={!page}
                  onClick={() =>
                    setParams(filterParams({ ...filters, page: page - 1 }))
                  }
                >
                  이전
                </button>
                <span>{page + 1} / {Math.max(1, Math.ceil(menuGroups.length / size))}</span>
                <button
                  disabled={(page + 1) * size >= menuGroups.length}
                  onClick={() =>
                    setParams(filterParams({ ...filters, page: page + 1 }))
                  }
                >
                  다음
                </button>
              </nav>}
            </>
          )}
        </section>
      )}
      {(hasCriteria || scope) && <ScrollTopButton />}
    </section>
  );
}

/** 긴 결과 목록에서 검색과 조건이 있는 맨 위로 돌아간다. 한 화면 반 넘게 내려갔을 때만 나온다. */
function ScrollTopButton() {
  const [shown, setShown] = useState(false);
  useEffect(() => {
    const update = () => setShown(window.scrollY > window.innerHeight * 1.5);
    update();
    window.addEventListener("scroll", update, { passive: true });
    return () => window.removeEventListener("scroll", update);
  }, []);
  return shown ? <button type="button" className="cafe-scroll-top" aria-label="맨 위로" onClick={() => window.scrollTo({ top: 0 })}><ArrowUp size={20} aria-hidden="true" /></button> : null;
}

/** The same condition controls move into a rail; mobile retains its focus-managed sheet. */
function ComparisonConditions({ desktop, close, children }: { desktop: boolean; close: () => void; children: ReactNode }) {
  return desktop ? <aside className="cafe-desktop-conditions" aria-label="비교 조건"><h2>비교 조건</h2>{children}</aside> : <CafeSheet title="비교 조건" close={close}>{children}</CafeSheet>;
}
