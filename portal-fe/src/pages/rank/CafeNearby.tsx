import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Link, useLocation } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchCafeBrands, fetchCafeDrinkNames, searchCafeNearby } from "../../api/rankingApi";
import type {
  CafeDrink,
  CafeFilters,
  CafeLocation,
  CafeNearbyResult,
  CafeNearbyBrandGroup,
} from "../../api/rankingApi";
import { googleMapsDirectionsUrl } from "../place/googleMaps";
import {
  ArrowLeft,
  ChevronDown,
  ChevronRight,
  MapPin,
  Search,
  LocateFixed,
} from "lucide-react";
import CafeSheet from "./CafeSheet";
import { cafeTemperatureCards, type CafeTemperatureControl } from "./cafeTemperatureCards";
import CafeCompactRows from "./CafeCompactRows";
import CafeMilkBrandResults from "./CafeMilkBrandResults";
import { CafeNearbyNativeMilkResults } from "./CafeNativeMilkResults";
import CafeMilkNavigation from "./CafeMilkNavigation";
import CafeSortControls from "./CafeSortControls";
import { cafeNearbyRecipes } from "./cafeNearbyRecipes";
import CafeComparisonSummary from "./CafeComparisonSummary";
import { cafeMilkEmptyMessage, cafeKnownMilkLabel } from "./cafeMilkOptions";
import { cafeResultMatchLabel } from "./cafeSearchMatch";
import { CafeCompareToggle } from "./CafeCompareSelection";
import { cafeComparison } from "./cafeComparison";
import { cafeMenuGroups, cafeMetric, metricNames } from "./cafeView";
import { searchCafeLocalities, type CafeLocality } from "./cafeLocalities";
import { nearbyFingerprint, readNearbyBrands } from "./cafeNearbyPreferences";
import { CafeBrandBadge } from "./CafeArt";

import "./CafeNearby.css";

import CafeNearbyMap from "./CafeNearbyMap";

let sessionLocation: {
  position: CafeLocation;
  label: string;
  radius: number;
} | null = null;
window.addEventListener("pagehide", () => {
  sessionLocation = null;
});

export default function CafeNearby({
  filters,
  drinkName,
  close,
  initialSelection,
  quickRanking,
  selectionReady = true,
  embedded = false,
  afterHeading,
  onSelectionChange,
  onOpenDrink,
  onFiltersChange,
  autoLocate = true,
  selectionError = false,
  onRequestDrinkSearch,
  catalogueRows,
  temperatureControl,
  sharedRecipePage,
  onRecipePageChange,
}: {
  filters: CafeFilters;
  catalogueRows?: CafeDrink[];
  temperatureControl?: CafeTemperatureControl;
  sharedRecipePage?: number;
  onRecipePageChange?: (page: number) => void;
  drinkName?: string;
  close: () => void;
  initialSelection?: Record<string, string>;
  quickRanking?: string;
  selectionReady?: boolean;
  embedded?: boolean;
  /** 제목 바로 아래에 놓을 조건 선택. 제목과 한 칸으로 묶여 아래 배치는 그대로다. */
  afterHeading?: ReactNode;
  onSelectionChange?: (brandSlug: string, drinkKey: string) => void;
  onOpenDrink?: () => void;
  onFiltersChange?: (patch: Partial<CafeFilters>) => void;
  autoLocate?: boolean;
  selectionError?: boolean;
  onRequestDrinkSearch?: () => void;
}) {
  const routeLocation = useLocation();
  const [visibleBranches, setVisibleBranches] = useState(5);
  const [selectedStoreKey, setSelectedStoreKey] = useState<string>();
  const [focusStoreKey, setFocusStoreKey] = useState<string>();
  const [focusMapKey, setFocusMapKey] = useState<string>();
  const mapSection = useRef<HTMLDivElement>(null);
  const branchList = useRef<HTMLOListElement>(null);
  const branchButtons = useRef(new Map<string, HTMLButtonElement>());
  const [chosenName, setChosenName] = useState("");
  const [drinkQuery, setDrinkQuery] = useState("");
  const [suggestion, setSuggestion] = useState("");
  const [composing, setComposing] = useState(false);
  const [choosingDrink, setChoosingDrink] = useState<string | null>(null);
  const needsDrink = !!choosingDrink;
  const activeDrinkName = embedded && onFiltersChange
    ? drinkName ?? filters.drinkName
    : chosenName || drinkName || filters.drinkName || undefined;
  const hasDrinkCriteria = !!(
    filters.sort || filters.priorities?.some(value => !value.startsWith("distance:")) ||
    filters.group ||
    filters.q ||
    activeDrinkName ||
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
  useEffect(() => {
    if (composing) return;
    const timer = setTimeout(() => setSuggestion(drinkQuery.trim()), 250);
    return () => clearTimeout(timer);
  }, [drinkQuery, composing]);
  const names = useQuery({
    queryKey: ["cafe", "names", suggestion],
    queryFn: () => fetchCafeDrinkNames(suggestion),
    enabled: needsDrink && !composing,
    staleTime: 300000,
  });
  const brands = useQuery({ queryKey: ["cafe", "brands"], queryFn: fetchCafeBrands, staleTime: 300000 });
  // Unknown until the brand list arrives: keep the link rather than claim a brand has no drinks.
  const lacksDrinks = (slug: string) => !!brands.data?.length && !brands.data.some((brand) => brand.brandSlug === slug);
  const [position, setPosition] = useState<CafeLocation | null>(
    sessionLocation?.position ?? null,
  );
  const [placeLabel, setPlaceLabel] = useState(
    sessionLocation?.label ?? "위치 선택",
  );
  const [locationQuery, setLocationQuery] = useState("");
  const [locationSearch, setLocationSearch] = useState("");
  const [view, setView] = useState<"map" | "list">("map");
  const locationButton = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    const timer = setTimeout(
      () => setLocationSearch(locationQuery.trim()),
      180,
    );
    return () => clearTimeout(timer);
  }, [locationQuery]);
  const localities = useQuery({
    queryKey: ["cafe", "localities", locationSearch],
    queryFn: () => searchCafeLocalities(locationSearch),
    enabled: !!locationSearch,
    staleTime: 300000,
  });
  const [message, setMessage] = useState("");
  const [locating, setLocating] = useState(false);
  const [radiusKm, setRadius] = useState(sessionLocation?.radius ?? 0.5);
  const [chosenSort, setSort] = useState("distance");
  const sort = !hasDrinkCriteria
    ? "distance"
    : quickRanking
      ? quickRanking.replace(/Per100ml$/, "")
      : chosenSort;
  const [chosenDirection, setDirection] = useState<"asc" | "desc">("asc");
  const direction = embedded ? (filters.direction ?? "asc") : chosenDirection;
  const [page, setPage] = useState(0);
  const quickMode = !!quickRanking;
  const context = JSON.stringify({ quickRanking, activeDrinkName, filters });
  const [previousContext, setPreviousContext] = useState(context);
  if (quickMode && previousContext !== context) {
    setPreviousContext(context);
    setPage(0);
  }
  const [storeBrands, setStoreBrands] = useState<string[]>([]);
  const [, setFingerprint] = useState<string | null>(null);
  const [preferencesReady, setPreferencesReady] = useState(false);
  useEffect(() => {
    let cancelled = false;
    if (position)
      void nearbyFingerprint(position).then((key) => {
        if (cancelled) return;
        setFingerprint(embedded ? null : key);
        setStoreBrands(!embedded && key ? readNearbyBrands(key) : []);
        if (!quickMode) setSort("distance");
        setDirection("asc");
        setPage(0);
        setPreferencesReady(true);
      });
    return () => {
      cancelled = true;
    };
  }, [position, quickMode, embedded]);

  const [selected] = useState<Record<string, string>>(initialSelection ?? {});
  const [quickSelections, setQuickSelections] = useState<
    Record<string, Record<string, string>>
  >({});
  const initialSelectionKey = JSON.stringify(Object.entries(initialSelection ?? {}).sort(([a], [b]) => a.localeCompare(b)));
  const stableInitialSelection = useMemo(() => Object.fromEntries(JSON.parse(initialSelectionKey)) as Record<string, string>, [initialSelectionKey]);
  const [selectionBase, setSelectionBase] = useState(initialSelectionKey);
  // Semantically changed variant choices are authoritative; equivalent objects
  // from local temperature UI must not reset state or repeat a nearby lookup.
  if (embedded && selectionBase !== initialSelectionKey) {
    setSelectionBase(initialSelectionKey);
    setQuickSelections({});
  }
  const quickSelectionKey = JSON.stringify({
    activeDrinkName,
    q: filters.q,
    group: filters.group,
    brand: filters.brand,
    temperature: filters.temperature,
    caffeine: filters.caffeine,
    caffeineStatus: filters.caffeineStatus,
    match: filters.match,
    includeRelated: filters.includeRelated,
    maxSugar: filters.maxSugar,
    maxCaffeine: filters.maxCaffeine,
    maxKcal: filters.maxKcal,
    sizeLabel: filters.sizeLabel,
    milkOption: filters.milkOption,
    verifiedAlternativeMilk: filters.verifiedAlternativeMilk,
  });
  const requestSelection = useMemo(
    () =>
      quickRanking
        ? { ...stableInitialSelection, ...quickSelections[quickSelectionKey] }
        : selected,
    [
      quickRanking,
      stableInitialSelection,
      quickSelections,
      quickSelectionKey,
      selected,
    ],
  );
  const [changingLocation, setChangingLocation] = useState(
    autoLocate && !sessionLocation,
  );
  const [resultState, setResult] = useState<CafeNearbyResult | null>(null);
  const [completedRequest, setCompletedRequest] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState(false);
  const requestIdentity = JSON.stringify({
    filters,
    activeDrinkName,
    sort,
    direction,
    radiusKm,
    storeBrands,
    requestSelection,
    page,
    position,
  });
  const currentResult = selectionReady && completedRequest === requestIdentity;
  const result = currentResult ? resultState : null;
  const alive = useRef(true);
  const locationGeneration = useRef(0);
  const requestAbort = useRef<AbortController | null>(null);
  useEffect(() => {
    const generation = locationGeneration;
    alive.current = true;
    return () => {
      alive.current = false;
      generation.current++;
    };
  }, []);
  const clearPosition = () => {
    locationGeneration.current++;
    requestAbort.current?.abort();
    setLocating(false);
    setPreferencesReady(false);
    setPosition(null);
    setResult(null);
    setPending(false);
    setError(false);
  };
  const locate = useCallback(() => {
    const generation = ++locationGeneration.current;
    if (!navigator.geolocation) {
      setMessage(
        "이 환경에서는 위치를 사용할 수 없습니다. 지역을 선택해 주세요.",
      );
      return;
    }
    setLocating(true);
    setMessage("");
    navigator.geolocation.getCurrentPosition(
      (value) => {
        if (!alive.current || generation !== locationGeneration.current) return;
        setLocating(false);
        setChangingLocation(false);
        setPlaceLabel("현재 위치");
        setPage(0);
        setPreferencesReady(false);
        setPosition({
          kind: "CURRENT",
          lat: value.coords.latitude,
          lng: value.coords.longitude,
        });
        if (value.coords.accuracy > 1000)
          setMessage("위치가 넓게 추정되었습니다. 지역 선택을 권합니다.");
      },
      (failure) => {
        if (!alive.current || generation !== locationGeneration.current) return;
        setLocating(false);
        setChangingLocation(true);
        setMessage(
          failure.code === 1
            ? "위치 권한이 거부되었습니다. 지역을 선택해 주세요."
            : failure.code === 3
              ? "위치 확인 시간이 초과되었습니다. 지역을 선택해 주세요."
              : "위치를 확인하지 못했습니다. 지역을 선택해 주세요.",
        );
      },
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 60000 },
    );
  }, []);
  useEffect(() => {
    if (position?.kind === "MANUAL" || position?.kind === "AREA")
      sessionLocation = { position, label: placeLabel, radius: radiusKm };
    else sessionLocation = null;
  }, [position, placeLabel, radiusKm]);
  useEffect(() => {
    const discard = () => {
      locationGeneration.current++;
      requestAbort.current?.abort();
      setPosition(null);
      setResult(null);
      setPending(false);
      setError(false);
    };
    window.addEventListener("pagehide", discard);
    return () => window.removeEventListener("pagehide", discard);
  }, []);
  useEffect(() => {
    if (!position || !preferencesReady || !selectionReady) return;
    const abort = new AbortController();
    requestAbort.current = abort;
    void Promise.resolve().then(() => {
      if (!abort.signal.aborted) {
        setPending(true);
        setError(false);
      }
    });
    void searchCafeNearby(
      {
        location: position,
        browseStores: !hasDrinkCriteria,
        radiusKm,
        group: Array.isArray(filters.group) ? undefined : filters.group,
        groups: Array.isArray(filters.group) ? filters.group : undefined,
        q: filters.q,
        drinkName: activeDrinkName,
        brands: filters.brand ?? [],
        temperature: filters.temperature,
        caffeineStatus: filters.caffeineStatus ?? [],
        caffeine: filters.caffeine,
        match: filters.match,
        includeRelated: filters.includeRelated,
        maxSugar: filters.maxSugar,
        maxCaffeine: filters.maxCaffeine,
        maxKcal: filters.maxKcal,
        sizeLabel: filters.sizeLabel,
        verifiedAlternativeMilk: filters.verifiedAlternativeMilk,
        milkOption: filters.milkOption,
        basis: filters.basis ?? "serving",
        sort,
        direction,
        priorities: hasDrinkCriteria ? (filters.priorities ?? []) : [],
        storeBrands: embedded ? [] : storeBrands,
        selectedDrinkKeys: Object.values(requestSelection),
        page,
        size: 20,
        groupByBrand: true,
      },
      abort.signal,
    )
      .then((data) => {
        if (!abort.signal.aborted) {
          setResult(data);
          setCompletedRequest(requestIdentity);
        }
      })
      .catch(() => {
        if (!abort.signal.aborted) {
          setError(true);
          setCompletedRequest(requestIdentity);
        }
      })
      .finally(() => {
        if (!abort.signal.aborted) setPending(false);
      });
    return () => abort.abort();
  }, [
    position,
    preferencesReady,
    radiusKm,
    filters,
    activeDrinkName,
    sort,
    direction,
    storeBrands,
    requestSelection,
    page,
    selectionReady,
    requestIdentity,
    hasDrinkCriteria,
    embedded,
  ]);
  const groups: CafeNearbyBrandGroup[] =
    result?.brandGroups ??
    Object.values(
      (result?.items ?? []).reduce<Record<string, CafeNearbyBrandGroup>>(
        (all, store) => {
          const group = (all[store.brandSlug] ??= {
            brandSlug: store.brandSlug,
            brandName: store.brandName,
            selectedDrink: store.selectedDrink,
            variants: store.variants,
            branches: [],
          });
          group.branches.push({
            storeKey: store.storeKey,
            brandSlug: store.brandSlug,
            brandName: store.brandName,
            displayName:
              store.displayName ??
              [store.storeName, store.branchName].filter(Boolean).join(" "),
            address: store.address,
            latitude: store.latitude,
            longitude: store.longitude,
            distanceM: store.distanceM,
            supplementSource: store.supplementSource,
            sourceRecordKey: store.sourceRecordKey,
          });
          return all;
        },
        {},
      ),
    );
  const sourceMapStores =
    result?.mapStores ??
    (selectedStoreKey ? resultState?.mapStores : undefined) ??
    groups.flatMap((group) => group.branches);
  const mapStores =
    sort === "distance"
      ? [...sourceMapStores].sort(
          (a, b) =>
            a.distanceM - b.distanceM || a.storeKey.localeCompare(b.storeKey),
        )
      : sourceMapStores;
  // Server mapStores preserves the full sorted brand order, including off-page branches.
  const mapNumbers = new Map(
    mapStores.map((store, index) => [store.storeKey, index + 1]),
  );
  const selectStore = (store: (typeof mapStores)[number], target: "card" | "map" | "pin") => {
    setSelectedStoreKey(store.storeKey);
    setFocusStoreKey(target === "card" ? store.storeKey : undefined);
    setFocusMapKey(target === "map" ? store.storeKey : undefined);
    if (target === "map") setView("map");
    const index = mapStores.findIndex(
      (item) => item.storeKey === store.storeKey,
    );
    setVisibleBranches((value) => Math.max(value, index + 1));
    const brandIndex = [
      ...new Set(sourceMapStores.map((item) => item.brandSlug)),
    ].indexOf(store.brandSlug);
    if (brandIndex >= 0) setPage(Math.floor(brandIndex / (result?.size ?? 20)));
  };
  const sharedRecipes = embedded && catalogueRows !== undefined && hasDrinkCriteria;
  const nearbyRecipes = useMemo(() => cafeNearbyRecipes(catalogueRows ?? [], result, filters), [catalogueRows, result, filters]);
  const temperatureCards = useMemo(() => cafeTemperatureCards(nearbyRecipes.rows), [nearbyRecipes.rows]);
  const comparableRecipes = useMemo(() => temperatureCards.map(card => card.representative), [temperatureCards]);
  const recipeContext = JSON.stringify({ context, radiusKm, position, keys: nearbyRecipes.rows.map(row => row.drinkKey) });
  const [recipePaging, setRecipePaging] = useState({ context: recipeContext, page: 0 });
  const requestedRecipePage = sharedRecipePage ?? (recipePaging.context === recipeContext ? recipePaging.page : 0);
  const recipeSize = filters.size ?? 20;
  const recipeMenus = useMemo(() => cafeMenuGroups(comparableRecipes), [comparableRecipes]);
  const recipePage = Math.min(requestedRecipePage, Math.max(0, Math.ceil(recipeMenus.length / recipeSize) - 1));
  const changeRecipePage = (next: number) => { if (onRecipePageChange) onRecipePageChange(next); else setRecipePaging({ context: recipeContext, page: next }); };
  const milkGrouped = !!(filters.verifiedAlternativeMilk || filters.milkOption);
  const ResultRows = milkGrouped ? CafeMilkBrandResults : CafeCompactRows;
  const recipeRows = recipeMenus.slice(recipePage * recipeSize, (recipePage + 1) * recipeSize).flat();
  useEffect(() => {
    if (!focusStoreKey || !currentResult) return;
    const button = branchButtons.current.get(focusStoreKey);
    if (button) {
      button.focus({ preventScroll: true });
      button.scrollIntoView?.({ block: "center", behavior: "auto" });
      setFocusStoreKey(undefined);
    }
  }, [focusStoreKey, currentResult, result]);
  useEffect(() => {
    if (!focusMapKey || view !== "map") return;
    const frame = requestAnimationFrame(() => {
      mapSection.current?.focus({ preventScroll: true });
      mapSection.current?.scrollIntoView?.({ block: "start", behavior: "auto" });
      setFocusMapKey(undefined);
    });
    return () => cancelAnimationFrame(frame);
  }, [focusMapKey, view]);
  const dismissLocation = () => {
    locationGeneration.current++;
    setLocating(false);
    setChangingLocation(false);
  };
  const [showMax, setShowMax] = useState(false);
  const comparisonRows =
    result?.comparisonMetrics ??
    [...(result?.comparisonDrinks ?? []), ...groups.flatMap(group => group.variants)];
  const choosePlace = (place: CafeLocality) => {
    clearPosition();
    setPlaceLabel(
      [place.district, place.level === "neighborhood" ? place.name : ""]
        .filter(Boolean)
        .join(" "),
    );
    setPosition({ kind: "MANUAL", lat: place.latitude, lng: place.longitude });
    setPage(0);
    setMessage("");
    setChangingLocation(false);
    setLocationQuery("");
  };
  const status = locating
    ? "위치 확인 중…"
    : !position
      ? "지역을 선택하면 가까운 카페를 보여드려요."
      : selectionError
        ? "비교 자료를 불러오지 못했습니다."
        : pending || !currentResult
          ? "주변 매장을 찾는 중…"
          : error
            ? "매장을 불러오지 못했습니다."
            : !mapStores.length
              ? (filters.verifiedAlternativeMilk || filters.milkOption)
                ? cafeMilkEmptyMessage(filters, true)
                : result?.nearbyStoresWithoutNutrition
                ? "매장은 있으나 비교할 영양 자료가 없습니다. 음료나 조건을 바꿔 주세요."
                : "조건에 맞는 주변 매장이 없습니다."
              : undefined;
  // 위치를 고르기 전에는 보여 줄 매장이 없다 — 지도·목록 탭과 정렬 없이 위치 고르기만 남긴다.
  const located = !!position || locating;
  const sortOptions = [
    { value: "distance", label: "가까운 순" },
    { value: "sugar", label: "당류 낮은 순" },
    { value: "caffeine", label: "카페인 낮은 순" },
    { value: "kcal", label: "칼로리 낮은 순" },
  ] as const;
  const changeSort = (value: string) => {
    if (value !== "distance" && !hasDrinkCriteria) {
      if (onRequestDrinkSearch) {
        onFiltersChange?.({ sort: value as CafeFilters["sort"], nearbySort: undefined, priorities: [`${value}:asc`] });
        onRequestDrinkSearch();
        return;
      }
      setChoosingDrink(value);
      return;
    }
    setSort(value);
    setDirection("asc");
    setPage(0);
    onFiltersChange?.({
      nearbySort: value === "distance" ? "distance" : undefined,
      sort: value === "distance" ? undefined : (value as CafeFilters["sort"]),
      direction: "asc",
      priorities: [`${value}:asc`],
    });
  };
  return (
    <section className={`cafe-nearby-inline cafe-nearby-inline--${view}${sharedRecipes ? " cafe-nearby-inline--recipes" : ""}`} aria-label="주변 검색 결과">
      <div className="cafe-nearby-head">
      <header className="cafe-nearby-toolbar">
        <button
          className="cafe-icon-button"
          aria-label="음료 비교로 돌아가기"
          onClick={close}
        >
          <ArrowLeft size={22} />
        </button>
        <h1>내 주변 카페</h1>
        <button
          className="cafe-location-pill"
          ref={locationButton}
          aria-haspopup="dialog"
          onClick={() => setChangingLocation(true)}
        >
          <MapPin size={16} />
          <span>{placeLabel}</span>
          <ChevronDown size={14} />
        </button>
      </header>
      {afterHeading}
      </div>
      {located && <nav className="cafe-map-tabs" aria-label="주변 보기">
        <button aria-pressed={view === "map"} onClick={() => { setView("map"); requestAnimationFrame(() => { mapSection.current?.focus({ preventScroll: true }); mapSection.current?.scrollIntoView?.({ block: "start", behavior: "auto" }); }); }}>
          지도
        </button>
        <button aria-pressed={view === "list"} onClick={() => { setView("list"); requestAnimationFrame(() => { branchList.current?.focus({ preventScroll: true }); branchList.current?.scrollIntoView?.({ block: "start", behavior: "auto" }); }); }}>
          목록
        </button>
      </nav>}
      {located && <div className="cafe-nearby-map-pair" ref={mapSection} tabIndex={-1} hidden={view !== "map"}>
        <CafeNearbyMap
          showContext={false}
          visible={view === "map"}
          stores={mapStores}
          selectedStoreKey={selectedStoreKey}
          onSelect={store => selectStore(store, sharedRecipes ? "pin" : "card")}
          onRecenter={() => setSelectedStoreKey(undefined)}
          limited={result?.coverage.status === "LIMITED"}
          status={status}
        />
        {mapStores.find(store => store.storeKey === selectedStoreKey) && (() => {
          const store = mapStores.find(store => store.storeKey === selectedStoreKey)!;
          return <div className="cafe-map-selected-store"><strong>{store.displayName}</strong><p>{store.distanceM.toLocaleString('ko-KR')}m · 브랜드 메뉴 · 지점 판매 미확인</p>{lacksDrinks(store.brandSlug) ? <p className="cafe-note">음료 영양정보 준비 중</p> : <Link onClick={onOpenDrink} to={`/cafe?${new URLSearchParams({ brand: store.brandSlug, view: 'compare' })}`}>이 브랜드 음료 보기</Link>}</div>;
        })()}
      </div>}
      {sharedRecipes && onFiltersChange && <div className="cafe-result-sort"><CafeSortControls filters={filters} nearby defaultRelevance onChange={onFiltersChange} /></div>}
      {sharedRecipes && milkGrouped && <CafeMilkNavigation />}
      {sharedRecipes && milkGrouped && <CafeNearbyNativeMilkResults filters={filters} position={position} radiusKm={radiusKm} onOpen={onOpenDrink} />}
      {sharedRecipes && milkGrouped && !result && <CafeMilkBrandResults filters={filters} nearby rows={[]} basis={filters.basis ?? "serving"} page={requestedRecipePage} size={recipeSize} onPage={changeRecipePage} />}
      {sharedRecipes && result && (nearbyRecipes.rows.length > 0 || milkGrouped) && <section className="cafe-nearby-recipes" aria-label="주변 음료 비교">
        <ResultRows filters={filters} nearby page={requestedRecipePage} size={recipeSize} onPage={changeRecipePage} rows={milkGrouped ? comparableRecipes : recipeRows} menuTotal={milkGrouped ? undefined : recipeMenus.length} temperatureCards={temperatureCards} temperatureControl={temperatureControl} minimumRows={comparableRecipes} basis={filters.basis ?? "serving"} total={comparableRecipes.length} rankOffset={milkGrouped ? 0 : recipePage * recipeSize} onOpen={onOpenDrink}
          scope={result.comparisonScope === "ALL_ELIGIBLE_NEARBY_RECIPES" ? `반경 ${radiusKm === 0.5 ? "500m" : `${radiusKm}km`} 내 조건 일치 매장 브랜드의 전체 레시피 · 매장 중복 제외 · 판매 여부 미확인` : "현재 불러온 주변 매장 브랜드의 확인 가능한 레시피 · 일부 후보 · 판매 여부 미확인"}
          renderDetails={({ drink }) => {
            const branch = drink && nearbyRecipes.nearest.get(drink.brandSlug);
            return branch && <div className="cafe-recipe-nearest"><span>{branch.displayName} · {branch.distanceM.toLocaleString("ko-KR")}m · 브랜드 메뉴 · 지점 판매 미확인</span><button type="button" aria-label={`${branch.displayName} 지도에서 보기`} onClick={() => selectStore(branch, "map")}>지도에서 보기</button></div>;
          }} />
        {!milkGrouped && <nav className="cafe-pagination" aria-label="주변 음료 페이지">
          <button disabled={recipePage === 0} onClick={() => changeRecipePage(recipePage - 1)}>이전</button>
          <span>{recipePage + 1} / {Math.max(1, Math.ceil(recipeMenus.length / recipeSize))}</span>
          <button disabled={(recipePage + 1) * recipeSize >= recipeMenus.length} onClick={() => changeRecipePage(recipePage + 1)}>다음</button>
        </nav>}
      </section>}
      {!position && (
        <div className="cafe-empty-state">
          <MapPin size={30} />
          <p>어느 동네 카페를 찾아볼까요?</p>
          <button onClick={() => setChangingLocation(true)}>
            지역 선택하기
          </button>
        </div>
      )}
      {located && !sharedRecipes && <div
        className="cafe-nearby-quick-sort"
        role="group"
        aria-label="주변 빠른 정렬"
      >
        {sortOptions.map((option) => (
          <button
            key={option.value}
            aria-pressed={sort === option.value && direction === "asc"}
            onClick={() => changeSort(option.value)}
          >
            {option.label}
          </button>
        ))}
      </div>}
      <ol
        ref={branchList}
        tabIndex={-1}
        className="cafe-nearby-branch-list"
        id="cafe-nearby-branch-list"
        aria-label="주변 매장 목록"
      >
        {mapStores.slice(0, visibleBranches).map((branch) => (
          <li key={branch.storeKey}>
            <button
              aria-pressed={selectedStoreKey === branch.storeKey}
              ref={(node) => {
                if (node) branchButtons.current.set(branch.storeKey, node);
                else branchButtons.current.delete(branch.storeKey);
              }}
              onClick={() => {
                selectStore(branch, "map");
              }}
            >
              <span className="cafe-branch-number">
                {mapNumbers.get(branch.storeKey)}
              </span>
              <CafeBrandBadge slug={branch.brandSlug} name={branch.brandName} />
              <span>
                <strong>{branch.displayName}</strong>
                <small>
                  {branch.distanceM >= 1000
                    ? `${(branch.distanceM / 1000).toFixed(1)}km`
                    : `${branch.distanceM}m`}{" "}
                  · {branch.address}
                </small>
                {hasDrinkCriteria && <small>브랜드 메뉴 · 지점 판매 미확인</small>}
              </span>
              <ChevronRight size={18} />
            </button>
            {lacksDrinks(branch.brandSlug)
              ? <p className="cafe-branch-drinks cafe-branch-drinks--pending">음료 영양정보 준비 중</p>
              : <Link className="cafe-branch-drinks" onClick={onOpenDrink} to={`/cafe?${new URLSearchParams({ brand: branch.brandSlug, view: 'compare' })}`}>{branch.brandName} 음료 보기</Link>}
            {selectedStoreKey === branch.storeKey && (
              <div className="cafe-branch-expanded">
                <a
                  href={`https://map.naver.com/p/search/${encodeURIComponent(branch.displayName)}`}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  매장 정보 · 길찾기 ↗
                </a>
                <a
                  href={googleMapsDirectionsUrl({
                    title: branch.displayName,
                    latitude: branch.latitude,
                    longitude: branch.longitude,
                  })}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  길찾기 ↗
                </a>
                {!sharedRecipes && groups.find((group) => group.brandSlug === branch.brandSlug)
                  ?.selectedDrink && (
                  <Link
                    onClick={onOpenDrink}
                    to={`/cafe/drinks/${groups.find((group) => group.brandSlug === branch.brandSlug)!.selectedDrink!.drinkKey}?basis=${filters.basis ?? "serving"}`}
                    state={{
                      returnTo: routeLocation.pathname + routeLocation.search,
                    }}
                  >
                    선택 음료 영양정보 ›
                  </Link>
                )}
                {hasDrinkCriteria && !sharedRecipes &&
                  (() => {
                    const group = groups.find(
                      (group) => group.brandSlug === branch.brandSlug,
                    );
                    return group?.selectedDrink ? (
                      <>
                        <div className="cafe-branch-nutrition">
                          {(["sugar", "caffeine", "kcal"] as const).map(
                            (metric) => {
                              const value = cafeMetric(
                                group.selectedDrink!,
                                metric,
                                filters.basis ?? "serving",
                              );
                              return (
                                <span
                                  key={metric}
                                  className={`cafe-metric-cell--${metric}`}
                                >
                                  {metricNames[metric]}{" "}
                                  <strong>
                                    {value.amount}
                                    {value.unit}
                                  </strong>
                                </span>
                              );
                            },
                          )}
                        </div>
                        {cafeKnownMilkLabel(group.selectedDrink) && <p className="cafe-note">{cafeKnownMilkLabel(group.selectedDrink)}</p>}
                        {cafeResultMatchLabel(group.selectedDrink) && <p className="cafe-note">{cafeResultMatchLabel(group.selectedDrink)}</p>}
                        <CafeCompareToggle drink={group.selectedDrink} basis={filters.basis} />
                        <details>
                          <summary>ICE/HOT · 사이즈별 레시피 {group.variants.length}개</summary>
                          {group.variants.map((drink) => (
                            <button
                              key={drink.drinkKey}
                              aria-pressed={
                                group.selectedDrink?.drinkKey === drink.drinkKey
                              }
                              onClick={() => {
                                onSelectionChange?.(
                                  group.brandSlug,
                                  drink.drinkKey,
                                );
                                setQuickSelections((value) => ({
                                  ...value,
                                  [quickSelectionKey]: {
                                    ...value[quickSelectionKey],
                                    [group.brandSlug]: drink.drinkKey,
                                  },
                                }));
                              }}
                            >
                              {drink.menuName} · {drink.temperature} ·{" "}
                              {drink.sizeLabel} · {cafeKnownMilkLabel(drink) && `${cafeKnownMilkLabel(drink)} · `}{(["sugar", "caffeine", "kcal"] as const).map(metric => { const value = cafeMetric(drink, metric, filters.basis ?? "serving"); return `${metricNames[metric]} ${value.amount}${value.unit ?? ""}`; }).join(" · ")}
                            </button>
                          ))}
                        </details>
                      </>
                    ) : (
                      <p role="status">
                        {pending
                          ? "영양정보를 불러오는 중…"
                          : "이 매장의 비교할 영양정보가 없습니다."}
                      </p>
                    );
                  })()}
              </div>
            )}
          </li>
        ))}
      </ol>
      {mapStores.length > visibleBranches && (
        <button
          className="cafe-more-stores"
          onClick={() => setVisibleBranches((value) => value + 5)}
        >
          매장 더 보기 ({mapStores.length - visibleBranches}곳)
        </button>
      )}
      {!changingLocation && message && (
        <p className="cafe-note" role="status">
          {message}
        </p>
      )}
      {position && status && (
        <p role={error ? "alert" : "status"} className="cafe-note">
          {status}
          {error && (
            <button
              onClick={() =>
                setPosition((value) => (value ? { ...value } : null))
              }
            >
              다시 시도
            </button>
          )}
        </p>
      )}
      {hasDrinkCriteria && !sharedRecipes && (
        <details className="cafe-nearby-comparison">
          <summary>
            {activeDrinkName ?? filters.q ?? "선택 음료"} · 영양 비교와 조건
          </summary>
          {!onRequestDrinkSearch && <button
            onClick={() => setChoosingDrink(sort === "distance" ? "sugar" : sort)}
          >비교 음료 변경</button>}
          <div className="cafe-nearby-secondary-controls">
            <label>
              온도
              <select
                aria-label="주변 비교 온도"
                value={filters.temperature ?? ""}
                onChange={(event) =>
                  onFiltersChange?.({
                    temperature: event.target.value || undefined,
                  })
                }
              >
                <option value="">ICE/HOT</option>
                <option value="ICE">ICE</option>
                <option value="HOT">HOT</option>
              </select>
            </label>
            <label>
              영양 기준
              <select
                aria-label="주변 영양 기준"
                value={filters.basis ?? "serving"}
                onChange={(event) =>
                  onFiltersChange?.({
                    basis: event.target.value as "serving" | "100ml",
                  })
                }
              >
                <option value="serving">1회 제공량</option>
                <option value="100ml">100ml</option>
              </select>
            </label>
          </div>
          <CafeComparisonSummary
            comparison={cafeComparison(
              comparisonRows,
              filters.basis ?? "serving",
            )}
            basis={filters.basis ?? "serving"}
            showMax={showMax}
            onShowMax={setShowMax}
            scope={result?.comparisonScope === "ALL_ELIGIBLE_NEARBY_RECIPES" ? `반경 ${radiusKm === 0.5 ? "500m" : `${radiusKm}km`} 내 조건 일치 매장 브랜드의 전체 레시피 · 매장 중복 제외 · 판매 여부 미확인` : "현재 불러온 주변 매장 브랜드의 확인 가능한 레시피 · 일부 후보 · 판매 여부 미확인"}
            total={new Set(comparisonRows.map(row => row.drinkKey)).size}
          />
        </details>
      )}
      {result && (
        <details className="cafe-nearby-evidence">
          <summary>검색 범위 · 매장 출처</summary>
          <p>
            반경 {radiusKm === 0.5 ? "500m" : `${radiusKm}km`} ·{" "}
            {position?.kind === "CURRENT" ? "현재 위치" : `${placeLabel} 중심`}{" "}
            · 직선거리 기준
          </p>
          <p>
            {result.totalStores == null ? "매장 수 확인 불가" : `매장 ${result.totalStores}곳`} · 브랜드{" "}
            {result.matchedBrands}개
          </p>
          {result.coverage.status !== "SUPPORTED" && (
            <p>
              {
                (
                  {
                    STALE: "갱신이 지연된 자료입니다.",
                    LIMITED: "검색 범위에 매장이 많아 일부만 표시합니다.",
                    UNSUPPORTED: "지원하지 않는 지역입니다.",
                  } as Record<string, string>
                )[result.coverage.status]
              }
            </p>
          )}
          {!!result.nearbyStoresWithoutNutrition && (
            <p>영양정보 없는 매장 {result.nearbyStoresWithoutNutrition}곳</p>
          )}
          <p>매장 판매 여부는 방문 전에 확인해 주세요.</p>
          <a
            href="https://www.data.go.kr/data/15012005/openapi.do"
            target="_blank"
            rel="noopener noreferrer"
          >
            매장 출처: {result.storeSource} ↗
          </a>
          <p>
            자료 기준일 {result.storeSourceAsOf ?? "미제공"} · 수집일{" "}
            {result.storeFetchedAt.slice(0, 10)}
          </p>
          {result.supplementSources?.map((source) => (
            <p key={source.sourceId}>
              <a href={source.url} target="_blank" rel="noopener noreferrer">
                {source.label} ↗
              </a>{" "}
              · {source.sourceAsOf}
            </p>
          ))}
        </details>
      )}
      {choosingDrink && (
        <CafeSheet
          title="비교할 음료 선택"
          close={() => setChoosingDrink(null)}
        >
          <p className="cafe-note">
            영양정보를 비교할 음료를 먼저 선택해 주세요.
          </p>
          <form
            className="cafe-search"
            onSubmit={(event) => event.preventDefault()}
          >
            <Search size={20} />
            <label className="cafe-sr-only" htmlFor="cafe-nearby-drink">
              음료 검색
            </label>
            <input
              id="cafe-nearby-drink"
              placeholder="음료 이름 검색"
              value={drinkQuery}
              onChange={(event) => setDrinkQuery(event.target.value)}
              onCompositionStart={() => setComposing(true)}
              onCompositionEnd={() => setComposing(false)}
            />
          </form>
          <div className="cafe-locality-results">
            {names.data?.map((name) => (
              <button
                key={name.drinkName}
                onClick={() => {
                  setChosenName(name.brandSlug ? "" : name.drinkName);
                  setSort(choosingDrink);
                  onFiltersChange?.({
                    q: name.brandSlug ? undefined : name.drinkName,
                    drinkName: undefined,
                    sizeLabel: undefined,
                    brand: name.brandSlug ? [name.brandSlug] : [],
                    sort: choosingDrink as CafeFilters["sort"],
                    nearbySort: undefined,
                    priorities: [`${choosingDrink}:asc`],
                  });
                  setChoosingDrink(null);
                }}
              >
                {name.drinkName}
                <ChevronRight size={18} />
              </button>
            ))}
          </div>
        </CafeSheet>
      )}
      {changingLocation && (
        <CafeSheet title="검색 위치 선택" close={dismissLocation}>
          <form
            className="cafe-location-search cafe-search"
            onSubmit={(event) => event.preventDefault()}
          >
            <Search size={20} />
            <label className="cafe-sr-only" htmlFor="cafe-place-query">
              지역 검색
            </label>
            <input
              id="cafe-place-query"
              type="search"
              placeholder="시·군·구 또는 읍·면·동 검색"
              value={locationQuery}
              onChange={(event) => setLocationQuery(event.target.value)}
            />
          </form>
          <button
            className="cafe-current-location"
            onClick={locate}
            disabled={locating}
          >
            <LocateFixed size={20} />
            {locating ? "현재 위치 확인 중…" : "현재 위치 사용"}
          </button>
          {message && (
            <p role="status" className="cafe-note">
              {message}
            </p>
          )}
          <div className="cafe-locality-results" aria-label="지역 검색 결과">
            {localities.isFetching && <p role="status">지역을 찾는 중…</p>}
            {localities.data?.map((place) => (
              <button key={place.code} onClick={() => choosePlace(place)}>
                <MapPin size={18} />
                <span>
                  <strong>{place.name}</strong>
                  <small>
                    {[place.province, place.district].filter(Boolean).join(" ")}
                  </small>
                </span>
                <ChevronRight size={18} />
              </button>
            ))}
            {locationSearch &&
              !localities.isFetching &&
              !localities.data?.length && (
                <p role="status">
                  일치하는 지역이 없습니다. 시·군·구나 동 이름을 입력해 주세요.
                </p>
              )}
            {localities.isError && (
              <p role="alert">
                지역을 불러오지 못했습니다.{" "}
                <button onClick={() => void localities.refetch()}>
                  다시 시도
                </button>
              </p>
            )}
          </div>
          <fieldset className="cafe-location-radius">
            <legend>검색 반경</legend>
            {[0.5, 1, 3].map((radius) => (
              <button
                key={radius}
                aria-pressed={radiusKm === radius}
                onClick={() => {
                  setRadius(radius);
                  setPage(0);
                }}
              >
                {radius === 0.5 ? "500m" : `${radius}km`}
              </button>
            ))}
          </fieldset>
          <p className="cafe-note">
            지역 중심에서 가까운 매장을 찾습니다. 위치는 이 탭을 이용하는 동안만
            유지합니다.
          </p>
        </CafeSheet>
      )}
    </section>
  );
}
