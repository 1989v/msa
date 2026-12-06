import { useMemo, useRef, useState } from "react";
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
  fetchCafeNearbyCapability,
} from "../../api/rankingApi";
import type { CafeDrink } from "../../api/rankingApi";
import GNB from "../../components/GNB";
import Footer from "../../components/Footer";
import ThemeToggle from "../../components/ThemeToggle";
import AppInstallMenu from "../../components/shell/AppInstallMenu";
import { useHeritageSurface } from "../../hooks/useHeritageSurface";
import { useSeo } from "../../seo/useSeo";
import { cafeMeta } from "../../seo/copy.mjs";
import { cafeMetric, metricNames, volumeLabel } from "./cafeView";
import { readCafeFilters, writeCafeFilters } from "./cafeUrl";
import CafeSaved from "./CafeSaved";
import CafeQuickCompare from "./CafeQuickCompare";
import { CafeSources } from "./CafeSources";
import { useCafeFavorites } from "./cafeFavorites";
import { CafeBrandBadge, CafeCup, CafeIcon } from "./CafeArt";
import CafePopover from "./CafePopover";
import CafeFilter from "./CafeFilter";
import CafeSheet from "./CafeSheet";
import { useCafeSavedSearches } from "./cafeSavedSearches";
import { useCafeViewport } from "./useCafeViewport";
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
  const { drinkKey, drinkName } = useParams();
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
    filters.q ||
    filters.drinkName ||
    filters.group ||
    filters.brand?.length ||
    filters.temperature ||
    filters.caffeine ||
    filters.maxSugar !== undefined ||
    filters.maxCaffeine !== undefined ||
    filters.maxKcal !== undefined ||
    filters.sizeLabel
  );
  const isHome =
    !drinkKey &&
    !drinkName &&
    pathname === "/cafe" &&
    !hasCriteria &&
    !["nearby", "saved", "my", "compare"].includes(view ?? "");
  useSeo(
    cafeMeta({
      detail: !!drinkKey,
      drinkKey,
      drinkName,
      filtered: !!location.search || pathname === "/cafe/filter",
    }),
  );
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
    const query = writeCafeFilters({
      ...filters,
      q: detail.data?.drinkName ?? detail.data?.menuName ?? filters.q,
      brand: detail.data ? [detail.data.brandSlug] : filters.brand,
      temperature: detail.data?.temperature ?? filters.temperature,
      sizeLabel: detail.data?.sizeLabel ?? filters.sizeLabel,
      caffeineStatus: detail.data
        ? [detail.data.caffeineStatus]
        : filters.caffeineStatus,
      basis,
    });
    if (detail.data) query.set("recipe", detail.data.drinkKey);
    query.set("view", "nearby");
    navigate(`/cafe?${query}`);
    onNearbyOpen?.();
  };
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
              aria-current={(view ?? (desktop && (hasCriteria || drinkKey || pathname === "/cafe/filter") ? "compare" : "home")) === item.view ? "page" : undefined}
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
              aria-label="비교로 돌아가기"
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
                aria-label="이 음료 찜"
                aria-pressed={favorites.saved.includes(drinkKey)}
                onClick={() => favorites.toggle(drinkKey)}
              >
                <Heart
                  size={24}
                  fill={
                    favorites.saved.includes(drinkKey) ? "currentColor" : "none"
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
                      <h1>{detail.data.menuName}</h1>
                    </div>
                  </div>
                </section>
                {context?.comparisonDrinkKey === drinkKey &&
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
                <div className="cafe-metric-cells">
                  {metrics.map((metric) => {
                    const value = cafeMetric(detail.data!, metric, basis);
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
                <dl className="cafe-detail-facts">
                  <div>
                    <dt>브랜드</dt>
                    <dd>{detail.data.brandName}</dd>
                  </div>
                  <div>
                    <dt>메뉴명</dt>
                    <dd>{detail.data.menuName}</dd>
                  </div>
                  <div>
                    <dt>온도</dt>
                    <dd>
                      {temperatures
                        .map((drink) => drink.temperature)
                        .filter(Boolean)
                        .join(" / ") || "미표시"}
                    </dd>
                  </div>
                  <div>
                    <dt>사이즈</dt>
                    <dd>
                      {detail.data.sizeLabel ?? "미표시"} (
                      {temperatures
                        .map(
                          (drink) =>
                            `${drink.temperature ?? ""} ${volumeLabel(drink)}`,
                        )
                        .join(" / ")}
                      )
                    </dd>
                  </div>
                  <div>
                    <dt>영양정보 기준</dt>
                    <dd>
                      <a
                        href={
                          detail.data.officialSourceUrl ?? detail.data.sourceUrl
                        }
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        {detail.data.officialCheckedAt ?? detail.data.checkedAt}{" "}
                        (공식 홈페이지) <ExternalLink size={14} />
                      </a>
                    </dd>
                  </div>
                </dl>
                <button className="cafe-detail-shop-cta" onClick={openNearby}>
                  <MapPin size={22} />
                  주변 매장에서 보기
                </button>
                <details className="cafe-detail-more" open={desktop || undefined}>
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
                        value: detail.data.sodiumMg,
                        unit: "mg",
                      },
                      {
                        label: "탄수화물",
                        value: detail.data.carbsG,
                        unit: "g",
                      },
                      { label: "지방", value: detail.data.fatG, unit: "g" },
                      {
                        label: "포화지방",
                        value: detail.data.satFatG,
                        unit: "g",
                      },
                      {
                        label: "단백질",
                        value: detail.data.proteinG,
                        unit: "g",
                      },
                    ].map((item) => (
                      <div key={item.label}>
                        <dt>{item.label}</dt>
                        <dd>
                          {item.value === null
                            ? "미공개"
                            : `${item.value}${item.unit}`}
                        </dd>
                      </div>
                    ))}
                  </dl>
                  {detail.data.allergens && (
                    <p>알레르기: {detail.data.allergens}</p>
                  )}
                  <CafeSources drink={detail.data} />
                  <p className="cafe-note">
                    공식 기본 레시피 기준입니다. 미공개 수치는 0이 아니며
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
        </>
      )}
      {utility && (
        <CafeSheet
          title={
            utility === "updates"
              ? "공식 영양정보 · 업데이트"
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
                  공식 영양정보 · 출처 ›
                </button>
              </nav>
              <ThemeToggle />
            </>
          ) : (
            <>
              <p className="cafe-note">
                공식 기본 레시피를 비교합니다. 상호와 로고는 각 권리자의
                상표이며 브랜드와 제휴하지 않습니다.
              </p>
              <div className="cafe-source-updates">
                {brands.data?.map((brand) => (
                  <article key={brand.brandSlug}>
                    <CafeBrandBadge
                      slug={brand.brandSlug}
                      name={brand.brandName}
                    />
                    <div>
                      <strong>{brand.brandName}</strong>
                      <small>확인일 {brand.checkedAt}</small>
                      {brand.sourceUrls[0] && (
                        <a
                          href={brand.sourceUrls[0]}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          공식 영양정보 ↗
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
