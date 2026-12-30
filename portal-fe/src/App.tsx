import SupportAdminRedirect from './support/SupportAdminRedirect';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Suspense, lazy, type ReactElement } from 'react';
import { isApexProd, isProd1989vHost } from './shell/serviceHref';
import { todayEventsRedirect } from './shell/todayEventsRoute';
import { PORTAL_ORIGIN } from './seo/copy.mjs';
import { recordPlaceEntry } from './analytics/inflow';
import WebVitalsNavigationGuard from './analytics/WebVitalsNavigationGuard';
import { AppInstallProvider } from './components/shell/AppInstall';
import AppShellChrome from './components/shell/AppShellChrome';
import HomePage from './pages/HomePage';
import { rootInvitation } from './pages/party/invitation';
import PortfolioPage from './pages/PortfolioPage';
import ShopPage from './pages/ShopPage';
import ShopProductDetailPage from './pages/ShopProductDetailPage';
import MyOrdersPage from './pages/MyOrdersPage';
import LoginPage from './pages/LoginPage';
import NotFoundPage from './pages/NotFoundPage';
const TravelPage = lazy(() => import('./pages/place/travel/TravelPage'));
const SpacesPage = lazy(() => import('./pages/spaces/SpacesPage'));
const TechGlossaryPage = lazy(() => import('./pages/TechGlossaryPage'));
import ShopOAuthCallbackPage from './pages/ShopOAuthCallbackPage';

// ADR-0058 R3 FE 통합 — 흡수될 sub-app 슬롯 (lazy). P2 에서 실제 앱 라우터로 교체.
// ADR-0059 — 게임 플랫폼 (game:feature API 는 code-dictionary 와 동일 오리진)
const GamesPage = lazy(() => import('./pages/games/GamesPage'));
const GameHomePage = lazy(() => import('./pages/games/GameHomePage'));
const GameHistoryPage = lazy(() => import('./pages/games/GameHistoryPage'));
const GameDetailPage = lazy(() => import('./pages/games/GameDetailPage'));
const PartyPage = lazy(() => import('./pages/party/PartyPage'));
const DrawPage = lazy(() => import('./pages/games/DrawPage'));
// ADR-0065 — K-관광/지리 탐색. place.<domain> 이 정규 주소 (host 인식 루트 라우팅),
// apex/개발은 /place. 구글맵 로더 포함이라 lazy 분리.
const PlacePage = lazy(() => import('./pages/place/PlacePage'));
const TodayEventsPage = lazy(() => import('./pages/rank/TodayEventsPage'));
// ADR-0069 — 혜택 링크 허브 (deal.<domain>). place/game 과 같은 host 인식 루트 라우팅.
const DealPage = lazy(() => import('./pages/deal/DealPage'));
// 판매자 화면은 판매자만 연다 — 스토어 번들에 싣지 않는다
const SellerApplyPage = lazy(() => import('./pages/seller/SellerApplyPage'));
const SellerProductsPage = lazy(() => import('./pages/seller/SellerProductsPage'));
const SellerClaimsPage = lazy(() => import('./pages/seller/SellerClaimsPage'));
const SellerSettlementsPage = lazy(() => import('./pages/seller/SellerSettlementsPage'));
const CartPage = lazy(() => import('./pages/shop/CartPage'));
const OrderSheetPage = lazy(() => import('./pages/shop/OrderSheetPage'));
const OrderWaitingPage = lazy(() => import('./pages/shop/OrderWaitingPage'));
// ADR-0072 — 블로그 (blog.<domain>). 본문 렌더(marked/dompurify)가 들어가므로 lazy 로 분리한다.
const BlogHomePage = lazy(() => import('./pages/blog/BlogHomePage'));
const BlogPostPage = lazy(() => import('./pages/blog/BlogPostPage'));
const BlogCategoryPage = lazy(() => import('./pages/blog/BlogCategoryPage'));
const BlogAuthorPage = lazy(() => import('./pages/blog/BlogAuthorPage'));
const BlogStudioPage = lazy(() => import('./pages/blog/BlogStudioPage'));
const BlogEditorPage = lazy(() => import('./pages/blog/BlogEditorPage'));
// ADR-0081 — 랭킹 리더보드 (rank.<domain>). 경로 화면이 구글맵 로더를 포함해 lazy 로 분리한다.
const RankPage = lazy(() => import('./pages/rank/RankPage'));
const PeerPromptsPage = lazy(() => import('./pages/rank/PeerPromptsPage'));
const CafePage = lazy(() => import('./pages/rank/CafePage'));
const RankBoardPage = lazy(() => import('./pages/rank/RankBoardPage'));
const MarketMapPage = lazy(() => import('./pages/place/MarketMapPage'));
const MarketSearchPage = lazy(() => import('./pages/place/MarketSearchPage'));
const MarketManagePage = lazy(() => import('./pages/place/MarketManagePage'));
const AttractionPage = lazy(() => import('./pages/place/AttractionPage'));
// ADR-0098 — 광고주 콘솔 (ads.<domain>). 광고주만 여는 작업 화면이라 공개 번들에 싣지 않는다.
const AdsConsolePage = lazy(() => import('./pages/ads/AdsConsolePage'));
// ADR-0071 — 지역 페이지. "제주 가볼 만한 곳" 류 질의의 착지점 (코드 세그먼트: 시도 2자리/시군구 5자리)
const RegionPage = lazy(() => import('./pages/place/RegionPage'));
// 속성 랜딩 — 「부산 중구 주차 가능 관광지」. 커밋된 목록(place-landings.json)의 조합만 열린다
const PlaceLandingRoute = lazy(() => import('./pages/place/PlaceLandingRoute'));
// 편집 페이지 — 레포 원본을 빌드 때 구운 JSON(src/content/guides → generated/guides)
const GuidePage = lazy(() => import('./pages/place/GuidePage'));
const GuideIndexPage = lazy(() => import('./pages/place/GuideIndexPage'));
// ADR-0066 — IT(개념 사전·3D 그래프·트리맵). 메인이 런처가 되면서 three.js 를 쓰지 않게 됐다.
// eager 로 두면 타일만 보는 방문자도 그래프 엔진을 통째로 받는다.
const ConceptAtlasPage = lazy(() => import('./pages/atlas/ConceptAtlasPage'));
// 검색 아키텍처 — 빌드 때 렌더한 문서 한 장. 그림(SVG)이 커서 lazy 로 뺀다.
const SearchArchitecturePage = lazy(() => import('./pages/tech/SearchArchitecturePage'));
const RecommendationArchitecturePage = lazy(() => import('./pages/tech/RecommendationArchitecturePage'));
const OrderArchitecturePage = lazy(() => import('./pages/tech/OrderArchitecturePage'));
const AdsArchitecturePage = lazy(() => import('./pages/tech/AdsArchitecturePage'));
const CatalogArchitecturePage = lazy(() => import('./pages/tech/CatalogArchitecturePage'));
const UnifiedSearchPage = lazy(() => import('./pages/UnifiedSearchPage'));
// ADR-0074 — 내 찜 모아보기 (호스트 인식: game=GAME, place=ATTRACTION, blog=BLOG_POST, apex=탭)
const FavoritesPage = lazy(() => import('./components/favorite/FavoritesPage'));
const SharedCollectionPage = lazy(() => import('./components/favorite/SharedCollectionPage'));
// ADR-0064 — 이력서 (resume.<domain>). 공개 포털 번들과 코드가 섞이지 않게 lazy 로 분리한다.
// ADR-0076 — 개인정보처리방침. 광고·분석의 전제 문서이고 모든 호스트의 푸터가 이 주소를
// 건다. 읽으러 오는 사람만 받으면 되므로 lazy 로 뺀다.
const SupportPage = lazy(() => import('./support/SupportPage'));
const PrivacyPage = lazy(() => import('./pages/PrivacyPage'));
const AboutPage = lazy(() => import('./pages/AboutPage'));
const ContactPage = lazy(() => import('./pages/ContactPage'));
const DataSourcesPage = lazy(() => import('./pages/DataSourcesPage'));
const ResumePage = lazy(() => import('./pages/resume/ResumePage'));
const ResumeDetailPage = lazy(() => import('./pages/resume/ResumeDetailPage'));
const ResumePrintPage = lazy(() => import('./pages/resume/ResumePrintPage'));
const QuantApp = lazy(() => import('./shell/placeholders').then((m) => ({ default: m.QuantApp })));
const GifticonApp = lazy(() => import('./shell/placeholders').then((m) => ({ default: m.GifticonApp })));
const AgentViewerApp = lazy(() => import('./shell/placeholders').then((m) => ({ default: m.AgentViewerApp })));

// game.<domain> 서브도메인 — 동일 portal-fe 번들을 서빙하되 루트가 게임 허브 (ADR-0059)
const isGamesHost = window.location.hostname.split('.')[0] === 'game';
// place.<domain> — 같은 portal-fe 번들을 서빙하되 루트가 K-관광/지리 탐색이다 (ADR-0065)
const isPlaceHost = window.location.hostname.split('.')[0] === 'place';
// place 유입 기록 — 부팅 시점의 리퍼러·주소로 탭 세션당 한 번. SPA 이동·리다이렉트 전에 읽어야 착지가 맞다
if (isPlaceHost) recordPlaceEntry();
// resume.<domain> — 같은 portal-fe 번들을 서빙하되 루트가 이력서다 (ADR-0064)
const isResumeHost = window.location.hostname.split('.')[0] === 'resume';
// deal.<domain> — 같은 번들을 서빙하되 루트가 혜택 링크 허브다 (ADR-0069)
const isDealHost = window.location.hostname.split('.')[0] === 'deal';
// blog.<domain> — 같은 번들을 서빙하되 루트가 블로그다 (ADR-0072)
const isBlogHost = window.location.hostname.split('.')[0] === 'blog';
// rank.<domain> — 같은 번들을 서빙하되 루트가 랭킹 리더보드다 (ADR-0081)
const isRankHost = window.location.hostname.split('.')[0] === 'rank';
// ads.<domain> — 같은 번들을 서빙하되 루트가 광고주 콘솔이다 (ADR-0098)
const isAdsHost = window.location.hostname.split('.')[0] === 'ads';
// apex 의 /games 는 game 서브도메인으로 정리 — 게임 주소를 하나로 고정.
// localhost/k3d 등 개발 환경은 서브도메인이 없으므로 apex 프로덕션에서만 보낸다.
// `isApexProd` 는 서비스 카드(ServiceCards)와 공유한다 — 기준이 갈리면 타일이 거는 주소와
// 라우트가 어긋난다 (shell/serviceHref.ts).

function GameHostRedirect() {
  const { pathname, search, hash } = window.location;
  // 허브(/games, /en/games)는 게임 호스트에서 루트(/, /en)가 정규 주소다
  const target = pathname === '/games' ? '/' : pathname === '/en/games' ? '/en' : pathname;
  window.location.replace(`https://game.1989v.com${target}${search}${hash}`);
  return null;
}

/** 게임 라우트 — apex 프로덕션에서는 게임 호스트로 보내고, 그 외에는 그대로 렌더 */
function gameRoute(element: ReactElement) {
  return isApexProd ? <GameHostRedirect /> : element;
}

function PlaceHostRedirect() {
  const { pathname, search, hash } = window.location;
  // 허브(/place, /en/place)는 place 호스트에서 루트(/, /en)가 정규 주소다 (ADR-0065)
  const target = pathname.replace(/^(\/(?:en|ja|zh-cn))?\/place/, '$1') || '/';
  window.location.replace(`https://place.1989v.com${target}${search}${hash}`);
  return null;
}

/** place 라우트 — apex 프로덕션에서는 place 호스트로 보내고, 그 외에는 그대로 렌더 */
function placeRoute(element: ReactElement) {
  return isApexProd ? <PlaceHostRedirect /> : element;
}

function DealHostRedirect() {
  const { search, hash } = window.location;
  // 허브는 deal 호스트에서 루트가 정규 주소다 (ADR-0069)
  window.location.replace(`https://deal.1989v.com/${search}${hash}`);
  return null;
}

/** deal 라우트 — apex 프로덕션에서는 deal 호스트로 보내고, 그 외(로컬/개발)에는 그대로 렌더 */
function dealRoute(element: ReactElement) {
  return isApexProd ? <DealHostRedirect /> : element;
}

function BlogHostRedirect() {
  const { pathname, search, hash } = window.location;
  // 허브(/blog)는 블로그 호스트에서 루트가 정규 주소다 (ADR-0072)
  const target = pathname.replace(/^\/blog/, '') || '/';
  window.location.replace(`https://blog.1989v.com${target}${search}${hash}`);
  return null;
}

/** 블로그 라우트 — apex 프로덕션에서는 blog 호스트로 보내고, 그 외(로컬/개발)에는 그대로 렌더 */
function blogRoute(element: ReactElement) {
  return isApexProd ? <BlogHostRedirect /> : element;
}

function TodayEventsRoute() {
  const { hostname, search, hash } = window.location;
  const target = todayEventsRedirect(hostname, search, hash);
  if (target) {
    window.location.replace(target);
    return null;
  }
  return <TodayEventsPage />;
}

function RankHostRedirect() {
  const { pathname, search, hash } = window.location;
  // 허브(/rank)는 랭킹 호스트에서 루트가 정규 주소다 (ADR-0081)
  const target = pathname.replace(/^\/rank/, '') || '/';
  window.location.replace(`https://rank.1989v.com${target}${search}${hash}`);
  return null;
}

/** 랭킹 라우트 — apex 프로덕션에서는 rank 호스트로 보내고, 그 외(로컬/개발)에는 그대로 렌더 */
function rankRoute(element: ReactElement) {
  return isApexProd ? <RankHostRedirect /> : element;
}

function AdsHostRedirect() {
  const { pathname, search, hash } = window.location;
  // 콘솔(/ads)은 광고주 콘솔 호스트에서 루트가 정규 주소다 (ADR-0098)
  const target = pathname.replace(/^\/ads/, '') || '/';
  window.location.replace(`https://ads.1989v.com${target}${search}${hash}`);
  return null;
}

/** 콘솔 라우트 — apex 프로덕션에서는 ads 호스트로 보내고, 그 외(로컬/개발)에는 그대로 렌더 */
function adsRoute(element: ReactElement) {
  return isApexProd ? <AdsHostRedirect /> : element;
}

/**
 * 콘솔의 하위 주소(`/campaigns/*`·`/top-up`·`/reports`)는 ads 호스트의 것이다 — 블로그와 같은 이유로
 * apex 프로덕션에는 열지 않고, 서브도메인이 없는 개발 환경에서만 예외로 연다.
 */
const adsRoutesEnabled = isAdsHost || !isApexProd;

/**
 * 랭킹의 짧은 주소(`/boards/:slug`)는 rank 호스트의 것이다. apex 에 함께 열면
 * 같은 리더보드가 두 주소로 돌아다녀 canonical 이 갈린다 — 블로그와 같은 이유다.
 */
const rankRoutesEnabled = isRankHost || !isApexProd;
// Prompt sharing belongs only to the rank production host; local development has no service subdomain.
const peerRoutesEnabled = ['rank.1989v.com', 'localhost', '127.0.0.1', '[::1]'].includes(window.location.hostname);

/**
 * 블로그의 짧은 주소(`/posts/:slug`, `/c/*`, `/authors/:handle`, `/studio`)는 blog 호스트의
 * 것이다. apex 프로덕션에 함께 열면 같은 글이 두 주소로 돌아다녀 canonical 이 갈린다 —
 * 서브도메인이 없는 개발 환경에서만 예외로 연다.
 */
const blogRoutesEnabled = isBlogHost || !isApexProd;

/**
 * 서브도메인의 `/login` → apex 로그인. 원래 있던 곳으로 돌아오도록 현재 주소를
 * 절대 URL 로 넘긴다 (apex 에서 `safeNext` 가 1989v 계열인지 검증한다).
 */
function LoginHostRedirect() {
  const next = new URLSearchParams(window.location.search).get('next') ?? window.location.href;
  window.location.replace(`${PORTAL_ORIGIN}/login?next=${encodeURIComponent(next)}`);
  return null;
}

function AdminHostRedirect() {
  window.location.replace('https://admin.1989v.com' + window.location.pathname.replace(/^\/admin/, ''));
  return null;
}

function App() {
  return (
    <BrowserRouter basename={import.meta.env.BASE_URL}>
      <AppInstallProvider>
      <WebVitalsNavigationGuard />
      <Suspense fallback={<div style={{ padding: 32, color: 'var(--ko-text-muted)' }}>로딩…</div>}>
        <Routes>
          {/* apex 루트는 서비스 런처 (ADR-0066). 개념 사전·시각화는 /tech 가 받는다. */}
          <Route
            path="/"
            element={
              rootInvitation(window.location.hostname, '/', window.location.search).kind !== 'none' ? (
                <PartyPage invitationRoot />
              ) : isResumeHost ? (
                <ResumePage />
              ) : isGamesHost ? (
                <GameHomePage />
              ) : isPlaceHost ? (
                <PlacePage />
              ) : isDealHost ? (
                <DealPage />
              ) : isBlogHost ? (
                <BlogHomePage />
              ) : isRankHost ? (
                <RankPage />
              ) : isAdsHost ? (
                <AdsConsolePage view="dashboard" />
              ) : (
                <HomePage />
              )
            }
          />
          <Route path="/tech" element={<ConceptAtlasPage />} />
          <Route path="/tech/d/:domain" element={<ConceptAtlasPage />} />
          <Route path="/tech/c/:conceptId" element={<ConceptAtlasPage />} />
          {/* 통합 검색 (ADR-0090 D6) — 모든 호스트에서 열리되 정규 주소는 apex 하나다(unifiedSearchHref) */}
          <Route path="/search" element={<UnifiedSearchPage />} />
          <Route path="/s" element={<Navigate to={`/search${window.location.search}`} replace />} />
          <Route path="/tech/search" element={<SearchArchitecturePage />} />
          <Route path="/tech/recommendation" element={<RecommendationArchitecturePage />} />
          <Route path="/tech/order" element={<OrderArchitecturePage />} />
          <Route path="/tech/ads" element={<AdsArchitecturePage />} />
          <Route path="/tech/catalog" element={<CatalogArchitecturePage />} />
          {/* 분류별 용어집 (ADR-0062 §16). 개념마다 URL 을 주지 않는다 — 풀이가 짧아
              개념당 한 장이면 얇은 페이지가 162장 생긴다 */}
          <Route path="/tech/:category" element={<TechGlossaryPage />} />
          {/* 내 찜 (ADR-0074) — 개인 화면이라 모든 호스트에서 그 자리 그대로 연다 (리다이렉트 없음) */}
          <Route path="/favorites" element={<FavoritesPage />} />
          <Route path="/en/favorites" element={<FavoritesPage />} />
          {/* 공유받은 여행 묶음 (ADR-0107) — 짧은 주소 /c/{token} 이 apex 로 보낸다. noindex, 프리렌더·sitemap 에 넣지 않는다 */}
          <Route path="/shared/:token" element={<SharedCollectionPage />} />
          {/* 이력서 상세 — resume 호스트에만 둔다. apex 에 열어두면 전체공개 상태에서
              색인 대상인 1989v.com 경로로 이력서가 노출된다 (ADR-0064: 이력서는 noindex) */}
          {isResumeHost && <Route path="/d/:slug" element={<ResumeDetailPage />} />}
          {isResumeHost && <Route path="/print" element={<ResumePrintPage />} />}
          {/* 개인정보처리방침 — 호스트를 가리지 않는다. 서브도메인마다 방침을 따로 두면
              한 곳만 고쳐진 채로 남는다 (ADR-0076) */}
          <Route path="/privacy" element={<PrivacyPage />} />
          {/* 사이트 소개·연락처·데이터 출처 — 방침과 같이 호스트를 가리지 않는다 */}
          <Route path="/about" element={<AboutPage />} />
          <Route path="/contact" element={<ContactPage />} />
          <Route path="/data-sources" element={<DataSourcesPage />} />
          <Route path="/spaces" element={<SpacesPage />} />
          <Route path="/portfolio" element={<PortfolioPage />} />
          <Route path="/shop" element={<ShopPage />} />
          <Route path="/shop/products/:id" element={<ShopProductDetailPage />} />
          <Route path="/shop/orders" element={<MyOrdersPage />} />
          <Route path="/shop/orders/:id" element={<OrderWaitingPage />} />
          <Route path="/shop/cart" element={<CartPage />} />
          <Route path="/shop/order-sheet/:id" element={<OrderSheetPage />} />
          <Route path="/shop/seller/apply" element={<SellerApplyPage />} />
          <Route path="/shop/seller/products" element={<SellerProductsPage />} />
          <Route path="/shop/seller/claims" element={<SellerClaimsPage />} />
          <Route path="/shop/seller/settlements" element={<SellerSettlementsPage />} />
          <Route path="/oauth/callback" element={<ShopOAuthCallbackPage />} />
          {/* 게임 — 언어(/en)와 장르는 URL 로 승격해 검색엔진이 개별 색인할 수 있게 한다 */}
          <Route path="/ja" element={placeRoute(<TravelPage lang="ja" />)} />
          <Route path="/ja/place" element={placeRoute(<TravelPage lang="ja" />)} />
          <Route path="/ja/regions/:code" element={placeRoute(<TravelPage lang="ja" />)} />
          <Route path="/ja/place/regions/:code" element={placeRoute(<TravelPage lang="ja" />)} />
          <Route path="/ja/attractions/:id" element={placeRoute(<TravelPage lang="ja" />)} />
          <Route path="/ja/place/attractions/:id" element={placeRoute(<TravelPage lang="ja" />)} />
          <Route path="/zh-cn" element={placeRoute(<TravelPage lang="zh-CN" />)} />
          <Route path="/zh-cn/place" element={placeRoute(<TravelPage lang="zh-CN" />)} />
          <Route path="/zh-cn/regions/:code" element={placeRoute(<TravelPage lang="zh-CN" />)} />
          <Route path="/zh-cn/place/regions/:code" element={placeRoute(<TravelPage lang="zh-CN" />)} />
          <Route path="/zh-cn/attractions/:id" element={placeRoute(<TravelPage lang="zh-CN" />)} />
          <Route path="/zh-cn/place/attractions/:id" element={placeRoute(<TravelPage lang="zh-CN" />)} />
          <Route path="/place" element={placeRoute(<PlacePage />)} />
          <Route path="/events" element={<TodayEventsRoute />} />
          <Route path="/en/place" element={placeRoute(<PlacePage />)} />
          {/* 혜택 링크 허브 — 한국어만 (P1). apex 는 서브도메인으로 넘긴다 */}
          <Route path="/deal" element={dealRoute(<DealPage />)} />
          {/* 랭킹 리더보드 — apex 는 서브도메인으로 넘긴다 (ADR-0081) */}
          <Route path="/rank" element={rankRoute(<RankPage />)} />
          {peerRoutesEnabled && <Route caseSensitive path="/prompts" element={<PeerPromptsPage />} />}
          {peerRoutesEnabled && <Route caseSensitive path="/prompts/new" element={<PeerPromptsPage create />} />}
          {peerRoutesEnabled && <Route caseSensitive path="/prompts/:id" element={<PeerPromptsPage />} />}
          {rankRoutesEnabled && <Route path="/cafe" element={<CafePage />} />}
          {rankRoutesEnabled && <Route path="/cafe/search" element={<CafePage />} />}
          {rankRoutesEnabled && <Route path="/cafe/filter" element={<CafePage />} />}
          {rankRoutesEnabled && <Route path="/cafe/results" element={<CafePage />} />}
          {rankRoutesEnabled && <Route path="/cafe/drink/:drinkName" element={<CafePage />} />}
          {rankRoutesEnabled && <Route path="/cafe/brand/:brandSlug" element={<CafePage />} />}
          {rankRoutesEnabled && <Route path="/cafe/drinks/:drinkKey" element={<CafePage />} />}
          {rankRoutesEnabled && <Route path="/boards/:slug" element={<RankBoardPage />} />}
          {/* 광고주 콘솔 — apex 는 서브도메인으로 넘긴다 (ADR-0098) */}
          <Route path="/ads" element={adsRoute(<AdsConsolePage view="dashboard" />)} />
          {adsRoutesEnabled && <Route path="/top-up" element={<AdsConsolePage view="top-up" />} />}
          {adsRoutesEnabled && <Route path="/campaigns/new" element={<AdsConsolePage view="campaign-new" />} />}
          {adsRoutesEnabled && <Route path="/campaigns/:id" element={<AdsConsolePage view="campaign" />} />}
          {adsRoutesEnabled && <Route path="/reports" element={<AdsConsolePage view="reports" />} />}
          {/* 블로그 — apex 는 서브도메인으로 넘긴다 (ADR-0072) */}
          <Route path="/blog" element={blogRoute(<BlogHomePage />)} />
          {blogRoutesEnabled && <Route path="/posts/:slug" element={<BlogPostPage />} />}
          {blogRoutesEnabled && <Route path="/c/*" element={<BlogCategoryPage />} />}
          {blogRoutesEnabled && <Route path="/authors/:handle" element={<BlogAuthorPage />} />}
          {blogRoutesEnabled && <Route path="/studio" element={<BlogStudioPage />} />}
          {blogRoutesEnabled && <Route path="/studio/write" element={<BlogEditorPage />} />}
          {blogRoutesEnabled && <Route path="/studio/edit/:id" element={<BlogEditorPage />} />}
          {/* 로그인은 apex 한 곳 (ADR-0079). 서브도메인으로 직접 들어오면 apex 로 보낸다 —
              여기서 그리면 OAuth 콜백이 그 호스트로 잡혀 등록되지 않은 redirect_uri 가 된다. */}
          {/* 로그인은 apex 한 곳이다 (ADR-0079). 서브도메인으로 직접 들어오면 apex 로 보낸다 —
              여기서 그리면 OAuth 콜백이 그 호스트로 잡혀 등록되지 않은 redirect_uri 가 된다. */}
          <Route
            path="/login"
            element={isProd1989vHost && !isApexProd ? <LoginHostRedirect /> : <LoginPage />}
          />
          {/* 관광지 상세 — 고유명사 검색의 착지점 (ADR-0062). place 호스트가 정규 주소 */}
          {/* 지역 페이지 — 지역 단위 질의의 착지점 (ADR-0071). place 호스트가 정규 주소 */}
          <Route path="/regions/:code" element={placeRoute(<RegionPage />)} />
          <Route path="/en/regions/:code" element={placeRoute(<RegionPage />)} />
          <Route path="/regions/:code/:attr" element={placeRoute(<PlaceLandingRoute />)} />
          <Route path="/en/regions/:code/:attr" element={placeRoute(<PlaceLandingRoute />)} />
          <Route path="/guides" element={placeRoute(<GuideIndexPage />)} />
          <Route path="/guides/:slug" element={placeRoute(<GuidePage />)} />
          <Route path="/place/regions/:code" element={placeRoute(<RegionPage />)} />
          <Route path="/en/place/regions/:code" element={placeRoute(<RegionPage />)} />
          <Route path="/markets" element={placeRoute(<MarketSearchPage />)} />
          <Route path="/en/markets" element={placeRoute(<MarketSearchPage />)} />
          <Route path="/markets/:marketId/manage" element={placeRoute(<MarketManagePage />)} />
          <Route path="/en/markets/:marketId/manage" element={placeRoute(<MarketManagePage />)} />
          <Route path="/attractions/:id/market" element={placeRoute(<MarketMapPage />)} />
          <Route path="/en/attractions/:id/market" element={placeRoute(<MarketMapPage />)} />
          <Route path="/attractions/:id" element={placeRoute(<AttractionPage />)} />
          <Route path="/en/attractions/:id" element={placeRoute(<AttractionPage />)} />
          <Route path="/place/attractions/:id" element={placeRoute(<AttractionPage />)} />
          <Route path="/en/place/attractions/:id" element={placeRoute(<AttractionPage />)} />

          {/* 개명된 게임의 옛 주소 — 색인·공유 링크가 죽지 않게 새 슬러그로 넘긴다.
              슬러그를 바꿀 때마다 여기 한 줄이 늘어난다 (DB 는 새 슬러그만 안다). */}
          <Route path="/games/rustveil-holdout" element={<Navigate to="/games/deadline" replace />} />
          <Route path="/en/games/rustveil-holdout" element={<Navigate to="/en/games/deadline" replace />} />

          {/* 파티 세션 (ADR-0092) — 방장은 /party, 초대받은 사람은 /party/<방 코드>.
              초대 링크에 이름을 싣지 않으므로 주소에 남는 것은 방 코드뿐이다. */}
          <Route path="/draw" element={gameRoute(<DrawPage />)} />
          <Route path="/en/draw" element={gameRoute(<DrawPage />)} />
          <Route path="/party" element={gameRoute(<PartyPage />)} />
          <Route path="/party/:room" element={gameRoute(<PartyPage />)} />
          <Route path="/en/party" element={gameRoute(<PartyPage />)} />
          <Route path="/en/party/:room" element={gameRoute(<PartyPage />)} />

          {/* 이 기기의 플레이 기록 — 개인 화면이라 noindex, 프리렌더·sitemap 에 넣지 않는다 */}
          <Route path="/history" element={gameRoute(<GameHistoryPage />)} />
          <Route path="/en/history" element={gameRoute(<GameHistoryPage />)} />
          {/* 게임 호스트의 루트(/, /en)는 게임 홈이고, /games 는 정렬 · 장르 · 태그로 전체를 훑는 목록이다 */}
          <Route path="/games" element={gameRoute(<GamesPage />)} />
          <Route path="/games/genre/:genre" element={gameRoute(<GamesPage />)} />
          <Route path="/games/:slug" element={gameRoute(<GameDetailPage />)} />
          {/* /en 루트는 호스트 성격을 따른다 — place 호스트: K-관광 영문, 그 외: 게임 허브 영문 */}
          <Route path="/en" element={isPlaceHost ? <PlacePage /> : gameRoute(<GameHomePage />)} />
          <Route path="/en/games" element={gameRoute(<GamesPage />)} />
          <Route path="/en/games/genre/:genre" element={gameRoute(<GamesPage />)} />
          <Route path="/en/games/:slug" element={gameRoute(<GameDetailPage />)} />

          {/* 흡수 sub-app 슬롯 (P2 통합 대상) */}
          {/* 어드민은 admin.1989v.com 한 곳뿐이다 — 공개 포털 번들에 어드민 코드를 넣지
              않는다(2026-08-09, ADR-0063). 기존 링크만 정식 호스트로 넘긴다. */}
          <Route path="/admin/*" element={<AdminHostRedirect />} />
          <Route path="/quant/*" element={<QuantApp />} />
          <Route path="/gifticon/*" element={<GifticonApp />} />
          <Route path="/agent-viewer/*" element={<AgentViewerApp />} />

          {/* 없는 주소. 이 줄이 없으면 `<Routes>` 가 아무것도 그리지 않아 셸의 기본 타이틀에
              빈 본문인 200 페이지가 남는다 — nginx 가 SPA 폴백이라 상태 코드로는 못 가르고,
              검색엔진에는 제목이 같은 빈 문서가 무수히 많은 사이트로 보인다. noindex 가
              서버 상태 코드를 대신한다 (NotFoundPage). */}
          <Route path="/support" caseSensitive element={<SupportPage />} />
          <Route path="/support/mine" caseSensitive element={<SupportPage />} />
          <Route path="/support/requests/:id" caseSensitive element={<SupportPage />} />
          <Route path="/support/admin" caseSensitive element={<SupportAdminRedirect />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </Suspense>
      {/* 모바일 앱 셸 — 탭바 + 스택 전환 방향 판정 (kh-motion-app-shell spec §4) */}
      <AppShellChrome />
      </AppInstallProvider>
    </BrowserRouter>
  );
}

export default App;
