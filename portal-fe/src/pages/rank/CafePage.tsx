import { useEffect, useMemo, useRef, useState } from "react";
import {
  Link,
  Navigate,
  useLocation,
  useNavigate,
  useParams,
  useSearchParams,
} from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  Bell,
  Menu,
  Heart,
  MapPin,
  ArrowLeft,
  ExternalLink,
} from "lucide-react";
import {
  fetchCafeBrands,
  fetchCafeDrink,
  fetchCafeComparison,
  fetchCafeDrinkNames,
  fetchCafeNearbyCapability,
} from "../../api/rankingApi";
import type { CafeDrink } from "../../api/rankingApi";
import GNB from "../../components/GNB";
import Footer from "../../components/Footer";
import ThemeToggle from "../../components/ThemeToggle";
import AppInstallMenu from "../../components/shell/AppInstallMenu";
import { useHeritageSurface } from "../../hooks/useHeritageSurface";
import { useSeo } from "../../seo/useSeo";
import { CAFE_INDEX_MIN_BRANDS, TRUST_LINKS, cafeBrandPath, cafeMeta } from "../../seo/copy.mjs";
import { cafeMenuName, cafeMetric, cafeNutrientValue, formatCafeNumber, metricNames, verifiedCafeVolume, volumeLabel, weightEstimateNote } from "./cafeView";
import CafeRelatedDrinks from "./CafeRelatedDrinks";
import { readCafeFilters, writeCafeFilters } from "./cafeUrl";
import { installCafeTracking, trackCafeScreen, type CafeScreen } from "./cafeTracking";
import CafeSaved from "./CafeSaved";
import CafeQuickCompare from "./CafeQuickCompare";
import CafeLowerSugarDrinks from "./CafeLowerSugarDrinks";
import { CafeSources } from "./CafeSources";
import { cafeSourceName, cafeSurveyDate } from "./cafeSource";
import CafeCollection from "./CafeCollection";
import { useCafeFavorites } from "./cafeFavorites";
import { CafeBrandBadge, CafeCup, CafeIcon } from "./CafeArt";
import CafePopover from "./CafePopover";
import CafeFilter from "./CafeFilter";
import CafeSheet from "./CafeSheet";
import { useCafeSavedSearches } from "./cafeSavedSearches";
import { useCafeViewport } from "./useCafeViewport";
import CafeDailyReference from "./CafeDailyReference";
import { cafeMilkLabels, getCafeMilkAvailability, cafeMilkAvailabilityLabel, unavailableMilkRecipe, type CafeMilkOption } from "./cafeMilkOptions";
import { CafeCompareToggle, CafeComparisonTray } from "./CafeCompareSelection";
import "./CafePage.css";
import { useCafeDesktop } from "./useCafeDesktop";
import "./CafeDesktop.css";
const metrics = ["sugar", "caffeine", "kcal"] as const;
const variantLabel = (drink: CafeDrink) =>
  [
    drink.temperature,
    volumeLabel(drink),
    drink.caffeineStatus === "DECAF" ? "디카페인" : undefined,
  ]
    .filter(Boolean)
    .join(" · ");
export default function CafePage({
  nearbyEnabled,
  onNearbyOpen,
}: { nearbyEnabled?: boolean; onNearbyOpen?: () => void } = {}) {
  useHeritageSurface();
  const desktop = useCafeDesktop();
  const location = useLocation(),
    navigate = useNavigate();
  const pathname = location.pathname.replace(/\/+$/, "");
  const { drinkKey, drinkName, brandSlug } = useParams();
  const [params] = useSearchParams();
  const filters = useMemo(() => readCafeFilters(params), [params]);
  const root = useRef<HTMLElement>(null);
  useCafeViewport(root, location.pathname);
  const favorites = useCafeFavorites(),
    searches = useCafeSavedSearches();
  const [utility, setUtility] = useState<"updates" | "menu" | null>(null);
  const basis = filters.basis ?? "serving";
  const setBasis = (value: "serving" | "100ml") => {
    const query = new URLSearchParams(params);
    query.set("basis", value);
    navigate(`${location.pathname}?${query}`, {
      replace: true,
      state: location.state,
    });
  };
  const capability = useQuery({
    queryKey: ["cafe", "capability"],
    queryFn: fetchCafeNearbyCapability,
    retry: false,
    staleTime: 60000,
  });
  const brands = useQuery({
    queryKey: ["cafe", "brands"],
    queryFn: fetchCafeBrands,
    staleTime: 300000,
  });
  const detail = useQuery({
    queryKey: ["cafe", "drink", drinkKey],
    queryFn: () => fetchCafeDrink(drinkKey!),
    enabled: !!drinkKey,
    retry: false,
  });
  const [milkSelection, setMilkSelection] = useState<{ key: string; option: CafeMilkOption } | null>(null);
  const selectedMilk = milkSelection && milkSelection.key === drinkKey ? milkSelection.option : null;
  const milk = detail.data ? getCafeMilkAvailability(detail.data) : undefined;
  const milkReferenceKey = selectedMilk === 'lactose-free' ? milk?.lactoseFreeRecipeKey : undefined;
  const milkReference = useQuery({
    queryKey: ['cafe', 'drink', milkReferenceKey],
    queryFn: () => fetchCafeDrink(milkReferenceKey!),
    enabled: !!milkReferenceKey,
    retry: false,
  });
  const matchedMilkReference = !!detail.data && !!milkReferenceKey && milkReference.data?.drinkKey === milkReferenceKey &&
    milkReference.data.brandSlug === detail.data.brandSlug && milkReference.data.temperature === detail.data.temperature &&
    milkReference.data.sizeLabel === detail.data.sizeLabel && milkReference.data.volumeMl === detail.data.volumeMl &&
    milkReference.data.caffeineStatus === detail.data.caffeineStatus;
  const nutritionDrink = detail.data && (selectedMilk ? matchedMilkReference ? milkReference.data! : unavailableMilkRecipe(detail.data) : detail.data);
  const variants = useQuery({
    queryKey: ["cafe", "variants", detail.data?.drinkName],
    queryFn: () => fetchCafeComparison(detail.data!.drinkName!, {}),
    enabled: !!drinkKey && !!detail.data?.drinkName,
    retry: false,
  });
  const options =
    variants.data?.find((brand) => brand.brandSlug === detail.data?.brandSlug)
      ?.variants ?? (detail.data ? [detail.data] : []);
  const normalize = (name: string) =>
    name
      .replace(/아이스|따뜻한|핫|\b(?:ICE|ICED|HOT)\b/gi, "")
      .replace(/[\s()]/g, "");
  const temperatures = options
    .filter(
      (drink) =>
        drink.sizeLabel === detail.data?.sizeLabel &&
        drink.caffeineStatus === detail.data?.caffeineStatus &&
        normalize(drink.menuName) === normalize(detail.data?.menuName ?? ""),
    )
    .filter(
      (drink, index, all) =>
        all.findIndex((item) => item.temperature === drink.temperature) ===
        index,
    );
  const view = params.get("view");
  const hasCriteria = !!(
    filters.sort || filters.priorities?.some(value => !value.startsWith("distance:")) ||
    filters.q ||
    filters.drinkName ||
    filters.group ||
    filters.brand?.length ||
    filters.temperature ||
    filters.caffeine ||
    filters.maxSugar !== undefined ||
    filters.maxCaffeine !== undefined ||
    filters.maxKcal !== undefined ||
    filters.sizeLabel || filters.verifiedAlternativeMilk || filters.milkOption
  );
  const isHome =
    !drinkKey &&
    !drinkName &&
    pathname === "/cafe" &&
    !hasCriteria &&
    !["nearby", "saved", "my", "compare"].includes(view ?? "");
  // 음료 이름 주소는 같은 조건의 /cafe 검색 주소로 바뀐다. 바뀐 뒤에도 그 음료의 제목과 대표 주소를 유지한다.
  const comparedName =
    drinkName ?? (pathname === "/cafe" && !view ? filters.drinkName : undefined);
  const sortedQuery = (query: URLSearchParams) => {
    query.sort();
    return query.toString();
  };
  const comparisonChanged =
    !!comparedName &&
    sortedQuery(writeCafeFilters(filters)) !==
      sortedQuery(
        writeCafeFilters({
          ...readCafeFilters(new URLSearchParams()),
          q: comparedName,
          drinkName: comparedName,
        }),
      );
  // 여러 카페가 함께 파는 음료만 색인한다. 브랜드 수를 모르는 동안은 막지 않는다 — 기준 미만 주소는 nginx 가 먼저 noindex 를 보낸다.
  const comparedNames = useQuery({
    queryKey: ["cafe", "names", comparedName],
    queryFn: () => fetchCafeDrinkNames(comparedName!),
    enabled: !!comparedName,
    staleTime: 300000,
  });
  const comparedBrandCount = comparedNames.data
    ? (comparedNames.data.find(
        (name) => !name.brandSlug && name.drinkName === comparedName,
      )?.brandCount ?? 0)
    : CAFE_INDEX_MIN_BRANDS;
  // 브랜드 주소도 같은 조건의 /cafe 주소로 바뀐다. 브랜드 하나만 고른 목록이면 그 브랜드의 제목과 대표 주소를 쓴다.
  const listedSlug =
    brandSlug ?? (pathname === "/cafe" && !view && !comparedName && !filters.q && filters.brand?.length === 1 ? filters.brand[0] : undefined);
  // 브랜드 목록을 받기 전에는 색인을 막지 않는다 — 목록에 없는 브랜드로 밝혀지면 그때 일반 조건 주소로 본다.
  const listedBrand = listedSlug && (brands.isSuccess
    ? brands.data.some((brand) => brand.brandSlug === listedSlug) ? { slug: listedSlug, name: brands.data.find((brand) => brand.brandSlug === listedSlug)!.brandName } : undefined
    : { slug: listedSlug });
  const brandListChanged =
    !!listedSlug &&
    sortedQuery(writeCafeFilters(filters)) !==
      sortedQuery(writeCafeFilters({ ...readCafeFilters(new URLSearchParams()), brand: [listedSlug] }));
  // 색인하지 않는 화면도 탭과 방문 기록에서 구분되도록 화면 제목을 탭 제목 앞에 둔다.
  const screenTitle = drinkKey ? undefined
    : view === "nearby" ? "내 주변 카페" : view === "saved" ? "찜한 음료" : view === "my" ? "마이"
    : pathname === "/cafe/filter" ? "조건으로 찾기"
    : filters.q ? `${filters.q} 비교` : hasCriteria ? "조건별 음료 비교" : undefined;
  useSeo(
    cafeMeta({
      screen: screenTitle,
      detail: !!drinkKey,
      drinkKey,
      detailName: detail.data ? `${detail.data.brandName} ${cafeMenuName(detail.data)}` : undefined,
      drinkName: comparedName,
      brandCount: comparedBrandCount,
      brand: listedBrand || undefined,
      filtered: drinkName || brandSlug
        ? !!location.search
        : comparedName
          ? comparisonChanged
          : listedBrand
            ? brandListChanged
            : !!location.search || pathname === "/cafe/filter",
    }),
  );
  // 다른 주소로 넘기기만 하는 진입은 화면을 연 것이 아니다. 음료와 브랜드는 목록에서 확인된 뒤에 적는다.
  const passingThrough = !!brandSlug || !!drinkName || pathname === "/cafe/search" || pathname === "/cafe/results";
  const screen: CafeScreen = drinkKey ? "CAFE_DETAIL"
    : view === "nearby" ? "CAFE_NEARBY" : view === "saved" ? "CAFE_SAVED" : view === "my" ? "CAFE_MY"
    : pathname === "/cafe/filter" ? "CAFE_FILTER" : isHome ? "CAFE_HOME" : "CAFE_RESULTS";
  const screenSettled = screen === "CAFE_DETAIL" ? detail.isSuccess || detail.isError
    : screen !== "CAFE_RESULTS" || !listedSlug || brands.isSuccess || brands.isError;
  const screenRef = screen === "CAFE_DETAIL" ? detail.data?.drinkKey ?? ""
    : screen === "CAFE_RESULTS" && brands.isSuccess && listedBrand ? listedBrand.slug : "";
  useEffect(installCafeTracking, []);
  useEffect(() => {
    if (!passingThrough && screenSettled) trackCafeScreen(screen, screenRef);
  }, [passingThrough, screenSettled, screen, screenRef]);
  if (brandSlug) {
    const query = writeCafeFilters({ ...filters, brand: [brandSlug], page: 0 });
    if (view) query.set("view", view);
    return <Navigate replace to={`/cafe?${query}`} />;
  }
  if (drinkName) {
    const query = writeCafeFilters({
      ...filters,
      q: filters.q ?? drinkName,
      drinkName,
      page: 0,
    });
    if (view) query.set("view", view);
    return <Navigate replace to={`/cafe?${query}`} />;
  }
  if (pathname === "/cafe/search" || pathname === "/cafe/results")
    return <Navigate replace to={`/cafe${location.search}`} />;
  const openNearby = () => {
    const nearbyRecipe = matchedMilkReference ? milkReference.data : detail.data;
    const query = writeCafeFilters({
      ...filters,
      q: nearbyRecipe?.drinkName ?? nearbyRecipe?.menuName ?? filters.q,
      brand: nearbyRecipe ? [nearbyRecipe.brandSlug] : filters.brand,
      temperature: nearbyRecipe?.temperature ?? filters.temperature,
      sizeLabel: nearbyRecipe?.sizeLabel ?? filters.sizeLabel,
      caffeineStatus: nearbyRecipe
        ? [nearbyRecipe.caffeineStatus]
        : filters.caffeineStatus,
      basis,
    });
    if (nearbyRecipe) query.set("recipe", nearbyRecipe.drinkKey);
    query.set("view", "nearby");
    navigate(`/cafe?${query}`);
    onNearbyOpen?.();
  };
  const favoriteRecipeKey = matchedMilkReference ? milkReferenceKey! : drinkKey!;
  const context = location.state as {
    returnTo?: string;
    comparisonDrinkKey?: string;
    comparisonBasis?: string;
    extrema?: string[];
  } | null;
  const my = (
    <section className="cafe-my">
      <header className="cafe-toolbar">
        <Link className="cafe-icon-button" to="/cafe" aria-label="카페 홈으로">
          <ArrowLeft size={22} />
        </Link>
        <h1>마이</h1>
      </header>
      <div className="cafe-my-profile">
        <CafeIcon kind="cup" />
        <h2>내 취향의 음료 모음</h2>
        <p>로그인 없이 이 기기에 모아두세요.</p>
      </div>
      <nav className="cafe-utility-links">
        <Link to="/cafe?view=saved">
          찜한 음료 <span>{favorites.saved.length}개 ›</span>
        </Link>
        <button onClick={() => setUtility("updates")}>
          영양정보 업데이트 · 출처 <span>›</span>
        </button>
      </nav>
      <section className="cafe-saved-searches">
        <h2>찜한 검색</h2>
        {!searches.saved.length ? (
          <p className="cafe-note">
            검색 결과의 하트를 누르면 다시 쉽게 찾을 수 있어요.
          </p>
        ) : (
          searches.saved.map((item) => (
            <div key={item.href}>
              <Link to={item.href}>{item.query} 비교 ›</Link>
              <button
                className="cafe-icon-button"
                aria-label={`${item.query} 검색 찜 해제`}
                onClick={() => searches.toggle(item)}
              >
                <Heart size={20} fill="currentColor" />
              </button>
            </div>
          ))
        )}
      </section>
      <section className="cafe-my-settings">
        <h2>화면 · 앱 설정</h2>
        <div>
          <span>테마 변경</span>
          <ThemeToggle />
        </div>
        <div>
          <span>앱 설치</span>
          <AppInstallMenu />
        </div>
        <p className="cafe-note">
          찜과 검색만 이 기기에 저장합니다. 선택 위치는 현재 탭에서만
          유지합니다.
        </p>
      </section>
    </section>
  );
  const activeView = view ?? (hasCriteria || drinkKey || pathname === "/cafe/filter" ? "compare" : "home");
  const desktopItems = [
    { view: "compare", label: "음료 비교" },
    { view: "nearby", label: "내 주변" },
    { view: "saved", label: "찜" },
    { view: "my", label: "마이" },
  ].map((item) => {
    const query = new URLSearchParams(params);
    query.set("view", item.view);
    return { label: item.label, to: `/cafe?${query}`, current: activeView === item.view };
  });
  return (
    <>
      {desktop && <a className="cafe-skip-link" href="#cafe-main" onClick={(event) => { event.preventDefault(); root.current?.focus({ preventScroll: true }); }}>본문 바로가기</a>}
      {desktop && (
        <GNB
          showProfileLinks={false}
          pageLabel="카페"
          serviceHome={{ label: "카페 음료 비교", to: "/cafe", current: activeView === "home" }}
          items={desktopItems}
          serviceActions={
            <button type="button" className="gnb-search-btn" aria-label="영양정보 업데이트" onClick={() => setUtility("updates")}>
              <Bell size={22} />
            </button>
          }
        />
      )}
    <main
      id="cafe-main"
      tabIndex={-1}
      className={`cafe-page ${isHome ? "cafe-landing" : ""} ${drinkKey ? "cafe-detail-page" : ""} ${view === "nearby" ? "cafe-map-page" : ""}`}
      ref={root}
    >
      {!desktop && <nav className="cafe-desktop-nav" aria-label="카페 메뉴">
        {[
          { view: "home", label: "홈" },
          { view: "compare", label: "음료 비교" },
          { view: "nearby", label: "내 주변" },
          { view: "saved", label: "찜" },
          { view: "my", label: "마이" },
        ].map((item) => {
          const query = writeCafeFilters(item.view === "home" ? {} : filters);
          query.set("view", item.view);
          return (
            <Link
              key={item.view}
              to={`/cafe?${query}`}
              aria-current={activeView === item.view ? "page" : undefined}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>}
      {pathname === "/cafe/filter" ? (
        <CafeFilter filters={filters} />
      ) : drinkKey ? (
        <section className="cafe-detail" aria-label="음료 상세">
          <header className="cafe-toolbar">
            <button
              className="cafe-icon-button"
              aria-label={context?.returnTo ? "비교로 돌아가기" : "카페 홈으로"}
              onClick={() =>
                context?.returnTo
                  ? navigate(context.returnTo)
                  : navigate("/cafe")
              }
            >
              <ArrowLeft size={22} />
            </button>
            <h2>메뉴 상세</h2>
            {detail.data && (
              <button
                className="cafe-icon-button"
                aria-label={selectedMilk ? matchedMilkReference ? "공식 참고 메뉴 찜" : "기본 메뉴 찜" : "이 음료 찜"}
                aria-pressed={favorites.saved.includes(favoriteRecipeKey)}
                onClick={() => favorites.toggle(favoriteRecipeKey)}
              >
                <Heart
                  size={24}
                  fill={
                    favorites.saved.includes(favoriteRecipeKey) ? "currentColor" : "none"
                  }
                />
              </button>
            )}
          </header>
          {detail.isPending ? (
            <p role="status">음료 정보를 불러오는 중…</p>
          ) : detail.isError ? (
            <div className="cafe-empty-state" role="alert">
              <h1>음료 정보를 불러오지 못했습니다</h1>
              <button onClick={() => void detail.refetch()}>다시 시도</button>
              <Link to="/cafe">다른 음료 찾기</Link>
            </div>
          ) : (
            detail.data && (
              <>
                <section className="cafe-detail-hero">
                  <div className="cafe-hero-art">
                    <CafeCup
                      name={detail.data.menuName}
                      group={detail.data.drinkGroup}
                      eager
                    />
                  </div>
                  <div className="cafe-detail-identity">
                    <CafeBrandBadge
                      slug={detail.data.brandSlug}
                      name={detail.data.brandName}
                    />
                    <div>
                      <p>{detail.data.brandName}</p>
                      <h1>{cafeMenuName(detail.data)}</h1>
                    </div>
                  </div>
                </section>
                {!selectedMilk && context?.comparisonDrinkKey === drinkKey &&
                  context.comparisonBasis === basis &&
                  !!context.extrema?.length && (
                    <div className="cafe-detail-extrema">
                      {context.extrema.map((label) => (
                        <span key={label}>{label}</span>
                      ))}
                    </div>
                  )}
                <div
                  className="cafe-detail-options"
                  role="group"
                  aria-label="온도 선택"
                >
                  {temperatures.map((drink) => (
                    <button
                      key={drink.drinkKey}
                      aria-pressed={drink.drinkKey === drinkKey}
                      onClick={() =>
                        navigate(
                          `/cafe/drinks/${drink.drinkKey}?basis=${basis}`,
                          { replace: true, state: location.state },
                        )
                      }
                    >
                      {drink.temperature ?? "온도 미표시"}{" "}
                      <small>({volumeLabel(drink)})</small>
                    </button>
                  ))}
                </div>
                {milk && <section className="cafe-milk-options" aria-label="우유 옵션">
                  <h2>우유 선택</h2>
                  <p className="cafe-note">{cafeMilkAvailabilityLabel(detail.data)}</p>
                  <p className="cafe-note">우유를 바꿔도 소스·토핑 등에 우유가 포함될 수 있습니다. 원문과 매장에서 확인해 주세요.</p>
                  {milk.status === 'verified' ? <>
                    <div className="cafe-detail-options" role="group" aria-label="우유 선택">
                      <button aria-pressed={!selectedMilk} onClick={() => setMilkSelection(null)}>기본 레시피</button>
                      {milk.options.map((option) => <button key={option} aria-pressed={selectedMilk === option} onClick={() => setMilkSelection({ key: drinkKey!, option: option as CafeMilkOption })}>{cafeMilkLabels[option as CafeMilkOption]}</button>)}
                    </div>
                    <p className="cafe-note">공식 우유 선택 옵션 확인 · <a href={milk.sourceUrl} target="_blank" rel="noopener noreferrer">{milk.checkedAt} 원문 ↗</a></p>
                  </> : <p className="cafe-note">{milk.status === 'native' ? `공식 ${cafeMilkLabels[milk.nativeMilk as CafeMilkOption]} 메뉴입니다. 다른 우유로 변경 가능 여부는 미공개입니다.` : '공식 자료에 대체 우유 선택이 제공되지 않는 메뉴입니다.'} <a href={milk.sourceUrl} target="_blank" rel="noopener noreferrer">{milk.checkedAt} 원문 ↗</a></p>}
                  {selectedMilk && <div className="cafe-milk-selection" role="status">
                    <p>{cafeMilkLabels[selectedMilk]} 선택 · 추가 비용 정보 없음</p>
                    {matchedMilkReference ? <p>영양 참고: 같은 온도·사이즈·용량의 공식 별도 메뉴 <Link to={`/cafe/drinks/${milkReferenceKey}?basis=${basis}`}>{milkReference.data!.menuName}</Link>. 주문 옵션의 실제 영양과 다를 수 있습니다.</p> : <p>{milkReference.isFetching ? '공식 메뉴 영양정보 확인 중…' : '변경 후 영양정보가 없어 수치를 표시하지 않습니다.'}</p>}
                    {selectedMilk === 'oat' && milk?.oatRecipeKey && <p><Link to={`/cafe/drinks/${milk.oatRecipeKey}?basis=${basis}`}>별도 공식 카페 오트 메뉴 보기 ↗</Link> · 선택 옵션과 동일한 레시피인지 확인되지 않았습니다.</p>}
                  </div>}
                </section>}
                <div className="cafe-metric-cells">
                  {metrics.map((metric) => {
                    const value = cafeMetric(nutritionDrink!, metric, basis);
                    return (
                      <section
                        key={metric}
                        className={`cafe-metric-cell cafe-metric-cell--${metric}`}
                      >
                        <h2>{metricNames[metric]}</h2>
                        <span className="cafe-metric">
                          <b>{value.amount}</b>
                          <small>{value.unit}</small>
                          {value.status && <small>{value.status}</small>}
                        </span>
                      </section>
                    );
                  })}
                </div>
                {basis === "100ml" && !verifiedCafeVolume(nutritionDrink!) && <p className="cafe-note">{weightEstimateNote}</p>}
                {nutritionDrink!.sugarDoubtful && <p className="cafe-note">공식 자료의 당류 {formatCafeNumber(nutritionDrink!.sugarG ?? 0)}g은 칼로리 {formatCafeNumber(nutritionDrink!.kcal ?? 0)}kcal와 맞지 않아 비교에서 뺐습니다. 정확한 값은 공식 홈페이지에서 확인해 주세요.</p>}
                {nutritionDrink!.multiServing && <p className="cafe-note">여러 잔으로 나눠 마시는 제품이라 한 잔 기준 비교에서 뺐습니다. 수치는 공식 자료에 적힌 그대로입니다.</p>}
                <CafeDailyReference drink={nutritionDrink!} />
                {(!selectedMilk || matchedMilkReference) && <CafeCompareToggle drink={nutritionDrink!} basis={basis} />}
                <Link className="cafe-detail-compare-link" to={`/cafe?${writeCafeFilters({ q: detail.data.drinkName ?? detail.data.menuName, basis })}`}>같은 음료 다른 브랜드와 비교 ›</Link>
                <dl className="cafe-detail-facts">
                  <div>
                    <dt>브랜드</dt>
                    <dd><Link to={cafeBrandPath(detail.data.brandSlug)}>{detail.data.brandName} 음료 전체</Link></dd>
                  </div>
                  <div>
                    <dt>메뉴명</dt>
                    <dd>{detail.data.menuName}</dd>
                  </div>
                  <div>
                    <dt>온도</dt>
                    <dd>{detail.data.temperature ?? "미표시"}</dd>
                  </div>
                  <div>
                    <dt>사이즈</dt>
                    <dd>{volumeLabel(detail.data)}</dd>
                  </div>
                  <div>
                    <dt>영양정보 출처</dt>
                    <dd>
                      {selectedMilk && !matchedMilkReference ? '변경 후 영양정보 미공개' : <a
                        href={
                          nutritionDrink!.officialSourceUrl ?? nutritionDrink!.sourceUrl
                        }
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        <span>{cafeSourceName(nutritionDrink!.brandName, nutritionDrink!.officialSourceUrl ?? nutritionDrink!.sourceUrl)}
                        {cafeSurveyDate(nutritionDrink!.notes) && <>{" · "}<span className="cafe-nowrap">자료 기준일 {cafeSurveyDate(nutritionDrink!.notes)}</span></>}{" · "}<span className="cafe-nowrap">수집일 {nutritionDrink!.officialCheckedAt ?? nutritionDrink!.checkedAt}</span></span> <ExternalLink size={14} />
                      </a>}
                    </dd>
                  </div>
                </dl>
                {!selectedMilk && <CafeLowerSugarDrinks drink={nutritionDrink!} basis={basis} />}
                <button className="cafe-detail-shop-cta" onClick={openNearby}>
                  <MapPin size={22} />
                  {selectedMilk ? matchedMilkReference ? '공식 참고 메뉴 주변 매장' : '기본 메뉴 주변 매장' : '주변 매장에서 보기'}
                </button>
                {selectedMilk && <p className="cafe-note">매장별 우유 옵션과 재고는 확인되지 않았습니다. 방문 전 매장에 확인해 주세요.</p>}
                <details className="cafe-detail-more" open>
                  <summary>다른 사이즈 · 상세 영양정보</summary>
                  <CafePopover label="다른 사이즈 · 디카페인">
                    {(close) => (
                      <>
                        {options.map((drink) => (
                          <button
                            key={drink.drinkKey}
                            aria-pressed={drink.drinkKey === drinkKey}
                            onClick={() => {
                              navigate(
                                `/cafe/drinks/${drink.drinkKey}?basis=${basis}`,
                                { replace: true, state: location.state },
                              );
                              close();
                            }}
                          >
                            {variantLabel(drink)}
                          </button>
                        ))}
                      </>
                    )}
                  </CafePopover>
                  <label>
                    영양정보 기준
                    <select
                      value={basis}
                      onChange={(event) =>
                        setBasis(event.target.value as "serving" | "100ml")
                      }
                    >
                      <option value="serving">1회 제공량</option>
                      <option value="100ml">100ml</option>
                    </select>
                  </label>
                  <dl className="cafe-detail-facts">
                    {[
                      {
                        label: "나트륨",
                        value: nutritionDrink!.sodiumMg,
                        unit: "mg",
                      },
                      {
                        label: "탄수화물",
                        value: nutritionDrink!.carbsG,
                        unit: "g",
                      },
                      { label: "지방", value: nutritionDrink!.fatG, unit: "g" },
                      {
                        label: "포화지방",
                        value: nutritionDrink!.satFatG,
                        unit: "g",
                      },
                      {
                        label: "단백질",
                        value: nutritionDrink!.proteinG,
                        unit: "g",
                      },
                    ].filter((item) => item.value != null).map((item) => (
                      <div key={item.label}>
                        <dt>{item.label}</dt>
                        <dd>
                          {cafeNutrientValue(nutritionDrink!, item.value, basis)}{cafeNutrientValue(nutritionDrink!, item.value, basis) === '산출 불가' ? '' : item.unit}
                        </dd>
                      </div>
                    ))}
                  </dl>
                  {nutritionDrink!.allergens && (
                    <p>알레르기: {nutritionDrink!.allergens}</p>
                  )}
                  {(!selectedMilk || matchedMilkReference) && <CafeSources drink={nutritionDrink!} />}
                  <p className="cafe-note">
                    {selectedMilk ? '선택한 우유에 대응하는 공식 별도 메뉴가 있을 때만 그 메뉴의 수치를 참고로 표시합니다. ' : '공식 기본 레시피 기준입니다. '}미공개 수치는 0이 아니며
                    디카페인은 0mg와 다릅니다.
                  </p>
                </details>
              </>
            )
          )}
        </section>
      ) : view === "my" ? (
        my
      ) : view === "saved" ? (
        <CafeSaved />
      ) : (
        <>
          {isHome && !desktop && (
            <header className="cafe-home-header">
              <span className="cafe-title-icon">
                <CafeIcon kind="cup" />
              </span>
              <div>
                <h1>카페 음료 비교</h1>
              </div>
              <button
                className="cafe-icon-button"
                aria-label="영양정보 업데이트"
                onClick={() => setUtility("updates")}
              >
                <Bell size={23} />
              </button>
              <button
                className="cafe-icon-button"
                aria-label="메뉴"
                onClick={() => setUtility("menu")}
              >
                <Menu size={24} />
              </button>
            </header>
          )}
          <CafeQuickCompare
            nearbyEnabled={
              nearbyEnabled ?? capability.data?.nearbyEnabled ?? false
            }
            onNearbyOpen={onNearbyOpen}
          />
          {comparedName && <CafeRelatedDrinks drinkName={comparedName} />}
          {isHome && <CafeDailyReference />}
          {isHome && !desktop && (
            <footer className="cafe-legal">
              <p>상호와 로고는 각 권리자의 상표이며 브랜드와 제휴하지 않습니다.</p>
              <nav aria-label="정책과 출처">
                {TRUST_LINKS.map(({ path, label }) => (
                  <a key={path} href={path}>
                    {label}
                  </a>
                ))}
              </nav>
            </footer>
          )}
        </>
      )}
      <CafeComparisonTray />
      {utility && (
        <CafeSheet
          title={
            utility === "updates"
              ? "영양정보 출처 · 업데이트"
              : "카페 음료 비교"
          }
          close={() => setUtility(null)}
        >
          {utility === "menu" ? (
            <>
              <nav className="cafe-utility-links">
                <Link to="/cafe?view=my" onClick={() => setUtility(null)}>
                  마이 · 화면 설정 ›
                </Link>
                <Link to="/cafe?view=saved" onClick={() => setUtility(null)}>
                  찜한 음료 ›
                </Link>
                <Link to="/cafe/filter" onClick={() => setUtility(null)}>
                  조건으로 찾기 ›
                </Link>
                <button onClick={() => setUtility("updates")}>
                  영양정보 출처 ›
                </button>
                {TRUST_LINKS.filter(
                  ({ path }) => path === "/privacy" || path === "/data-sources",
                ).map(({ path, label }) => (
                  <a key={path} href={path}>
                    {label} ›
                  </a>
                ))}
              </nav>
              <ThemeToggle />
            </>
          ) : (
            <>
              <p className="cafe-note">
                브랜드와 식약처가 공개한 기본 레시피를 비교합니다. 상호와 로고는 각 권리자의
                상표이며 브랜드와 제휴하지 않습니다.
              </p>
              <CafeCollection updates onNavigate={() => setUtility(null)} />
              <div className="cafe-source-updates">
                {brands.data?.map((brand) => (
                  <article key={brand.brandSlug}>
                    <CafeBrandBadge
                      slug={brand.brandSlug}
                      name={brand.brandName}
                    />
                    <div>
                      <strong>{brand.brandName}</strong>
                      <small>수집일 {brand.checkedAt}</small>
                      {brand.sourceUrls[0] && (
                        <a
                          href={brand.sourceUrls[0]}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          {cafeSourceName(brand.brandName, brand.sourceUrls[0])} ↗
                        </a>
                      )}
                    </div>
                  </article>
                ))}
              </div>
              {brands.isError && (
                <button onClick={() => void brands.refetch()}>
                  출처 다시 불러오기
                </button>
              )}
            </>
          )}
        </CafeSheet>
      )}
    </main>
    {desktop && <Footer />}
    </>
  );
}
