import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Link, useLocation, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  fetchCafeDrinks,
  fetchCafeDrinkNames,
  fetchCafeShortcuts,
} from "../../api/rankingApi";
import type { CafeDrink, CafeFilters } from "../../api/rankingApi";
import CafeNearby from "./CafeNearby";
import CafeCompactRows from "./CafeCompactRows";
import { CafeIcon, CafeCup } from "./CafeArt";
import { useCafeDesktop } from "./useCafeDesktop";
import { useCafeSavedSearches } from "./cafeSavedSearches";
import { saveNearbyOptIn } from "./cafeNearbyPreferences";
import { readCafeFilters, writeCafeFilters } from "./cafeUrl";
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
  MapPin,
  ChevronRight,
  ChevronDown,
  Heart,
} from "lucide-react";
import CafeHomeCuration from "./CafeHomeCuration";
import {
  cafeShortcutFallback,
  resolveCafeShortcut,
  countCommittedCafeShortcut,
  millisecondsUntilNextCafeDay,
} from "./cafeShortcuts";
import { cafeResultPositions } from "./cafeComparison";

// Private coordinates never enter URLs, persistent storage, or this detail-return state.
let detailReturn:
  { context: string; choices: Record<string, string> } | undefined;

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
  const [params, setParams] = useSearchParams();
  const [comparisonFiltersOpen, setComparisonFiltersOpen] = useState(false);
  const location = useLocation();
  const identity = location.pathname + location.search;
  const filters = useMemo(() => readCafeFilters(params), [params]);
  const [scope, setScope] = useState(() =>
    ["home", "compare"].includes(params.get("view") ?? "")
      ? false
      : params.get("view") === "nearby",
  );
  useEffect(() => {
    setScope(params.get("view") === "nearby");
  }, [params]);
  const [requestedLocation, setRequestedLocation] = useState(
    params.get("view") === "nearby",
  );
  const searchInput = useRef<HTMLInputElement>(null);
  const [editingSearch, setEditingSearch] = useState(
    params.get("view") === "compare" && !params.get("q"),
  );
  const savedSearches = useCafeSavedSearches();
  const savedHref = `/cafe?${writeCafeFilters(filters)}`;
  const searchIsSaved = savedSearches.saved.some(
    (item) => item.href === savedHref,
  );
  const [text, setText] = useState(filters.q ?? "");
  const [nameQuery, setNameQuery] = useState(filters.q ?? "");
  const composing = useRef(false);
  const typingHistory = useRef({ editing: false, pushed: false });
  const resultsRef = useRef<HTMLElement>(null);
  const scrollSelection = useRef<string | null>(null);
  const [searchFocused, setSearchFocused] = useState(false);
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
  const filterParams = (next: CafeFilters) => {
    const value = writeCafeFilters(next);
    if (params.get("recipe") && next.q === filters.q)
      value.set("recipe", params.get("recipe")!);
    if (params.get("view"))
      value.set(
        "view",
        params.get("view") === "home" ? "compare" : params.get("view")!,
      );
    return value;
  };
  const update = (patch: Partial<CafeFilters>, replace = false) =>
    setParams(filterParams({ ...filters, ...patch, page: 0 }), { replace });
  const latest = useRef({ filters, setParams, view: params.get("view") });
  useEffect(() => {
    latest.current = { filters, setParams, view: params.get("view") };
  }, [filters, setParams, params]);
  // URL changes from chips/back navigation restore the input. Ordinary typing stays uninterrupted.
  useEffect(() => {
    setText(filters.q ?? "");
  }, [filters.q]);
  useEffect(() => {
    if (ime) return;
    const timer = setTimeout(() => {
      const q = text.trim();
      setNameQuery(q);
      if (q !== (latest.current.filters.q ?? "")) {
        const next = writeCafeFilters({
          ...latest.current.filters,
          q: q || undefined,
          drinkName: undefined,
          page: 0,
        });
        if (latest.current.view)
          next.set(
            "view",
            latest.current.view === "home" ? "compare" : latest.current.view,
          );
        latest.current.setParams(next, {
          replace: typingHistory.current.pushed,
        });
      }
      if (q !== (latest.current.filters.q ?? ""))
        typingHistory.current.pushed = true;
    }, 250);
    return () => clearTimeout(timer);
  }, [text, ime]);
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
  const names = useQuery({
    queryKey: ["cafe", "names", nameQuery],
    queryFn: () => fetchCafeDrinkNames(nameQuery),
    staleTime: 300000,
    enabled: !ime,
  });
  const hasCriteria = !!(
    filters.q ||
    filters.group ||
    filters.brand?.length ||
    filters.temperature ||
    filters.caffeine ||
    filters.caffeineStatus?.length ||
    filters.maxSugar !== undefined ||
    filters.maxCaffeine !== undefined ||
    filters.maxKcal !== undefined ||
    filters.sizeLabel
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
  const matchesScope = (drink: CafeDrink) =>
    filters.match === "exact"
      ? drink.matchType === "EXACT"
      : filters.match === "similar"
        ? drink.matchType === "SIMILAR"
        : true;
  const candidates = baseCandidates.flatMap((brand) => {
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
  const allRows = useMemo(() => {
    const rows = candidates.map(
      (brand) =>
        brand.variants.find(
          (drink) => drink.drinkKey === selection[brand.brandSlug],
        ) ?? brand.representative,
    );
    const matchOrder = { EXACT: 0, SIMILAR: 1, RELATED: 2 };
    const relevanceFirst = !filters.sort && !filters.priorities?.length;
    return rows.sort((a, b) => {
      const tier = relevanceFirst
        ? (a.matchType ? matchOrder[a.matchType] : 3) -
          (b.matchType ? matchOrder[b.matchType] : 3)
        : 0;
      return tier || compareCafeRows(a, b, basis, priorities);
    });
  }, [
    candidates,
    selection,
    basis,
    priorities,
    filters.sort,
    filters.priorities,
  ]);
  const page = filters.page ?? 0;
  const size = filters.size ?? 20;
  const visibleRows = allRows;
  const matchCounts = {
    all: baseCandidates.length,
    exact: baseCandidates.filter((brand) =>
      brand.variants.some((row) => row.matchType === "EXACT"),
    ).length,
    similar: baseCandidates.filter((brand) =>
      brand.variants.some((row) => row.matchType === "SIMILAR"),
    ).length,
  };
  const pageRows = visibleRows.slice(page * size, (page + 1) * size);
  const nearbyFilters = useMemo(() => ({ ...filters, page: 0 }), [filters]);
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
      !commit ||
      commit.query !== filters.q ||
      !catalogue.isSuccess ||
      !catalogue.data.content.length
    )
      return;
    const term = resolveCafeShortcut(commit.query, shortcutEntries);
    if (term) countCommittedCafeShortcut(term, commit.action);
    setCommit(null);
  }, [commit, filters.q, catalogue.isSuccess, catalogue.data, shortcutEntries]);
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
    setEditingSearch(false);
    scrollSelection.current = q;
    setCommit({ query: q, action });
    setText(q);
    setNameQuery(q);
    update({ q, drinkName: undefined });
  };
  const chooseScope = (checked: boolean) => {
    setScope(checked);
    saveNearbyOptIn(checked);
    if (!checked) {
      const next = filters.priorities?.filter(
        (value) => !value.startsWith("distance:"),
      );
      const [metric, direction] = next?.[0]?.split(":") ?? [];
      const query = writeCafeFilters({
        ...filters,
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
      const query = writeCafeFilters({ ...filters, page: 0 });
      query.set("view", "nearby");
      setParams(query);
      setRequestedLocation(true);
      onNearbyOpen?.();
    }
  };
  const remember = () => {
    detailReturn = { context, choices };
  };
  const chips =
    searchFocused && !ime && text.trim() && nameQuery === text.trim()
      ? (names.data ?? []).slice(0, 3)
      : [];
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
                {catalogue.data?.brandCounts?.map((item) => (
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
              {catalogue.data?.brandCounts?.map((brand) => (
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
                setScope(false);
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
                  setEditingSearch((value) => desktop || !value);
                  if (desktop) searchInput.current?.focus();
                }}
              >
                {filters.q ?? "조건별 음료"} 비교
              </button>
            </h1>
            <button
              className="cafe-search-heart"
              aria-label={searchIsSaved ? "이 검색 찜 해제" : "이 검색 찜하기"}
              aria-pressed={searchIsSaved}
              onClick={() =>
                savedSearches.toggle({
                  query: filters.q ?? "조건별 음료",
                  href: savedHref,
                })
              }
            >
              <Heart size={24} fill={searchIsSaved ? "currentColor" : "none"} />
            </button>
          </header>
        ) : (
          <section className="cafe-home-intro">
            <HomeHeading>카페 음료, 한눈에 비교하세요</HomeHeading>
            <p>
              당류 · 카페인 · 칼로리를 여러 카페에서
              <br />
              쉽고 빠르게 비교할 수 있어요
            </p>
          </section>
        ))}
      {!scope && (!hasCriteria || editingSearch || desktop) && (
        <div className="cafe-search-scope">
          <form
            role="search"
            className="cafe-search cafe-search--inline-scope"
            onSubmit={(event) => {
              event.preventDefault();
              if (!composing.current) choose(text.trim(), "SEARCH");
            }}
          >
            <CafeIcon kind="search" />
            <label className="cafe-sr-only" htmlFor="cafe-canonical-search">
              메뉴 검색
            </label>
            <input
              ref={searchInput}
              id="cafe-canonical-search"
              type="search"
              value={text}
              placeholder="음료명 검색 (예: 연유라떼)"
              onFocus={() => {
                setEditingSearch(true);
                setSearchFocused(true);
                typingHistory.current = { editing: true, pushed: false };
              }}
              onBlur={(event) => {
                if (!event.relatedTarget?.closest(".cafe-suggestions"))
                  setSearchFocused(false);
                typingHistory.current.editing = false;
              }}
              onChange={(event) => {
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
                if (
                  event.key === "Enter" &&
                  (event.nativeEvent.isComposing || composing.current)
                )
                  event.preventDefault();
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
        </div>
      )}

      {!hasCriteria && !scope && desktop && <div className="cafe-home-art" aria-hidden="true"><CafeCup name="카페라떼" eager /></div>}
      {!hasCriteria && !scope && (
        <>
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
        </>
      )}
      {!!chips.length && (
        <div className="cafe-suggestions">
          <nav className="cafe-quick-chips" aria-label="음료명 자동완성">
            {chips.map((name) => (
              <button
                key={name.drinkName}
                onClick={() => {
                  setEditingSearch(false);
                  setSearchFocused(false);
                  setCommit({ query: text.trim(), action: "SEARCH" });
                  update({ q: text.trim(), drinkName: name.drinkName });
                }}
              >
                {name.drinkName}
                {name.matchType && (
                  <small>
                    {" "}
                    ·{" "}
                    {name.matchType === "EXACT"
                      ? "정확히 일치"
                      : name.matchType === "SIMILAR"
                        ? "유사"
                        : "연관"}
                  </small>
                )}
              </button>
            ))}
          </nav>
        </div>
      )}
      {hasCriteria && !scope && (
        <div
          className="cafe-match-controls"
          role="group"
          aria-label="검색 일치 범위"
        >
          {(
            [
              { value: "all", label: "전체" },
              { value: "exact", label: "정확히 일치" },
              { value: "similar", label: "유사 메뉴" },
            ] as const
          ).map((option) => (
            <button
              key={option.value}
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
        </>
      )}
      {!scope && hasCriteria && comparisonControls}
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
                onFiltersChange={update}
                selectionError={catalogue.isError}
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
                quickRanking={
                  filters.nearbySort === "distance" ||
                  (!filters.sort && !filters.priorities?.length)
                    ? "distance"
                    : sort
                }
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
          ) : !visibleRows.length ? (
            <div className="cafe-empty-state" role="status">
              <CafeIcon kind="search" />
              <h2>조건에 맞는 음료가 없습니다.</h2>
              <p>다른 음료 이름이나 조금 더 넓은 조건으로 찾아보세요.</p>
              <button
                onClick={() => {
                  setEditingSearch(true);
                  requestAnimationFrame(() => searchInput.current?.focus());
                }}
              >
                검색어 수정
              </button>
              <button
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
                  })
                }
              >
                상세 조건 초기화
              </button>
              <nav className="cafe-quick-chips" aria-label="다른 음료 추천">
                {shortcutEntries.slice(0, 3).map((term) => (
                  <button key={term.key} onClick={() => choose(term.query)}>
                    {term.label}
                  </button>
                ))}
              </nav>
            </div>
          ) : (
            <>
              <CafeCompactRows
                collapseDetails
                rankOffset={page * size}
                beforeCards={
                  <div className="cafe-result-sort">
                    <CafeSortControls
                      filters={filters}
                      nearby={false}
                      onChange={update}
                    />
                  </div>
                }
                onOpen={remember}
                rows={pageRows}
                minimumRows={visibleRows}
                scope={
                  catalogue.data &&
                  catalogue.data.totalElements > candidates.length
                    ? "현재 필터 · 불러온 레시피만 비교"
                    : "브랜드당 선택 메뉴 1개 · 전체 페이지"
                }
                basis={basis}
                renderDetails={(entry) => {
                  const brand = candidates.find(
                    (item) => item.brandSlug === entry.brandSlug,
                  )!;
                  return (
                    <>
                      {brand.menus.length > 1 ? (
                        <label className="cafe-matching-menu">
                          이 카페의 일치 메뉴
                          <select
                            aria-label={`${entry.brandName} 일치 메뉴`}
                            value={
                              brand.menus.find((menu) =>
                                menu.variants?.some(
                                  (drink) =>
                                    drink.drinkKey ===
                                    selection[entry.brandSlug],
                                ),
                              )?.representative.drinkKey ??
                              brand.representative.drinkKey
                            }
                            onChange={(event) => {
                              setChoices({
                                context,
                                choices: {
                                  ...choices,
                                  [entry.brandSlug]: event.target.value,
                                },
                              });
                              update({ page: 0 });
                            }}
                          >
                            {brand.menus.map((menu) => (
                              <option
                                key={menu.representative.drinkKey}
                                value={menu.representative.drinkKey}
                              >
                                {menu.representative.menuName}
                              </option>
                            ))}
                          </select>
                        </label>
                      ) : null}
                      {brand.variants.length > 1 && (
                        <label className="cafe-matching-menu">
                          레시피 선택
                          <select
                            aria-label={`${entry.brandName} 레시피 선택`}
                            value={selection[entry.brandSlug]}
                            onChange={(event) => {
                              setChoices({
                                context,
                                choices: {
                                  ...choices,
                                  [entry.brandSlug]: event.target.value,
                                },
                              });
                              update({ page: 0 });
                            }}
                          >
                            {brand.variants.map((drink) => (
                              <option
                                key={drink.drinkKey}
                                value={drink.drinkKey}
                              >
                                {drink.menuName} ·{" "}
                                {drink.temperature ?? "온도 미표시"} ·{" "}
                                {drink.sizeLabel ?? "사이즈 미표시"}
                                {drink.caffeineStatus === "DECAF"
                                  ? " · 디카페인"
                                  : ""}
                              </option>
                            ))}
                          </select>
                        </label>
                      )}
                    </>
                  );
                }}
              />
              {advancedControls}
              <button
                className="cafe-secondary-nearby"
                onClick={() => chooseScope(true)}
              >
                <MapPin size={18} />이 음료를 주변 카페에서 찾기
              </button>
              <nav className="cafe-pagination" aria-label="빠른 비교 페이지">
                <button
                  disabled={!page}
                  onClick={() =>
                    setParams(filterParams({ ...filters, page: page - 1 }))
                  }
                >
                  이전
                </button>
                <span>{page + 1} 페이지</span>
                <button
                  disabled={(page + 1) * size >= visibleRows.length}
                  onClick={() =>
                    setParams(filterParams({ ...filters, page: page + 1 }))
                  }
                >
                  다음
                </button>
              </nav>
            </>
          )}
        </section>
      )}
    </section>
  );
}

/** The same condition controls move into a rail; mobile retains its focus-managed sheet. */
function ComparisonConditions({ desktop, close, children }: { desktop: boolean; close: () => void; children: ReactNode }) {
  return desktop ? <aside className="cafe-desktop-conditions" aria-label="비교 조건"><h2>비교 조건</h2>{children}</aside> : <CafeSheet title="비교 조건" close={close}>{children}</CafeSheet>;
}
