import { readFileSync } from 'node:fs';
import { SPACE_EXHIBITS, SPACE_EXPERIENCES } from '../src/pages/spaces/experiences.mjs';
import publicGames from '../src/seo/generated/publicGames.json' with { type: 'json' };
import { firstPublicationsFromEnv, mergeGameManifests } from './merge-game-manifests.mjs';
import { drawCopy } from '../src/seo/gameEditorial.mjs';
import { DRAW_UPDATED_AT, gameDetailLastmod, gameHubLastmod } from '../src/seo/gameContentDates.mjs';
import { gamePlayGuide, gameSelectionGuide } from '../src/seo/gameGuide.mjs';
/**
 * 빌드 후 SEO 정적 자산 생성기.
 *
 * portal-fe 는 CSR SPA 라 초기 HTML 에 게임 정보가 전혀 없다. 네이버도 JS 렌더링을
 * 지원하지만 초기 HTML 콘텐츠를 권장하며, 메신저 언퍼러에는 정적 메타가 필요하다. `vite build`
 * 산출물의 index.html 을 틀로 삼아 게임 페이지별 메타·본문을 심은 정적 HTML 을 미리 찍어둔다.
 * 자산(script/link) 태그는 index.html 것을 그대로 물려받으므로 SPA 는 정상 부팅한다.
 *
 * API 가 닿지 않으면 프리렌더는 건너뛰고 robots/sitemap 만 남긴 뒤 성공으로 끝낸다 —
 * SEO 자산 때문에 이미지 빌드가 깨지면 안 된다.
 */
import { createHash } from 'node:crypto';
import { existsSync } from 'node:fs';
import { mkdir, readdir, readFile, writeFile } from 'node:fs/promises';
import { basename, dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import {
  attractionPath,
  marketIndexMeta,
  PLACE_EVENT_TYPES,
  placeItemListJsonLd,
  regionMeta,
  regionIntro,
  regionVisitGuide,
  touristDestinationJsonLd,
  BRAND,
  GAME_ORIGIN,
  PORTAL_ORIGIN,
  TRUST_LINKS,
  RESUME_ORIGIN,
  ADS_ORIGIN,
  ADS_BRAND,
  adsConsoleMeta,
  breadcrumbJsonLd,
  collectionPageJsonLd,
  descriptionOf,
  detailMeta,
  drawMeta,
  gameDiscoveryLinks,
  gamePath,
  gamePlayerLabel,
  gameUrl,
  genreLabelOf,
  genreMeta,
  genreSlug,
  hreflangAlternates,
  hubMeta,
  gameHubHero,
  gameHubHeroText,
  gameHubIntro,
  gameHubGuide,
  HUB_OG_IMAGE,
  itemListJsonLd,
  OG_IMAGE_H,
  OG_IMAGE_W,
  socialImage,
  socialImageIsSmall,
  titleOf,
  videoGameJsonLd,
  websiteJsonLd,
  PLACE_BRAND_EN,
  PLACE_BRAND_KO,
  PLACE_ORIGIN,
  PORTAL_BRAND,
  PORTAL_PAGES,
  placeBrand,
  attractionHreflangAlternates,
  placeHreflangAlternates,
  PLACE_HUB_LANGS,
  placeFeed,
  placeHubMeta,
  placeHubIntro,
  TODAY_EVENTS_META,
  placePath,
  placeUrl,
  regionDisplayName,
  regionPath,
  regionUrl,
  portalUrl,
  DEAL_ORIGIN,
  DEAL_BRAND,
  DEAL_AFFILIATE_NOTE,
  DEAL_CONDITIONS_NOTE,
  dealOfferKind,
  DEAL_SITE_NAME,
  dealHubMeta,
  dealUrl,
  RANK_BRAND,
  RANK_SITE_NAME,
  RANK_ORIGIN,
  RANK_COVERAGE_NOTE,
  RANK_GAS_SOURCE,
  rankHubMeta,
  peerPromptsMeta,
  cafeBrandPath,
  cafeMeta,
  cafeRelatedDrinkNames,
  CAFE_INDEX_MIN_BRANDS,
  rankUrl,
  BLOG_ORIGIN,
  BLOG_BRAND,
  blogAuthorUrl,
  blogCategoryMeta,
  blogCategoryUrl,
  blogHubMeta,
  blogPostUrl,
  ADSENSE_HOSTS,
  adsTxt,
  SEO_MULTI_ATTR,
  personJsonLd,
  ogCardUrl,
  imageMimeType,
  TECH_CATEGORY_KO,
  definedTermSetJsonLd,
  techCategorySlug,
  techGlossaryMeta,
  techGlossaryPath,
  techGlossaryUrl,
  techArticleJsonLd,
  ABOUT_SECTIONS,
  PLACE_LANDING_ATTRS,
  PLACE_LANDING_MIN_RESULTS,
  PLACE_LANDINGS_INDEXABLE,
  SIGHT_CATEGORIES,
  landingAsOf,
  landingMeta,
  landingPath,
  placeCategoryLabel,
  sourceText,
  GUIDE_DRAFT_BAND,
  GUIDE_INDEX_META,
  guideCard,
  guideCardAsOf,
  guideMeta,
  guidePath,
  guideUrl,
  kstDate,
} from '../src/seo/copy.mjs';
import { DATA_SOURCES, DATA_SOURCE_NOTICES } from '../src/seo/dataSources.mjs';
import { STATUS_LABEL, assertDrill } from '../src/pages/tech/drillModel.mjs';
import { DRILL_PAGES } from '../src/pages/tech/drillPages.mjs';

const MULTI = SEO_MULTI_ATTR;

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const DIST = resolve(ROOT, 'dist');
// render-content.mjs 가 빌드 체인 앞단에서 만든다 (커밋하지 않는 산출물) — 드릴다운 도메인마다 한 장
const techDrillJson = (domain) => resolve(ROOT, `src/pages/tech/generated/${domain}-drill.json`);
// vite build 매니페스트 — 드릴다운 페이지의 지연 청크 이름을 읽는다(build.manifest)
const VITE_MANIFEST = resolve(DIST, '.vite/manifest.json');
// 속성 랜딩 목록 — select-place-landings.mjs 가 만들고 커밋한다. 빌드는 읽기만 한다
const PLACE_LANDINGS_JSON = resolve(ROOT, 'src/content/place-landings.json');
// 편집 페이지 생성 JSON — render-content 가 src/content/guides/*.md 에서 만든다(0장이어도 폴더는 있다)
const GUIDES_JSON_DIR = resolve(ROOT, 'src/pages/place/generated/guides');
const API_ORIGIN = process.env.SEO_API_ORIGIN || 'https://api.1989v.com';
const LANGS = ['ko', 'en'];
const GENRES = ['DEFENSE', 'ACTION', 'STRATEGY', 'RPG', 'ARCADE', 'PUZZLE', 'VERSUS', 'CASUAL', 'DECIDER'];

const GAME_HOST = new URL(GAME_ORIGIN).host;
const PORTAL_HOST = new URL(PORTAL_ORIGIN).host;
const PLACE_HOST = new URL(PLACE_ORIGIN).host;

/**
 * 열거 샤드 = 법정동 시도코드 17개 (ADR-0071 의 지역 축과 동일).
 *
 * 무필터 조회는 상위 10,000건(OpenSearch from+size 창)에서 잘리므로 지역으로 잘라 훑는데,
 * 축이 중요하다 — 구 TourAPI areaCode 는 폐기 중이라 문서의 ~43% 에서 비어 있어
 * (tour-api-field-drift, 2026-08-17 실측) 그 축으로 훑으면 그만큼 sitemap 에서 빠진다.
 * 법정동 코드는 신체계가 원천에서 채워 주는 현행 축이다.
 *
 * admin-regions API 로 열거하지 않고 정적 목록을 쓰는 이유: 색인 열거가 그 API 장애에
 * 연쇄되지 않아야 하고(fail-soft 독립), 시도 17개는 법으로 고정된 집합이라 바뀌는 시점
 * (행정구역 개편)에는 어차피 admin_regions 재적재와 함께 이 한 줄을 고치면 된다.
 * 강원 51·전북 52 는 특별자치도 승격 후 코드다 (admin_regions 실측과 일치해야 한다).
 * 광주 29·전남 46 은 전남광주통합특별시 12 로 합쳐졌다 — 원천이 12 로만 주므로 옛 코드로 훑으면
 * 그 지역 관광지가 sitemap 에서 통째로 빠진다. 옛 지역 주소는 nginx 가 /regions/12 로 301 한다.
 */
export const SIDO_CODES = [
  '11', '12', '26', '27', '28', '30', '31', '36', // 서울·전남광주통합·부산·대구·인천·대전·울산·세종
  '41', '43', '44', '47', '48', '50', '51', '52', // 경기·충북·충남·경북·경남·제주·강원·전북
];
const RESUME_HOST = new URL(RESUME_ORIGIN).host;
const DEAL_HOST = new URL(DEAL_ORIGIN).host;
const BLOG_HOST = new URL(BLOG_ORIGIN).host;
const RANK_HOST = new URL(RANK_ORIGIN).host;
const ADS_HOST = new URL(ADS_ORIGIN).host;

/**
 * 일부 섹션만 조회에 실패했을 때 던진다 — **빌드를 세운다.**
 *
 * 2026-08-22 사고: 게임 카탈로그 조회만 실패하고 나머지(관광지·지역·포털)는 성공했다.
 * 스크립트는 경고만 남기고 성공으로 끝냈고, `prerender/games/` 가 통째로 빠진 이미지가
 * 배포되어 **전 게임의 공유 카드가 기본 메타로 떨어졌다.** 빌드는 초록불이었다.
 *
 * 왜 빌드를 세우는 쪽이 안전한가: 실패하면 Argo 가 직전 이미지를 유지하는데, 그 이미지에는
 * 정상 프리렌더가 들어 있다. 즉 **세우는 것이 곧 좋은 상태를 지키는 것**이다. 반대로 통과시키면
 * 나쁜 상태로 덮어쓰고, 아무도 모른 채 며칠이 간다.
 */
export class PartialSeoFailure extends Error {}

// 직접 실행일 때만 돈다 — 렌더 함수 단위 테스트(vitest)가 import 만으로
// 운영 API 를 두드리는 일이 없어야 한다.
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((err) => {
    if (err instanceof PartialSeoFailure) {
      console.error(`[seo] ${err.message}`);
      process.exit(1);
    }
    console.warn(`[seo] 프리렌더 실패 — SPA 만 배포됩니다: ${err.message}`);
    process.exit(0);
  });
}

let footerServices = [];

async function main() {
  try { footerServices = await getJson("/api/v1/display/services"); } catch { footerServices = []; }
  const shell = await readFile(resolve(DIST, 'index.html'), 'utf8');
  if (!shell.includes('<!--seo:start-->')) {
    throw new Error('index.html 에 <!--seo:start--> 마커가 없습니다');
  }

  const { games, places, regions, landingList, landingResults, regionTops, guides, guideCards, blog, concepts, dealSections, rankBoards, cafeDrinks, cafeBrands } =
    await fetchSeoSections();
  // 속성 랜딩 — 산출물을 먼저 만들어 품질 게이트(title·description 중복)를 쓰기 전에 통과시킨다
  const landing = placeLandingPages(shell, { landings: landingList, regions, results: landingResults });
  for (const warning of landing.warnings) console.warn(`[seo] ${warning}`);
  // 편집 페이지 — published 카드 404 는 여기서 빌드를 세운다(쓰기 전에)
  const guidePages = placeGuidePages(shell, { guides, cards: guideCards, landingPages: landing.pages, buildDate: kstDate() });
  for (const warning of guidePages.warnings) console.warn(`[seo] ${warning}`);

  // 드릴다운 본문은 API 가 아니라 레포의 드릴다운 데이터에서 나온다 — 없으면 렌더 단계가 빠진 빌드라 세운다
  const techDrills = {};
  // 지연 청크 미리 받기는 덤이다 — 매니페스트가 없으면(로컬 빌드 설정 차이) 경고만 하고 태그 없이 찍는다
  let manifest = null;
  try {
    manifest = JSON.parse(await readFile(VITE_MANIFEST, 'utf8'));
  } catch (err) {
    console.warn(`[seo] vite 매니페스트를 못 읽어 드릴다운 청크 미리 받기를 뺀다 (${VITE_MANIFEST}): ${err.message}`);
  }
  const techDrillPreloads = {};
  for (const page of DRILL_PAGES) {
    techDrillPreloads[page.path] = manifest ? drillPreloadTags(manifest, page, shell) : '';
    const file = techDrillJson(page.domain);
    try {
      techDrills[page.path] = JSON.parse(await readFile(file, 'utf8'));
      assertTechDrillGenerated(techDrills[page.path]);
    } catch (err) {
      throw new PartialSeoFailure(`${page.title} 생성 JSON 을 쓸 수 없습니다 (${file}): ${err.message}`);
    }
  }

  await writeRobotsAndSitemaps(games, places, regions, blog, rankBoards, dealSections, concepts, landing.pages, guidePages, cafeDrinks, cafeBrands);
  await renderPortalPages(shell, concepts, { techDrills, techDrillPreloads });
  await renderTechGlossaries(shell, concepts);
  const hubPages = await renderPlaceHubs(shell, places, regions, { guidesListed: guidePages.index != null });
  for (const { path, html } of rankEventPages(shell)) await emit(path, html);
  for (const { path, html } of placeMarketPages(shell)) await emit(path, html);
  const regionPages = await renderPlaceDetails(shell, places, regions, { regionTops, landingPages: landing.pages });
  const depth = placeLinkDepth([...hubPages, ...regionPages], places);
  console.log(`[seo] place 티어 A 중 깊이 3 안 ${LANGS.map((lang) => `${lang} ${depth[lang].within}/${depth[lang].total}`).join(' · ')}`);
  for (const { path, html } of landing.pages) await emit(path, html);
  if (landing.pages.length > 0) console.log(`[seo] place 속성 랜딩 프리렌더 ${landing.pages.length}장`);
  for (const { path, html } of [...guidePages.pages, ...(guidePages.index ? [guidePages.index] : [])]) await emit(path, html);
  if (guidePages.pages.length > 0) console.log(`[seo] place 편집 페이지 프리렌더 ${guidePages.pages.length}장`);
  await renderDealHub(shell, dealSections);
  await renderRankHub(shell, rankBoards, cafeDrinks, cafeBrands);
  await renderAdsConsoleShell(shell);
  await renderBlogHub(shell, blog);
  for (const { path, html } of blogCategoryPages(shell, blog)) await emit(path, html);
  await writeDioramaPages();

  if (games.length === 0) {
    console.warn('[seo] 게임 카탈로그가 비어 게임 프리렌더를 건너뜁니다');
    return;
  }

  let count = 0;
  for (const lang of LANGS) {
    const hub = renderHub(shell, lang, games);
    const list = renderHub(shell, lang, games, 'list');
    // /(게임 호스트 루트) · /en 은 게임 홈, /games · /en/games 는 전체 목록 — 제목만 다르고 canonical 은 하나
    if (lang === 'ko') {
      await emit(`prerender/_hosts/${GAME_HOST}.html`, hub);
      await emit('prerender/games/index.html', list);
    } else {
      await emit(`prerender/_hosts/${GAME_HOST}.en.html`, hub);
      await emit('prerender/en/index.html', hub);
      await emit('prerender/en/games/index.html', list);
    }
    count += 2;

    const prefix = lang === 'en' ? 'prerender/en' : 'prerender';
    await emit(`${prefix}/draw.html`, renderDraw(shell, lang));
    count += 1;
    for (const genre of GENRES) {
      const inGenre = games.filter((g) => g.genre === genre);
      if (inGenre.length === 0) continue;
      await emit(`${prefix}/games/genre/${genreSlug(genre)}.html`, renderGenre(shell, lang, genre, inGenre, games));
      count += 1;
    }
    for (const game of games) {
      await emit(`${prefix}/games/${game.slug}.html`, renderDetail(shell, lang, game, games));
      count += 1;
    }
  }
  console.log(`[seo] 프리렌더 ${count}개 페이지 · 게임 ${games.length}종 (${API_ORIGIN})`);
}

/**
 * 색인 조회 단계 — 섹션별 성패를 모아 **일부만 실패**했으면 빌드를 세운다(PartialSeoFailure).
 * 조회 함수는 주입받는다: 테스트가 운영 API 없이 가드 자체를 검증한다.
 */
export async function fetchSeoSections(loaders = defaultSeoLoaders()) {
  // 섹션별 성패를 남긴다 — 끝에서 '일부만 실패' 를 가려내 빌드를 세운다 (PartialSeoFailure)
  const fetched = [];
  const failed = [];

  // 카탈로그를 못 받아도 robots/sitemap 은 남긴다 — 포털 색인까지 같이 죽으면 안 된다
  let games = [];
  try {
    games = await loaders.games();
    fetched.push('games');
  } catch (err) {
    failed.push('games');
    console.warn(`[seo] 게임 카탈로그 조회 실패 (${API_ORIGIN}): ${err.message}`);
  }
  // 관광지 전량은 sitemap·허브 링크·지역 대표 관광지의 재료다. 상세 HTML 은 찍지 않는다 —
  // search 가 요청 때 서버 렌더한다(ADR-0103, ADR-0062 §8 대체).
  let places = { ko: [], en: [] };
  let regions = { ko: [], en: [] };
  try {
    places = await loaders.places();
    regions = await loaders.regions();
    fetched.push('places');
  } catch (err) {
    // 조각이 조회 창을 넘은 것은 일시 장애가 아니라 sitemap 이 조용히 잘리는 상태다 — 그대로 빌드를 세운다
    if (err instanceof PartialSeoFailure) throw err;
    failed.push('places');
    console.warn(`[seo] 관광지 색인 조회 실패: ${err.message}`);
  }

  // 속성 랜딩 — 항목마다 필터 질의 1회. 하나만 실패해도 섹션 실패다(빠진 랜딩은 nginx 가 404 로 낸다).
  // 모집단(지역 페이지가 있는 시군구)을 알아야 하므로 지역 색인이 성공했을 때만 조회한다 —
  // 지역 색인이 실패했으면 이미 그 섹션이 실패로 잡혀 있다.
  let landingList = [];
  let landingResults = new Map();
  // 시군구 대표 관광지 — 시군구마다 질의 1회. 받은 결과를 지역 색인(places)의 id 로 거르므로 그 섹션이 성공했을 때만 부른다
  let regionTops = new Map();
  if (fetched.includes('places')) {
    try {
      landingList = await loaders.landingList();
      landingResults = await loaders.landings(landingList, regions);
      fetched.push('place-landings');
    } catch (err) {
      failed.push('place-landings');
      console.warn(`[seo] 속성 랜딩 조회 실패: ${err.message}`);
    }
    try {
      regionTops = await loaders.regionTops(regions);
      fetched.push('place-region-tops');
    } catch (err) {
      regionTops = new Map();
      failed.push('place-region-tops');
      console.warn(`[seo] 시군구 대표 관광지 조회 실패: ${err.message}`);
    }
  }

  // 편집 페이지 — 원본은 레포(생성 JSON)이고 카드만 API 다. 관광지마다 상세 1회, 404 는 null 로 남겨
  // 판단(draft 는 빼고 경고 · published 는 빌드 실패)은 placeGuidePages 가 한다. 그 밖의 실패는 섹션 실패다.
  let guides = [];
  let guideCards = new Map();
  try {
    guides = await loaders.guides();
    guideCards = await loaders.guideCards(guides);
    fetched.push('guides');
  } catch (err) {
    guides = [];
    failed.push('guides');
    console.warn(`[seo] 편집 페이지 카드 조회 실패: ${err.message}`);
  }

  // 블로그는 색인 대상이다 (deal/resume 과 반대) — 목록·카테고리·작성자 URL 이 sitemap 에 들어간다
  let blog = { posts: [], categories: [] };
  try {
    blog = await loaders.blog();
    fetched.push('blog');
  } catch (err) {
    failed.push('blog');
    console.warn(`[seo] 블로그 색인 조회 실패: ${err.message}`);
  }

  // 개념 사전 — 분류별 용어집의 재료다. 색인 대상이라 가드 안에 둔다.
  let concepts = [];
  try {
    concepts = await loaders.concepts();
    fetched.push('concepts');
  } catch (err) {
    failed.push('concepts');
    console.warn(`[seo] 개념 사전 조회 실패: ${err.message}`);
  }

  // 혜택 허브는 2026-08-24 부터 색인 대상이다 (ADR-0069 개정) — 오퍼가 본문이자 llms.txt 이므로
  // 조회 실패는 곧 "빈 카탈로그가 색인되는" 상태다. 가드 안에 둔다.
  let dealSections = [];
  try {
    dealSections = await loaders.deal();
    fetched.push('deal');
  } catch (err) {
    failed.push('deal');
    console.warn(`[seo] 혜택 카탈로그 조회 실패: ${err.message}`);
  }

  // 카페 음료별 비교 — 색인하는 문서라 가드 안에 둔다. 조회가 빠지면 비교 페이지가 통째로 사라진다.
  let cafeDrinks = [];
  let cafeBrands = [];
  try {
    cafeDrinks = await loaders.cafe();
    cafeBrands = await loaders.cafeBrands();
    fetched.push('cafe');
  } catch (err) {
    failed.push('cafe');
    console.warn(`[seo] 카페 음료 비교 조회 실패: ${err.message}`);
  }

  // 랭킹은 **부분 실패 가드 밖**이다. 두 가지가 겹쳐서다:
  //   ① 보드는 첫 수집이 끝나야 생긴다 — 빈 결과가 정상 상태라 "손실"과 구분되지 않는다
  //   ② FE 빌드 시점에 백엔드가 아직 이 엔드포인트를 갖고 있지 않을 수 있다(첫 배포)
  // 여기서 빌드를 세우면 첫 배포 자체가 막힌다. 대신 경고를 남기고 sitemap 을 비운다.
  let rankBoards = [];
  try {
    rankBoards = await loaders.rank();
  } catch (err) {
    console.warn(`[seo] 랭킹 보드 조회 실패(첫 배포/첫 수집 전이면 정상): ${err.message}`);
  }

  // **일부만 실패**했으면 여기서 세운다. 전부 실패한 경우(API 자체가 죽은 상황)는
  // 통과시킨다 — 그때는 백엔드 장애가 이미 드러나 있고, FE 만 올려야 할 이유가 있을 수 있다.
  // 위험한 것은 조용한 부분 손실이지 명백한 전면 장애가 아니다.
  if (failed.length > 0 && fetched.length > 0) {
    throw new PartialSeoFailure(
      `일부 색인 조회만 실패했습니다 (성공: ${fetched.join(', ')} / 실패: ${failed.join(', ')}). ` +
        '이대로 배포하면 실패한 섹션의 프리렌더가 통째로 사라진 이미지가 나갑니다 — ' +
        '빌드를 세웁니다. 재시도하면 대개 해소됩니다.',
    );
  }

  return { games, places, regions, landingList, landingResults, regionTops, guides, guideCards, blog, concepts, dealSections, rankBoards, cafeDrinks, cafeBrands };
}

function defaultSeoLoaders() {
  return {
    games: fetchCatalog,
    places: fetchAttractionIndex,
    regions: fetchRegionIndex,
    landingList: async () => JSON.parse(await readFile(PLACE_LANDINGS_JSON, 'utf8')),
    landings: (list, regions) => fetchPlaceLandings(list, regions),
    regionTops: (regions) => fetchRegionTops(regions),
    guides: readGuides,
    guideCards: (list) => fetchPlaceGuideCards(list),
    blog: fetchBlogIndex,
    concepts: fetchConcepts,
    deal: fetchDealSections,
    rank: fetchRankingBoardIndex,
    cafe: fetchCafeDrinkComparisons,
    cafeBrands: fetchCafeBrandMenus,
  };
}

// ─── 카탈로그 ────────────────────────────────────────────────────────────────

/** @param {{ notFound?: boolean }} [opts] notFound 면 404 를 예외 대신 null 로 돌려준다 */
async function getJson(path, { notFound = false } = {}) {
  const request = () => fetch(`${API_ORIGIN}${path}`, { signal: AbortSignal.timeout(15_000) });
  let res = await request();
  // 게이트웨이가 한 주소의 호출 속도를 제한한다(ADR-0121) — 한도가 다시 차기를 기다린다
  for (let retry = 0; res.status === 429 && retry < 5; retry += 1) {
    await new Promise((done) => setTimeout(done, 3000));
    res = await request();
  }
  if (notFound && res.status === 404) return null;
  if (!res.ok) throw new Error(`GET ${path} → ${res.status}`);
  const body = await res.json();
  if (!body.success) throw new Error(`GET ${path} → ${body.error?.code}`);
  return body.data;
}

/**
 * 개념 사전 전량. 162개라 한 번에 받는다 — 페이지를 나누면 분류별 묶음이 잘린다.
 * 상세는 부르지 않는다: 용어집이 쓰는 것은 이름·분류·풀이·동의어뿐이고, 그건 목록에 다 있다.
 */
async function fetchConcepts() {
  const page = await getJson('/api/v1/concepts?size=500');
  return page.content ?? [];
}

/**
 * @typedef {object} FetchCatalogOptions
 * @property {typeof getJson} [api]
 * @property {import('./game-publication.mjs').GamePublications} [publications]
 * @property {string[]} [firstPublications]
 */

/**
 * 목록(요약) + 상세(설명·갱신시각)를 합쳐 프리렌더에 필요한 필드를 모두 채운다
 * @param {FetchCatalogOptions} [options]
 */
export async function fetchCatalog({ api = getJson, publications = publicGames, firstPublications = firstPublicationsFromEnv() } = {}) {
  const summaries = [];
  let number = 0;
  while (true) {
    const page = await api(`/api/v1/games?sort=new&page=${number}&size=300`);
    summaries.push(...(page.content ?? []));
    if (!Number.isInteger(page.totalPages) || ++number >= page.totalPages) break;
  }
  const details = [];
  const CONCURRENCY = 8;
  for (let i = 0; i < summaries.length; i += CONCURRENCY) {
    const chunk = await Promise.all(
      summaries.slice(i, i + CONCURRENCY).map((s) =>
        api(`/api/v1/games/${s.slug}`, { notFound: true }).catch((err) => {
          console.warn(`[seo] ${s.slug} 상세 조회 실패 — 요약으로 대체: ${err.message}`);
          return { ...s, description: '', descriptionEn: null };
        }),
      ),
    );
    details.push(...chunk.filter(Boolean));
  }
  const merged = mergeGameManifests(details, publications.publicGames, publications.directOnly, firstPublications);
  // 전용 OG 카드(1200×630)가 있으면 그것을, 없으면 타이포 폴백 카드(make-og-cards.mjs 가
  // 굽는 public/og/games/<slug>.png)를, 그것도 없으면 목록 썸네일로 떨어진다.
  // 전용 아트는 게임 서브모듈(public/games)에, 폴백은 사이트(public/og)에 산다 —
  // 아트가 들어오면 폴백은 저절로 진다.
  for (const game of merged) {
    const art = `games/thumbs/og/${game.slug}.png`;
    const fallback = `og/games/${game.slug}.png`;
    if (existsSync(resolve(ROOT, 'public', art))) game.ogImageUrl = `/${art}`;
    else if (existsSync(resolve(ROOT, 'public', fallback))) game.ogImageUrl = `/${fallback}`;
  }
  // 목록 카드에 실을 썸네일. DB 의 thumbnailUrl 이 실물과 어긋난 게 있어(SPA 폴백이
  // index.html 을 200 으로 돌려준다) 존재 확인을 통과한 것만 <img> 로 내보낸다.
  for (const game of merged) {
    const url = game.thumbnailUrl;
    if (url?.startsWith('/') && existsSync(resolve(ROOT, 'public', url.slice(1)))) {
      game.thumbAsset = url;
    }
  }
  return merged;
}

/** 태그 교집합 → 같은 장르 순으로 관련 게임 (상세 페이지 내부 링크용) */
function relatedGames(game, games, limit = 6) {
  const tags = new Set(game.tags ?? []);
  return games
    .filter((g) => g.slug !== game.slug)
    .map((g) => ({
      game: g,
      score: (g.tags ?? []).filter((t) => tags.has(t)).length + (g.genre === game.genre ? 1 : 0),
    }))
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score || b.game.playCount - a.game.playCount)
    .slice(0, limit)
    .map((x) => x.game);
}

// ─── HTML 조립 ───────────────────────────────────────────────────────────────

function escapeHtml(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function metaTags({ title, description, canonical, lang, image, imageSmall, imageAlt,
                    alternates, feeds, jsonLd, noindex, siteName = BRAND }) {
  const lines = [
    `<title>${escapeHtml(title)}</title>`,
    `<meta name="description" content="${escapeHtml(description)}" />`,
    `<link rel="canonical" href="${canonical}" />`,
    `<meta property="og:type" content="website" />`,
    `<meta property="og:site_name" content="${escapeHtml(siteName)}" />`,
    `<meta property="og:title" content="${escapeHtml(title)}" />`,
    `<meta property="og:description" content="${escapeHtml(description)}" />`,
    `<meta property="og:url" content="${canonical}" />`,
    `<meta property="og:locale" content="${({ko:'ko_KR',en:'en_US',ja:'ja_JP','zh-CN':'zh_CN'})[lang] ?? 'ko_KR'}" />`,
    // 작은 썸네일로 큰 카드를 선언하면 뭉개진다 — 전용 OG 카드가 있을 때만 large
    `<meta name="twitter:card" content="${image && !imageSmall ? 'summary_large_image' : 'summary'}" />`,
    `<meta name="twitter:title" content="${escapeHtml(title)}" />`,
    `<meta name="twitter:description" content="${escapeHtml(description)}" />`,
  ];
  // 색인은 막되 크롤은 열어 둔다 — robots.txt 로 막으면 크롤러가 이 태그를 읽지 못해
  // URL 만 색인되고, 카카오톡/슬랙/X 언퍼러도 OG 를 못 가져간다.
  if (noindex) lines.push(`<meta name="robots" content="noindex, follow" />`);
  if (image) {
    lines.push(`<meta property="og:image" content="${image}" />`);
    lines.push(`<meta property="og:image:secure_url" content="${image}" />`);
    // 확장자에서 읽는다 — 고정 png 는 관광지 사진(TourAPI jpg)에 거짓 타입을 붙인다
    const mime = imageMimeType(image);
    if (mime) lines.push(`<meta property="og:image:type" content="${mime}" />`);
    if (!imageSmall) {
      // 크기를 명시하면 언퍼러가 이미지를 먼저 받아 재보지 않아도 카드를 그린다
      lines.push(`<meta property="og:image:width" content="${OG_IMAGE_W}" />`);
      lines.push(`<meta property="og:image:height" content="${OG_IMAGE_H}" />`);
    }
    if (imageAlt) lines.push(`<meta property="og:image:alt" content="${escapeHtml(imageAlt)}" />`);
    lines.push(`<meta name="twitter:image" content="${image}" />`);
    if (imageAlt) lines.push(`<meta name="twitter:image:alt" content="${escapeHtml(imageAlt)}" />`);
  }
  // hreflang·JSON-LD 는 `data-seo-multi` 를 달고 나간다. 이 표시는 useSeo 가 "내가 관리하는
  // 태그" 를 고르는 기준이고, 없으면 하이드레이션이 기존 것을 못 찾아 **같은 블록을 한 벌 더
  // 붙인다** — 2026-09-10 실측: 게임 상세·관광지 상세·블로그 글 모두 렌더 후 JSON-LD 4개
  // (VideoGame ×2, BreadcrumbList ×2). 관광지는 두 breadcrumb 의 내용까지 달라
  // (`…›서울특별시›경복궁` vs `…›경복궁`) 검색엔진이 어느 쪽을 쓸지 임의로 고르는 상태였다.
  for (const alt of alternates ?? []) {
    lines.push(`<link rel="alternate" hreflang="${alt.hreflang}" href="${alt.href}" ${MULTI} />`);
  }
  // 최근 갱신 피드 — useSeo `feeds` 가 같은 표시로 지우고 다시 단다
  for (const feed of feeds ?? []) {
    lines.push(
      `<link rel="alternate" type="application/rss+xml" title="${escapeHtml(feed.title)}" href="${feed.href}" ${MULTI} />`,
    );
  }
  for (const data of jsonLd ?? []) {
    // </script> 가 JSON 문자열에 섞이면 파서가 조기 종료된다
    lines.push(
      `<script type="application/ld+json" ${MULTI}>${JSON.stringify(data).replace(/</g, '\\u003c')}</script>`,
    );
  }
  return lines.join('\n    ');
}

function compose(shell, { lang, body, ...meta }) {
  return shell
    .replace('<html lang="ko">', `<html lang="${lang}">`)
    .replace(
      /<!--seo:start-->[\s\S]*?<!--seo:end-->/,
      `<!--seo:prerendered-->\n    ${metaTags({ lang, ...meta })}`,
    )
    .replace('<div id="root"></div>', `<div id="root">${body}</div>`);
}

/**
 * SPA 가 마운트되면 통째로 교체되는 임시 본문. 크롤러·JS 미실행 방문자에게
 * 실제 텍스트와 내부 링크를 보여주는 것이 목적이라 스타일은 최소로만 준다.
 */
/**
 * 색인 대상 호스트 전부. resume 는 색인 대상이 아니라 넣지 않는다 (ADR-0064).
 * apex 홈의 본문과 모든 프리렌더 페이지의 바닥글이 같은 목록을 쓴다.
 */
const SITE_LINKS = [
  [PORTAL_ORIGIN, '1989v'],
  [GAME_ORIGIN, '무료 웹게임'],
  [PLACE_ORIGIN, '한국 관광지 검색'],
  [BLOG_ORIGIN, '블로그'],
  [RANK_ORIGIN, '랭킹 리더보드'],
  [DEAL_ORIGIN, '혜택 링크 허브'],
];

/**
 * 모든 프리렌더 페이지의 바닥글 — 호스트 사이를 잇는 링크.
 *
 * 2026-09-13 실측: apex 홈만 다섯 허브로 링크하고, 허브 다섯은 **어느 쪽으로도 되돌아가는
 * 링크가 없었다.** sitemap 은 호스트 경계를 넘지 못하므로(ADR-0062 §5) 크롤러가 본
 * 사이트 그래프는 apex 에서 한 방향으로만 뻗은 나무였다 — 한 허브에 들어온 크롤러는
 * 거기서 끝난다. 화면의 GNB 는 JS 가 그리므로 크롤러 사본에는 없다.
 */
export function siteFooter(lang = 'ko', services = footerServices) {
  const en = lang === 'en';
  const english = ['1989v', 'Free web games', 'Explore Korea', 'Blog', 'Rankings', 'Deals'];
  const links = SITE_LINKS.flatMap(([href, label], i) => {
    if (href === RANK_ORIGIN && services.some(service => service.code === 'rank' && service.status !== 'OPEN')) {
      return [`<span>${en ? 'Rankings (coming soon)' : '랭킹 리더보드 (준비 중)'}</span>`];
    }
    return [`<a href="${escapeHtml(href)}">${escapeHtml(en ? english[i] : label)}</a>`];
  });
  links.push(...TRUST_LINKS.map(({ path, label, labelEn }) => `<a href="${PORTAL_ORIGIN}${path}">${escapeHtml(en ? labelEn : label)}</a>`));
  return `<footer><nav>${links.join(' · ')}</nav></footer>`;
}

function shellBody(inner, lang = 'ko') {
  return `<div style="max-width:1080px;margin:0 auto;padding:32px 20px;color:var(--ko-text-primary,#dce4f5);font-family:system-ui,-apple-system,'Apple SD Gothic Neo',sans-serif">${inner}${siteFooter(lang)}</div>`;
}

function gameLinkList(lang, games) {
  const items = games
    .map((g) => {
      const title = titleOf(g, lang);
      const genre = genreLabelOf(g.genre, lang);
      const href = gamePath(lang, `/games/${g.slug}`);
      return `<li><a href="${href}">${gameThumb(lang, g, title, genre)}${escapeHtml(title)}</a> · ${escapeHtml(genre)}</li>`;
    })
    .join('');
  return `<ul>${items}</ul>`;
}

/**
 * 목록 카드의 썸네일. 이게 없으면 프리렌더 HTML 에 <img> 가 한 장도 없어서
 * 구글 이미지 쪽 유입 경로가 통째로 비고, alt 에 실을 키워드도 같이 사라진다.
 * 실물 320×180 을 절반 크기로 표시한다 — 셸은 SPA 가 마운트되면 교체되는 임시 본문이다.
 */
/**
 * 상세 페이지 본인의 화면. 그 페이지에서 가장 값어치 있는 이미지인데 프리렌더에는 빠져 있었다.
 * 1200×630 카드가 있으면 그것을 쓴다 — 목록 썸네일(320×180)보다 이미지 검색에서 낫다.
 */
function detailHero(lang, game) {
  const src = game.ogImageUrl ?? game.thumbAsset;
  if (!src) return '';
  const title = titleOf(game, lang);
  const alt = lang === 'en' ? `${title} gameplay screenshot` : `${title} 게임 플레이 화면`;
  const [w, h] = game.ogImageUrl ? [600, 315] : [320, 180];
  return `<p><img src="${src}" width="${w}" height="${h}" alt="${escapeHtml(alt)}" /></p>`;
}

function gameThumb(lang, game, title, genre) {
  if (!game.thumbAsset) return '';
  const alt =
    lang === 'en' ? `${title} — ${genre} browser game screenshot` : `${title} — ${genre} 웹게임 화면`;
  return (
    `<img src="${game.thumbAsset}" width="160" height="90" loading="lazy" ` +
    `alt="${escapeHtml(alt)}" /> `
  );
}

function genreNav(lang, games) {
  const links = GENRES.filter((genre) => games.some((g) => g.genre === genre))
    .map(
      (genre) =>
        `<a href="${gamePath(lang, `/games/genre/${genreSlug(genre)}`)}">${escapeHtml(genreLabelOf(genre, lang))}</a>`,
    )
    .join(' · ');
  return `<nav aria-label="${lang === 'en' ? 'Genres' : '장르'}">${links}</nav>`;
}

/** 화면(GamesPage)과 같은 구조 — 첫 문단만 보이고 나머지는 details 안. 글은 전부 초기 HTML 에 있다. */
function renderGameHubGuide(lang) {
  const guide = gameHubGuide(lang);
  const selection = gameSelectionGuide(lang);
  const discovery = gameDiscoveryLinks(lang);
  return `<section class="games-guide games-about" aria-labelledby="games-guide-heading"><h2 id="games-guide-heading">${escapeHtml(guide.heading)}</h2>` +
    `<p>${escapeHtml(guide.paragraphs[0])}</p>` +
    `<details class="games-about-more"><summary>${escapeHtml(guide.more)}</summary>` +
    guide.paragraphs.slice(1).map((text) => `<p>${escapeHtml(text)}</p>`).join('') +
    `<h3>${escapeHtml(selection.heading)}</h3><p>${escapeHtml(selection.note)}</p>` +
    selection.groups.map((group) => `<div><h4>${escapeHtml(group.heading)}</h4><ul>` +
      group.picks.map((pick) => `<li><a href="${escapeHtml(pick.href)}">${escapeHtml(pick.title)}</a><p>${escapeHtml(pick.reason)}</p></li>`).join('') + '</ul></div>').join('') +
    `<nav>${guide.genres.map(({ href, label }) => `<a href="${escapeHtml(href)}">${escapeHtml(label)}</a>`).join('')}</nav>` +
    `<h3>${escapeHtml(discovery.heading)}</h3><ul>` +
    discovery.links.map((link) => `<li><a href="${escapeHtml(link.href)}">${escapeHtml(link.label)}</a></li>`).join('') + '</ul></details></section>';
}

function renderGameDiscoveryLinks(lang) {
  const { heading, links } = gameDiscoveryLinks(lang);
  return `<nav class="games-guide" aria-label="${escapeHtml(heading)}"><h2>${escapeHtml(heading)}</h2><ul>` +
    links.map((link) => `<li><a href="${escapeHtml(link.href)}">${escapeHtml(link.label)}</a></li>`).join('') + '</ul></nav>';
}

/** The public introduction only: names, local settings and invite state are never read. */
export function renderDraw(shell, lang) {
  const meta = drawMeta(lang);
  const copy = drawCopy(lang);
  return compose(shell, {
    lang, ...meta, image: HUB_OG_IMAGE, imageAlt: meta.heading,
    alternates: hreflangAlternates('/draw'),
    body: shellBody(`<h1>${escapeHtml(copy.heading)}</h1><p>${escapeHtml(copy.intro)}</p>` +
      `<section aria-labelledby="draw-guide-heading"><h2 id="draw-guide-heading">${escapeHtml(copy.guideHeading)}</h2><ol>` +
      copy.steps.map((step) => `<li>${escapeHtml(step)}</li>`).join('') +
      `</ol><p>${escapeHtml(copy.privacy)}</p></section>` + renderGameDiscoveryLinks(lang) +
      `<p><a href="${gamePath(lang)}">${lang === 'en' ? 'All browser games' : '전체 웹게임'}</a></p>`, lang),
  });
}

/** view — 'home' 은 게임 홈(루트), 'list' 는 전체 목록(/games). 화면의 제목 · 소개와 같은 글을 쓴다 */
export function renderHub(shell, lang, games, view = 'home') {
  const meta = hubMeta(lang, games.length);
  const hero = gameHubHero(lang);
  const intro = view === 'list'
    ? `<h1>${escapeHtml(meta.heading)}</h1><p class="games-subtitle">${escapeHtml(gameHubIntro(lang))}</p>`
    : `<h1>${escapeHtml(gameHubHeroText(lang))}</h1><p class="gh-hero-lead">${escapeHtml(hero.lead)}</p>`;
  const canonical = gameUrl(lang);
  return compose(shell, {
    lang,
    ...meta,
    canonical,
    image: HUB_OG_IMAGE,
    imageAlt: meta.heading,
    alternates: hreflangAlternates(''),
    jsonLd: [
      collectionPageJsonLd(lang, meta, canonical),
      itemListJsonLd(lang, games.slice(0, 30)),
      websiteJsonLd({ name: BRAND, url: GAME_ORIGIN }),
    ],
    body: shellBody(
      intro +
        genreNav(lang, games) +
        gameLinkList(lang, games) +
        renderGameHubGuide(lang), lang
    ),
  });
}

export function renderGenre(shell, lang, genre, inGenre, allGames) {
  const meta = genreMeta(lang, genre, inGenre);
  const canonical = gameUrl(lang, `/games/genre/${genreSlug(genre)}`);
  return compose(shell, {
    lang,
    ...meta,
    canonical,
    // 장르별 전용 카드는 만들지 않는다 — 8종을 따로 굽는 값어치보다 허브 카드가
    // 어디서나 같은 얼굴로 나가는 쪽이 낫다.
    image: HUB_OG_IMAGE,
    imageAlt: meta.heading,
    alternates: hreflangAlternates(`/games/genre/${genreSlug(genre)}`),
    jsonLd: [
      collectionPageJsonLd(lang, meta, canonical),
      itemListJsonLd(lang, inGenre),
      breadcrumbJsonLd(lang, [
        { name: lang === 'en' ? 'Games' : '게임', url: gameUrl(lang) },
        { name: meta.heading, url: canonical },
      ]),
    ],
    body: shellBody(
      `<h1>${escapeHtml(meta.heading)}</h1><p>${escapeHtml(meta.description)}</p>` +
        genreNav(lang, allGames) +
        gameLinkList(lang, inGenre) + renderGameDiscoveryLinks(lang), lang
    ),
  });
}

export function renderDetail(shell, lang, game, games) {
  const guide = gamePlayGuide(game.slug, lang);
  const instructions = guide ? `<section aria-labelledby="game-about-heading"><h2 id="game-about-heading">${lang === 'en' ? 'About' : '소개'}</h2><dl class="game-play-guide">` +
    guide.map((item) => `<div><dt>${escapeHtml(item.label)}</dt><dd>${escapeHtml(item.text)}</dd></div>`).join('') + '</dl></section>' : '';
  const meta = detailMeta(lang, game);
  const canonical = gameUrl(lang, `/games/${game.slug}`);
  const related = relatedGames(game, games);
  const genreHref = gamePath(lang, `/games/genre/${genreSlug(game.genre)}`);
  const rating =
    game.ratingCount > 0
      ? `<p>★ ${Number(game.ratingAvg).toFixed(1)} / 10 (${game.ratingCount}${lang === 'en' ? ' ratings' : '표'})</p>`
      : '';
  const play = game.entryUrl?.startsWith('/')
    ? `<p><a href="${game.entryUrl}">${lang === 'en' ? `Play ${escapeHtml(titleOf(game, lang))}` : `${escapeHtml(titleOf(game, lang))} 플레이하기`}</a></p>`
    : '';
  const hero = detailHero(lang, game);
  return compose(shell, {
    lang,
    ...meta,
    canonical,
    image: socialImage(game),
    imageSmall: socialImageIsSmall(game),
    imageAlt: titleOf(game, lang),
    alternates: hreflangAlternates(`/games/${game.slug}`),
    jsonLd: [
      videoGameJsonLd(lang, game),
      breadcrumbJsonLd(lang, [
        { name: lang === 'en' ? 'Games' : '게임', url: gameUrl(lang) },
        { name: genreLabelOf(game.genre, lang), url: gameUrl(lang, `/games/genre/${genreSlug(game.genre)}`) },
        { name: meta.heading, url: canonical },
      ]),
    ],
    body: shellBody(
      `<nav><a href="${gamePath(lang, '')}">${lang === 'en' ? 'Games' : '게임'}</a> › ` +
        `<a href="${genreHref}">${escapeHtml(genreLabelOf(game.genre, lang))}</a></nav>` +
        `<h1>${escapeHtml(meta.heading)}</h1>` +
        hero +
        // meta.description 은 검색결과용으로 154자에 잘린 값이다. 본문까지 그걸 쓰면
        // 길게 쓴 설명이 60% 넘게 버려진 채 나간다 — 본문에는 원문을 그대로 싣는다.
        `<p>${escapeHtml(descriptionOf(game, lang) || meta.description)}</p>` +
        instructions +
        (game.slug === 'marble-race' ? renderGameDiscoveryLinks(lang) : '') +
        '<ul>' +
        (game.playerMode || game.slug === 'landslide' ? `<li>${escapeHtml(gamePlayerLabel(game, lang))}</li>` : '') +
        (game.estimatedMinutes != null ? `<li>${escapeHtml(lang === 'en' ? `~${game.estimatedMinutes} min` : `약 ${game.estimatedMinutes}분`)}</li>` : '') +
        (game.supportsMobile === true ? `<li>${lang === 'en' ? 'Mobile' : '모바일 지원'}</li>` : '') +
        '</ul>' +
        rating +
        play +
        (related.length
          ? `<h2>${lang === 'en' ? 'More Games Like This' : '비슷한 게임 더 보기'}</h2>${gameLinkList(lang, related)}`
          : ''), lang
    ),
  });
}

// ─── robots · sitemap ───────────────────────────────────────────────────────

function isoDate(value) {
  const date = value ? new Date(value) : null;
  return date && !Number.isNaN(date.getTime()) ? date.toISOString().slice(0, 10) : null;
}

function urlEntry({ loc, lastmod, priority, alternates }) {
  const parts = [`    <loc>${loc}</loc>`];
  if (lastmod) parts.push(`    <lastmod>${lastmod}</lastmod>`);
  if (priority) parts.push(`    <priority>${priority}</priority>`);
  for (const alt of alternates ?? []) {
    parts.push(`    <xhtml:link rel="alternate" hreflang="${alt.hreflang}" href="${alt.href}" />`);
  }
  return `  <url>\n${parts.join('\n')}\n  </url>`;
}

function sitemapXml(entries) {
  return [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ...entries.map(urlEntry),
    '</urlset>',
    '',
  ].join('\n');
}

/** Actual game XML used by the build and focused integration tests. */
export function renderGameSitemap(games) {
  const gameEntries = [];
  for (const lang of LANGS) {
    gameEntries.push({
      loc: gameUrl(lang),
      lastmod: gameHubLastmod(games),
      priority: '1.0',
      alternates: hreflangAlternates(''),
    });
    gameEntries.push({ loc: gameUrl(lang, '/draw'), lastmod: DRAW_UPDATED_AT, priority: '0.8', alternates: hreflangAlternates('/draw') });
    for (const genre of GENRES) {
      if (!games.some((g) => g.genre === genre)) continue;
      const sub = `/games/genre/${genreSlug(genre)}`;
      gameEntries.push({ loc: gameUrl(lang, sub), priority: '0.8', alternates: hreflangAlternates(sub) });
    }
    for (const game of games) {
      const sub = `/games/${game.slug}`;
      gameEntries.push({
        loc: gameUrl(lang, sub),
        lastmod: gameDetailLastmod(game),
        priority: '0.7',
        alternates: hreflangAlternates(sub),
      });
    }
  }

  gameEntries.push(...spaceSitemapEntries(GAME_ORIGIN));
  return sitemapXml(gameEntries);
}

async function writeRobotsAndSitemaps(
  games,
  places = { ko: [], en: [] },
  regions = { ko: [], en: [] },
  blog = { posts: [], categories: [] },
  rankBoards = [],
  dealSections = [],
  concepts = [],
  landingPages = [],
  guidePages = { pages: [], index: null },
  cafeDrinks = [],
  cafeBrands = [],
) {
  const portalEntries = [
    ...Object.keys(PORTAL_PAGES).map((path) => ({
      loc: `${PORTAL_ORIGIN}${path}`,
      priority: path === '/' ? '1.0' : '0.6',
    })),
    // 분류별 용어집 — 개념이 0개인 분류는 페이지 자체가 없으므로 여기도 없다
    ...[...groupConcepts(concepts).keys()].map((category) => ({
      loc: techGlossaryUrl(category),
      priority: '0.7',
    })),
  ];

  // place — 허브는 hreflang 쌍이다. 관광지 상세는 언어 대체 짝이고 짝 스위치
  // (`search.alternate-pairs.enabled`, 기본 꺼짐)가 켜졌을 때만 hreflang (ADR-0062 §8 개정) — placeDetailSitemapEntries.
  const placeHubEntries = placeHubSitemapEntries();
  // 지역 페이지 — 관광지 상세와 달리 **진짜 번역쌍**이다(같은 코드가 두 언어에 있다).
  // hreflang 은 양쪽에 그 언어 콘텐츠가 실제로 있을 때만 건다.
  const regionCodesBoth = new Set(
    (regions.ko ?? []).map((r) => r.code).filter((code) => (regions.en ?? []).some((r) => r.code === code)),
  );
  const regionEntries = LANGS.flatMap((lang) =>
    (regions[lang] ?? []).map((r) => ({
      loc: regionUrl(lang, r.code),
      priority: r.level === 'SIDO' ? '0.8' : '0.6',
      ...(regionCodesBoth.has(r.code)
        ? { alternates: placeHreflangAlternates(`/regions/${r.code}`) }
        : {}),
    })),
  );
  const marketContentIds = await fetchMarketSitemapContentIds();
  const placeDetailEntries = [...placeDetailSitemapEntries(places), ...marketMapSitemapEntries(places, marketContentIds)];

  await emit(`seo/${GAME_HOST}/sitemap.xml`, renderGameSitemap(games));
  await emit(`seo/${PORTAL_HOST}/sitemap.xml`, sitemapXml(portalEntries));
  await writePlaceSitemaps(
    [...placeHubEntries, ...spaceSitemapEntries(PLACE_ORIGIN), ...placeMarketSitemapEntries(), ...regionEntries, ...placeLandingSitemapEntries(landingPages), ...placeGuideSitemapEntries(guidePages)],
    placeDetailEntries,
  );

  await emit(`seo/${GAME_HOST}/robots.txt`, robotsTxt(GAME_ORIGIN));
  await emit(`seo/${PORTAL_HOST}/robots.txt`, robotsTxt(PORTAL_ORIGIN));
  await emit(`seo/${PLACE_HOST}/robots.txt`, robotsTxt(PLACE_ORIGIN));
  // 이력서는 색인 대상이 아니다 (ADR-0064). sitemap·llms.txt 도 두지 않는다.
  await emit(`seo/${RESUME_HOST}/robots.txt`, 'User-agent: *\nDisallow: /\n');
  // 광고주 콘솔도 색인 대상이 아니다 (ADR-0098) — 이력서와 같은 방식으로 막는다.
  await emit(`seo/${ADS_HOST}/robots.txt`, 'User-agent: *\nDisallow: /\n');
  // 혜택 허브는 색인 대상이다 (2026-08-24, ADR-0069 개정). robots 는 `/go/` 만 막는다.
  await emit(`seo/${DEAL_HOST}/robots.txt`, dealRobotsTxt());
  await emit(`seo/${DEAL_HOST}/sitemap.xml`, sitemapXml(dealSitemapEntries()));
  // 블로그는 자체 콘텐츠라 thin 판정 대상이 아니다 — 색인을 연다 (ADR-0072 §8)
  // 스튜디오·로그인은 크롤 자체를 막는다. useSeo 의 noindex 는 JS 를 실행하는 크롤러에만
  // 닿는데, 이 경로들은 프리렌더가 없어 셸의 기본 메타가 그대로 나간다 — 색인되면
  // 제목이 같은 문서가 여러 개 생긴다.
  await emit(`seo/${BLOG_HOST}/robots.txt`, robotsTxt(BLOG_ORIGIN, ['/studio', '/login']));
  await emit(`seo/${BLOG_HOST}/sitemap.xml`, sitemapXml(blogSitemapEntries(blog)));
  // 랭킹은 색인 대상이다 (deal 과 반대) — 링크 모음이 아니라 집계와 등락이 자체 콘텐츠이고
  // "OO구 최저가 주유소"는 검색 의도가 뚜렷하다 (ADR-0081 §8).
  await emit(`seo/${RANK_HOST}/robots.txt`, robotsTxt(RANK_ORIGIN));
  await emit(`seo/${RANK_HOST}/sitemap.xml`, sitemapXml(rankSitemapEntries(rankBoards, cafeDrinks, cafeBrands)));

  await emit(`seo/${GAME_HOST}/llms.txt`, gameLlmsTxt(games));
  await emit(`seo/${PORTAL_HOST}/llms.txt`, portalLlmsTxt());
  await emit(`seo/${PLACE_HOST}/llms.txt`, placeLlmsTxt(places, landingPages, guidePages));
  await emit(`seo/${BLOG_HOST}/llms.txt`, blogLlmsTxt(blog));
  await emit(`seo/${DEAL_HOST}/llms.txt`, dealLlmsTxt(dealSections));
  await emit(`seo/${RANK_HOST}/llms.txt`, rankLlmsTxt(rankBoards, cafeDrinks, cafeBrands));

  await writeAdsTxt();
}

/**
 * ads.txt — 광고 게재 호스트마다 같은 내용을 찍는다.
 *
 * 게시자 ID 가 비어 있으면 파일을 만들지 않는다. 빈 ads.txt 는 "없음"과 다르다 —
 * 파일이 존재하는데 판매자 줄이 없으면 크롤러는 그것을 '승인된 판매자 없음'
 * 선언으로 읽어 그 도메인의 입찰을 통째로 버린다.
 */
async function writeAdsTxt() {
  const body = adsTxt();
  if (!body) return;
  for (const host of ADSENSE_HOSTS) {
    await emit(`seo/${host}/ads.txt`, body);
  }
}

/**
 * 블로그 sitemap.
 *
 * 글 상세는 백엔드가 meta 를 주입해 서빙하므로(ADR-0072 §6) 정적 HTML 을 찍지 않는다.
 * 여기서 하는 일은 **주소를 알리는 것**뿐이다 — 크롤러가 찾아오면 서버가 완성된 문서를 준다.
 */
export function blogSitemapEntries(blog) {
  return [
    { loc: `${BLOG_ORIGIN}/`, priority: '1.0' },
    ...blogCategoriesWithPosts(blog).map((c) => ({ loc: blogCategoryUrl(c.path), priority: '0.6' })),
    ...(blog.posts ?? []).map((p) => ({
      loc: blogPostUrl(p.slug),
      lastmod: p.publishedAt ? String(p.publishedAt).slice(0, 10) : undefined,
      priority: '0.8',
    })),
    ...blogAuthorHandles(blog).map((handle) => ({ loc: blogAuthorUrl(handle), priority: '0.5' })),
  ];
}

function blogCategoriesWithPosts(blog) {
  return (blog.categories ?? []).filter((c) => !blogCategoryMeta(c).noindex);
}

function blogAuthorHandles(blog) {
  return [...new Set((blog.posts ?? []).map((p) => p.author?.handle).filter(Boolean))];
}

/**
 * 관광지 상세의 정적 sitemap 항목.
 *
 * 개요가 없는 관광지는 싣지 않는다. 제목·주소·좌표만 있는 페이지라 본문이 없고,
 * 그런 URL 이 도메인의 대다수가 되면 사이트 전체가 '가치가 별로 없는 콘텐츠' 로 읽힌다
 * (2026-08-31 AdSense 반려 사유). 개요 수집 배치가 채우면 조건이 저절로 참이 되어
 * 다시 실린다 — 지운 것이 아니라 문을 조건부로 만든 것이다.
 *
 * 싣는 상세는 티어 A 이면서 방문 정보 칸이 VISIT_FACTS_MIN 이상인 것뿐이다. 나머지(쇼핑·음식·숙박·사진 없는 문서 등)는
 * 지역 페이지 링크로 닿을 수 있게 두되 sitemap 으로 크롤링을 부르지 않는다 — 6만 URL 을 알린 새 도메인에서
 * 대부분이 「크롤링됨 - 현재 색인 미생성」으로 남아, 색인될 만한 페이지에 크롤링을 모으려는 것이다.
 * 행사는 여기 오지 않는다 — indexDoc 이 뺀다(빌드 사이에 낡는다. 행사 URL 은 동적 sitemap 몫).
 * @param {{ ko?: Array<Record<string, any>>, en?: Array<Record<string, any>> }} places indexDoc 결과
 * @param {(a: Record<string, any>) => boolean} [listable] 싣는 조건 — 시장 지도 항목이 따로 준다
 */
export function placeDetailSitemapEntries(places, listable = (a) => isTierA(a) && a.visitFacts >= VISIT_FACTS_MIN) {
  const listed = Object.fromEntries(LANGS.map((lang) => [lang, (places[lang] ?? []).filter(listable)]));
  const listedIds = Object.fromEntries(LANGS.map((lang) => [lang, new Set(listed[lang].map((a) => a.id))]));
  return LANGS.flatMap((lang) => {
    const other = lang === 'en' ? 'ko' : 'en';
    return listed[lang].map((a) => ({
      loc: placeUrl(lang, `/attractions/${a.id}`),
      lastmod: detailLastmod(a),
      priority: '0.7',
      // 핵심 sitemap 으로 갈 항목 — placeSitemapFiles 가 이 표지로 가른다(urlEntry 는 읽지 않는다)
      tierA: isTierA(a),
      // 언어 대체 짝은 상대 언어 항목도 이 sitemap 에 있을 때만 잇는다 — 없는 주소를 대체로 선언하지 않는다.
      // 빌드 시점 값이라 다음 빌드까지 낡을 수 있다(기준은 상세 서버 렌더).
      ...(a.alternateId && listedIds[other].has(a.alternateId)
        ? { alternates: attractionHreflangAlternates(lang, a.id, a.alternateId) }
        : {}),
    }));
  });
}

/** A failed optional market index never invents map URLs. */
export async function fetchMarketSitemapContentIds(get = getJson) {
  try { return await get('/api/v1/place/markets/content-ids'); }
  catch (error) { console.warn(`[seo] 시장 지도 content-ids 조회 실패: ${error.message}`); return []; }
}

/** Market maps use the detail sitemap eligibility, grouping and lastmod contract. */
export function marketMapSitemapEntries(places, marketContentIds) {
  const ids = new Set(marketContentIds.map(String));
  const eligible = Object.fromEntries(LANGS.map(lang => [lang, (places[lang] ?? []).filter(a => ids.has(String(a.contentId)))]));
  // 시장 지도는 가게 배치가 본문이라 상세의 티어 A 조건을 걸지 않는다 — 개요만 있으면 싣는다
  return placeDetailSitemapEntries(eligible, a => a.hasOverview).map(entry => ({
    ...entry, loc: `${entry.loc}/market`, priority: '0.6',
    ...(entry.alternates ? { alternates: entry.alternates.map(link => ({ ...link, href: `${link.href}/market` })) } : {}),
  }));
}

/**
 * 상세 lastmod — 본문이 바뀐 날(contentUpdatedAt, KST 문자열의 앞 10자) → 없으면 원천 수정일 → 둘 다 없으면 비운다.
 * contentUpdatedAt 은 isoDate 를 거치지 않는다: UTC 로 바꾸면 KST 자정 근처 시각이 하루 앞 날짜가 된다.
 * 앞 10자가 날짜 형식이 아니면 없는 것으로 본다.
 */
function detailLastmod(a) {
  const head = typeof a.contentUpdatedAt === 'string' ? a.contentUpdatedAt.slice(0, 10) : '';
  if (/^\d{4}-\d{2}-\d{2}$/.test(head)) return head;
  return isoDate(a.modifiedAt);
}

/** sitemap 은 파일당 50,000 URL 상한이 있다. 넘치면 쪼개고 인덱스로 묶는다. */
export const SITEMAP_CHUNK = 20_000;

/**
 * 상세가 이만큼 있는데 티어 A 가 0건이면 판정 필드(분류·place_id)가 빌드 수신에서 빠진 것으로 본다.
 * 그대로 내면 core 가 허브 항목만 남아 티어 A 를 따로 재려던 분리가 조용히 무너진다.
 */
const TIER_A_GATE_MIN_DETAILS = 10_000;

/**
 * 행사 sitemap — 정적 파일이 아니다. nginx 가 이 경로를 search 로 넘기고 search 가 요청 시점의 오늘(KST)로 만든다
 * (행사는 빌드 사이에 끝나서 정적 sitemap 에 싣지 않는다). 인덱스는 이 이름을 가리키기만 한다.
 */
export const PLACE_EVENT_SITEMAP = 'sitemap-places-events.xml';

/**
 * place sitemap 파일들 — `seo/{place 호스트}/` 아래 이름 → 내용.
 *
 * 색인 순서는 core → 나머지 → 행사다. core(`sitemap-places-core.xml`) = 허브 항목 + 티어 A 상세,
 * `sitemap-places-{n}.xml` = 나머지 상세. Search Console 이 sitemap 별 색인 수를 따로 보여 주므로
 * 티어 A 와 나머지의 색인 비율을 가를 수 있다. core 가 상한을 넘으면 `sitemap-places-core-2.xml`… 로 이어 쓴다.
 *
 * 상세가 0건이면 인덱스 대신 urlset 하나(허브·지역)만 내고 행사 sitemap 도 가리키지 않는다 —
 * 상세 URL 이 전부 빠진 실패 빌드라 행사만 살릴 이유가 없다.
 * @param {number} [chunk] 파일당 URL 수 — 테스트가 상한 경계를 만든다
 * @returns {Array<[string, string]>}
 */
export function placeSitemapFiles(hubEntries, detailEntries, chunk = SITEMAP_CHUNK) {
  if (detailEntries.length === 0) {
    return [['sitemap.xml', sitemapXml(hubEntries)]];
  }
  if (detailEntries.length >= TIER_A_GATE_MIN_DETAILS && !detailEntries.some((e) => e.tierA)) {
    throw new PartialSeoFailure(
      `place 상세 ${detailEntries.length}건 중 티어 A 가 0건입니다 — 판정 필드(category·googlePlaceId)가 검색 응답에서 빠진 것으로 보고 빌드를 세웁니다.`,
    );
  }
  const split = (entries) => {
    const chunks = [];
    for (let i = 0; i < entries.length; i += chunk) chunks.push(entries.slice(i, i + chunk));
    return chunks;
  };

  const files = [];
  split([...hubEntries, ...detailEntries.filter((e) => e.tierA)]).forEach((part, i) => {
    files.push([i === 0 ? 'sitemap-places-core.xml' : `sitemap-places-core-${i + 1}.xml`, sitemapXml(part)]);
  });
  split(detailEntries.filter((e) => !e.tierA)).forEach((part, i) => {
    files.push([`sitemap-places-${i + 1}.xml`, sitemapXml(part)]);
  });
  const indexed = [...files.map(([name]) => name), PLACE_EVENT_SITEMAP];
  files.push(['sitemap.xml', sitemapIndexXml(indexed.map((f) => `${PLACE_ORIGIN}/${f}`))]);
  return files;
}

async function writePlaceSitemaps(hubEntries, detailEntries) {
  const files = placeSitemapFiles(hubEntries, detailEntries);
  for (const [name, content] of files) {
    await emit(`seo/${PLACE_HOST}/${name}`, content);
  }
  if (detailEntries.length > 0) {
    console.log(`[seo] place sitemap ${detailEntries.length} URL · 정적 ${files.length - 1} 파일 + 행사 동적 1`);
    const tierA = Object.fromEntries(LANGS.map((lang) => [lang, 0]));
    for (const e of detailEntries) if (e.tierA) tierA[e.loc.startsWith(`${PLACE_ORIGIN}/en/`) ? 'en' : 'ko'] += 1;
    console.log(`[seo] place core 티어 A ${LANGS.map((lang) => `${lang} ${tierA[lang]}건`).join(' · ')}`);
  }
}

function sitemapIndexXml(locs) {
  return [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ...locs.map((loc) => `  <sitemap>\n    <loc>${loc}</loc>\n  </sitemap>`),
    '</sitemapindex>',
    '',
  ].join('\n');
}

// `/api/` 는 막지 않는다 — 막으면 구글 렌더러가 화면의 데이터 호출을 못 해 서버 렌더 본문이 오류 문구로 바뀌고
// 상세·지역·글이 Soft 404 가 된다(2026-10-11 실측). API 응답의 색인은 게이트웨이가 X-Robots-Tag: noindex 로 막는다.
export function robotsTxt(origin, extraDisallow = []) {
  return `User-agent: *
Allow: /
Disallow: /oauth/
Disallow: /admin/
Disallow: /shop/login
Disallow: /shop/orders${extraDisallow.map((path) => `\nDisallow: ${path}`).join('')}

# /games/<slug>/index.html 은 상세 페이지가 iframe 으로 물고 있는 원시 게임 프레임이다.
# nginx 가 X-Robots-Tag: noindex 를 붙이므로 크롤은 열어둬야 그 헤더를 읽을 수 있다.

User-agent: Yeti
Allow: /

User-agent: Daumoa
Allow: /

# 답변형 검색(AEO) — 인용되는 쪽이 이득이라 명시적으로 연다.
# llms.txt 가 각 호스트 루트에 있고, 전체 목록은 sitemap 이 갖는다.
User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

# 메타의 AI 학습 크롤러 — 위 AEO 목록에 없던 것인데 부하의 대부분이었다.
# 2026-09-16~17 ingress 로그: 관광지 상세 요청 1,465건 중 1,395건(95%)이 이 봇이었고
# Googlebot 은 68건, 사람은 2건. 프리렌더 밖 페이지에서 JS 를 렌더해 API 를 3번씩 불러
# 무료 단일 노드에서 사람 트래픽의 수백 배를 썼다. 답변형 검색이 아니라 학습용이라
# 인용으로 돌아오는 것도 없다. facebookexternalhit(링크 미리보기)는 별개라 그대로 둔다.
# robots 의 User-agent 매칭은 대소문자를 가리지 않는다(RFC 9309) — 한 벌이면 된다.
User-agent: meta-externalagent
Disallow: /

User-agent: meta-externalfetcher
Disallow: /

Sitemap: ${origin}/sitemap.xml
`;
}

async function emit(relativePath, content) {
  const target = resolve(DIST, relativePath);
  await mkdir(dirname(target), { recursive: true });
  await writeFile(target, content, 'utf8');
}

// ─── 관광지 색인 (sitemap 전용) ──────────────────────────────────────────────

/**
 * 지역 페이지 색인 대상 (ADR-0071 §9). 언어별 관광 분류 건수가 0 인 지역은 뺀다 —
 * 빈 지역 페이지를 sitemap 에 올리면 thin content 로 사이트 전체 평가를 깎는다.
 * (관광지 열거와 달리 admin-regions 자체를 훑으므로 구 areaCode 공동화의 영향이 없다)
 */
async function fetchRegionIndex() {
  const result = {};
  for (const lang of LANGS) {
    const regions = [];
    const sidos = (await getJson(`/api/places/administrative-regions?level=SIDO&lang=${lang}`)).regions ?? [];
    for (const sido of sidos) {
      if ((sido.attractionCount ?? 0) > 0) regions.push(sido);
      const children = (await getJson(`/api/places/administrative-regions?level=SIGUNGU&parent=${sido.code}&lang=${lang}`)).regions ?? [];
      regions.push(...children.filter((c) => (c.attractionCount ?? 0) > 0));
    }
    result[lang] = regions;
    console.log(`[seo] 지역 ${lang}: ${regions.length}건`);
  }
  return result;
}

/**
 * 관광지 id 를 전부 훑는다 — 샤드는 법정동 시도코드다 (SIDO_CODES 주석 참조).
 * 무필터 조회는 상위 10,000건에서 잘리고, 시도로 자르면 각 조각이 그 아래로 떨어진다.
 * 페이지 크기는 서버가 100 으로 고정한다. 실패한 조각은 건너뛴다 —
 * 일부가 빠진 sitemap 이 sitemap 이 없는 것보다 낫다.
 */
async function fetchAttractionIndex() {
  const result = {};
  for (const lang of LANGS) {
    const byId = new Map();
    const CONCURRENCY = 4;
    for (let i = 0; i < SIDO_CODES.length; i += CONCURRENCY) {
      const slices = await Promise.all(
        SIDO_CODES.slice(i, i + CONCURRENCY).map((sidoCode) => fetchSidoSlice(lang, sidoCode)),
      );
      slices.flat().forEach((a) => byId.set(a.id, a));
    }
    result[lang] = [...byId.values()];
    console.log(`[seo] 관광지 ${lang}: ${result[lang].length}건`);
  }
  return result;
}

/**
 * 색인 항목 하나 — 개요 있는 문서는 허브 링크·지역 대표 관광지에 쓸 이름·사진과
 * 어느 시도 샤드에서 왔는지를 들고 가고, 나머지는 sitemap 에 id 만 필요하다.
 * 본문(개요·이용 안내)은 싣지 않는다 — 상세는 search 가 서버 렌더한다(ADR-0103).
 *
 * 행사(유형 15·85)는 null 이다 — 정적 산출물(sitemap·허브 링크·지역 대표)은 빌드 사이에 낡는데
 * 행사는 날짜가 지나면 끝난다. 행사 URL 은 search 가 요청 때 만드는 동적 sitemap 이 갖는다.
 * @param {Record<string, any>} a 검색 응답의 관광지 문서
 * @param {string} sidoCode 이 문서를 가져온 샤드의 법정동 시도코드
 * @returns {Record<string, any> | null}
 */
export function indexDoc(a, sidoCode) {
  if (PLACE_EVENT_TYPES.includes(a.contentTypeId)) return null;
  const overview = (a.overview || '').trim();
  if (!overview) return { id: a.id, hasOverview: false };
  return {
    id: a.id,
    contentId: a.contentId,
    hasOverview: true,
    sidoCode,
    title: a.title,
    // 공백뿐인 사진 주소는 없는 것으로 본다 — 숙박 등재 조건·티어 A 판정이 빈 문자열을 사진으로 세지 않게
    imageUrl: a.imageUrl?.trim() ? a.imageUrl : null,
    // 숙박의 sitemap 조건(개요 + 대표 사진)이 유형으로 갈린다
    contentTypeId: a.contentTypeId ?? null,
    // 티어 A 판정 재료(isTierA). place_id 는 값이 아니라 유무만 싣는다 — 짝 판정과 같이 공백뿐이면 없음
    category: a.category ?? null,
    hasGooglePlaceId: Boolean(a.googlePlaceId?.trim()),
    // 방문 요약에 값이 있는 칸 수 — sitemap 조건(VISIT_FACTS_MIN). 대부분 빈 페이지는 템플릿만 남은 얇은 페이지다
    visitFacts: visitFactCount(a),
    // sitemap 의 lastmod. 원천 수정일이 없는 문서는 그냥 비운다 — 빌드일을 대신 적으면
    // 6만 URL 이 배포마다 전부 "갱신됨"이 되어 신호가 신호이길 그만둔다.
    modifiedAt: a.modifiedAt ?? null,
    // 언어 대체 짝 — sitemap 항목의 hreflang. 짝이 없거나 짝 스위치가 꺼져 있으면 null
    alternateId: a.alternateId ?? null,
    // 본문이 실제로 바뀐 시각(place 해시 판정, KST). 원천 수정일(modifiedAt)과 다르다. 없으면 null
    contentUpdatedAt: a.contentUpdatedAt ?? null,
  };
}

/** 방문 요약 칸 중 원천 값이 있어야 하는 칸 — 요금 · 이용시간 · 쉬는 날 · 주차 · 반려동물 */
const VISIT_FACT_FIELDS = [['feeText', 'useFee'], ['useTime'], ['restDate'], ['parking'], ['petAcmpyType']];
const BLANK_FACT = new Set(['', '-', 'n/a', '정보 없음', 'not provided']);

/** @param {Record<string, any>} a 검색 응답의 관광지 문서 */
export function visitFactCount(a) {
  return VISIT_FACT_FIELDS.filter((keys) =>
    keys.some((k) => !BLANK_FACT.has(String(a[k] ?? '').trim().toLowerCase())),
  ).length;
}

/**
 * 상세 sitemap 에 싣는 최소 방문 정보 칸 수. 칸 대부분이 비면 본문이 원천 개요뿐이라
 * 다른 사이트의 같은 문장과 겹치는 얇은 페이지가 되고, 그런 URL 이 sitemap 을 채우면 크롤링이 흩어진다.
 */
export const VISIT_FACTS_MIN = 2;

/**
 * 티어 A 상세 — 핵심 sitemap(`sitemap-places-core.xml`)에 허브 항목과 함께 싣는 관광지.
 * 관광 분류(지역 페이지·허브 목록과 같은 SIGHT_CATEGORIES) + 개요 + 사진 + 구글 place_id 를 모두 갖춘 문서다.
 * place_id 만으로는 가르지 못한다 — 사진·place_id 를 가진 국문의 41% 가 쇼핑이라 분류가 갈림을 만든다.
 * @param {Record<string, any>} doc indexDoc 결과
 */
export function isTierA(doc) {
  if (!doc?.hasOverview) return false;
  return SIGHT_CATEGORIES.includes(doc.category) && Boolean(doc.imageUrl?.trim()) && doc.hasGooglePlaceId === true;
}

/** 검색 조회 창 — OpenSearch from+size 상한. 한 조각은 100건 × 100쪽까지만 받을 수 있다. */
export const SLICE_WINDOW = 10_000;
const SLICE_PAGE = 100;
/**
 * 조각이 창을 넘을 때 다시 쪼개는 축 — place 파생 분류 전체(`categorize` 가 내는 값).
 * 여기 없는 분류가 생기면 분류별 합이 조각 건수와 어긋나 빌드가 선다(아래 합 검사).
 */
export const SLICE_CATEGORIES = [
  'nature', 'history', 'culture', 'leisure', 'shopping', 'food', 'stay', 'etc', 'festival', 'course',
];

/**
 * 시도 조각 하나. 조각이 조회 창(10,000)을 넘으면 넘는 부분이 sitemap 에서 **조용히** 빠진다 —
 * 경고로 두면 아무도 안 본다. 그래서 넘으면 분류별로 한 번 더 쪼개고, 그래도 넘거나 분류별 합이
 * 조각 건수와 다르면(빠진 분류가 있다) 빌드를 세운다. 일시 조회 실패는 지금처럼 그 조각만 줄인다.
 * @param {(path: string) => Promise<any>} [get] 조회 함수 — 테스트가 주입한다
 */
export async function fetchSidoSlice(lang, sidoCode, get = getJson) {
  const whole = await fetchSlicePages(lang, sidoCode, null, get);
  if (whole.items) return whole.items;

  const items = [];
  let sum = 0;
  for (const category of SLICE_CATEGORIES) {
    const part = await fetchSlicePages(lang, sidoCode, category, get);
    if (!part.items) {
      throw new PartialSeoFailure(
        `관광지 조각 ${lang}/sido=${sidoCode}/category=${category} 가 ${part.total.toLocaleString('en')}건으로 ` +
          `조회 창 ${SLICE_WINDOW.toLocaleString('en')}건을 넘습니다 — 넘는 부분이 sitemap 에서 빠집니다. 조각을 더 쪼개야 합니다.`,
      );
    }
    sum += part.total ?? 0;
    items.push(...part.items);
  }
  if (sum !== whole.total) {
    throw new PartialSeoFailure(
      `관광지 조각 ${lang}/sido=${sidoCode} 를 분류별로 다시 쪼갰더니 합이 ${sum}건으로 조각 ${whole.total}건과 다릅니다 — ` +
        'SLICE_CATEGORIES 에 없는 분류가 있습니다.',
    );
  }
  console.log(`[seo] 관광지 ${lang}/sido=${sidoCode}: ${whole.total}건 — 조회 창을 넘어 분류별로 나눠 받음`);
  return items;
}

/**
 * 한 조각을 쪽 단위로 받는다. 첫 쪽의 전체 건수가 창을 넘으면 더 받지 않고 `items: null` 을 돌려준다.
 * 첫 쪽부터 실패하면 건수를 모르므로 빈 목록이다(일시 장애 — 지금까지와 같이 그 조각만 빠진다).
 * @returns {Promise<{ total: number | null, items: Array<Record<string, any>> | null }>}
 */
async function fetchSlicePages(lang, sidoCode, category, get) {
  const found = [];
  let total = null;
  const filter = category ? `&category=${category}` : '';
  for (let page = 0; page < SLICE_WINDOW / SLICE_PAGE; page += 1) {
    let data;
    try {
      data = await get(`/api/search/attractions?lang=${lang}&sidoCode=${sidoCode}${filter}&size=${SLICE_PAGE}&page=${page}`);
    } catch (err) {
      console.warn(`[seo] 관광지 ${lang}/sido=${sidoCode}${filter}/p${page} 실패: ${err.message}`);
      break;
    }
    if (page === 0) {
      total = data.totalElements ?? 0;
      if (total > SLICE_WINDOW) return { total, items: null };
    }
    const items = data.attractions ?? [];
    for (const a of items) {
      const doc = indexDoc(a, sidoCode);
      if (doc) found.push(doc);
    }
    if (items.length < SLICE_PAGE) break;
  }
  return { total, items: found };
}

// ─── place · 포털 허브 프리렌더 ──────────────────────────────────────────────

/**
 * 허브 목록 카드 사진의 원천 — 연결 준비(DNS·TLS)를 JS 렌더 전에 시작해 둔다.
 * crossorigin 을 달지 않는다: img 는 no-cors 요청이라 crossorigin 연결은 재사용되지 않는다.
 * data-seo-multi 도 달지 않는다 — 화면 전환 때 useSeo 가 지우지 않고 남아 있어야 한다.
 * 허브 두 파일에만 넣는다(지역·상세 프리렌더와 SPA 셸은 그대로).
 */
const PLACE_PHOTO_PRECONNECT = '<link rel="preconnect" href="https://tong.visitkorea.or.kr" />';

/** Stable introduction only; ongoing event results are fetched at runtime in KST. */
export function rankEventPages(shell) {
  return [{
    path: `prerender/_hosts/${RANK_HOST}/events.html`,
    html: compose(shell, {
      lang: 'ko', ...TODAY_EVENTS_META, canonical: rankUrl('/events'), siteName: RANK_SITE_NAME,
      body: shellBody(`<h1>${escapeHtml(TODAY_EVENTS_META.heading)}</h1><p>${escapeHtml(TODAY_EVENTS_META.description)}</p><p><a href="/">랭킹 홈</a></p>`, 'ko'),
    }),
  }];
}

export function placeHubSitemapEntries() {
  return PLACE_HUB_LANGS.map(lang => ({loc: placeUrl(lang), priority: '1.0', alternates: placeHreflangAlternates('')}));
}

function travelerHubPages(shell) {
  const sites = JSON.parse(readFileSync(resolve(ROOT, 'src/pages/place/tour3d/sites.json'), 'utf8'));
  const names = JSON.parse(readFileSync(resolve(ROOT, 'src/pages/place/travel/names.json'), 'utf8'));
  return ['ja', 'zh-CN'].map(lang => {
    const meta = placeHubMeta(lang);
    const links = sites.map(site => `<li><a href="${placePath(lang, `/attractions/${site.id}`)}">${escapeHtml(names[site.id][lang])}</a></li>`).join('');
    const languageLinks = PLACE_HUB_LANGS.map(code => `<a hreflang="${code}" lang="${code}" href="${placeUrl(code)}">${({ko:'한국어',en:'English',ja:'日本語','zh-CN':'简体中文'})[code]}</a>`).join(' · ');
    const body = `<main><nav aria-label="Language">${languageLinks}</nav><h1>${escapeHtml(meta.heading)}</h1><p>${escapeHtml(meta.description)}</p><ul>${links}</ul></main>`;
    return {path: `prerender/_hosts/${PLACE_HOST}.${lang === 'ja' ? 'ja' : 'zh-cn'}.html`, html: compose(shell, {lang, ...meta, canonical: placeUrl(lang), siteName:'K-Travel', alternates:placeHreflangAlternates(''), body})};
  });
}

/** place hub shells, kept separate from filesystem writes for verification. */
export function placeHubPages(shell, places, regions, { guidesListed = false } = {}) {
  const pages = [];
  for (const lang of LANGS) {
    const meta = placeHubMeta(lang);
    const canonical = placeUrl(lang);
    // 시도 지역 링크 — sitemap 만 있고 내부 링크가 없는 URL 은 잘 크롤되지 않는다
    const regionLinks = (regions[lang] ?? [])
      .filter((r) => r.level === 'SIDO')
      .map((r) => `<li><a href="${regionPath(lang, r.code)}">${escapeHtml(regionDisplayName(lang, r))}</a></li>`)
      .join('');
    // 허브에서 관광지 일부로 링크를 뻗어 크롤러가 상세 URL 을 발견할 진입점을 만든다.
    // (sitemap 만 있고 내부 링크가 없는 URL 은 잘 크롤되지 않는다)
    // 개요 있는 문서는 이제 이름까지 들고 있다 — 앵커 텍스트가 "#id" 면 관련성 신호가 없다.
    const seeds = (places[lang] ?? []).filter((a) => a.hasOverview).slice(0, 60);
    const links = seeds
      .map(
        (a) =>
          `<li><a href="${placePath(lang, `/attractions/${a.id}`)}">${escapeHtml(a.title || `#${a.id}`)}</a></li>`,
      )
      .join('');
    const html = compose(shell, {
      lang,
      ...meta,
      canonical,
      siteName: placeBrand(lang),
      imageAlt: meta.heading,
      alternates: placeHreflangAlternates(''),
      feeds: [placeFeed(lang)],
      jsonLd: [
        collectionPageJsonLd(lang, meta, canonical, { name: placeBrand(lang), url: PLACE_ORIGIN }),
        placeItemListJsonLd(lang, seeds.slice(0, 30)),
      ],
      body: shellBody(
        `<h1>${escapeHtml(meta.heading)}</h1><p class="place-subtitle">${escapeHtml(placeHubIntro(lang))}</p>` +
          (regionLinks ? `<ul>${regionLinks}</ul>` : '') +
          `<p><a href="${placePath(lang, '/markets')}">${escapeHtml(lang === 'en' ? marketIndexMeta(lang).heading : '시장 가게 찾기')}</a></p>` +
          (links ? `<ul>${links}</ul>` : '') +
          // 편집 페이지는 국문만이고 published 가 있을 때만 목록이 있다 — 없는 목록(404)으로 링크하지 않는다
          (guidesListed && lang === 'ko'
            ? `<p><a href="${guidePath()}">${escapeHtml(GUIDE_INDEX_META.heading)}</a></p>`
            : ''), lang
      ),
    }).replace('</head>', `${PLACE_PHOTO_PRECONNECT}\n  </head>`);
    pages.push({ path: `prerender/_hosts/${PLACE_HOST}${lang === 'en' ? '.en' : ''}.html`, html });
  }
  return [...pages, ...travelerHubPages(shell)];
}

async function renderPlaceHubs(shell, places = { ko: [], en: [] }, regions = { ko: [], en: [] }, opts = {}) {
  const pages = placeHubPages(shell, places, regions, opts);
  for (const { path, html } of pages) await emit(path, html);
  return pages;
}

// ─── place 지역 상세 프리렌더 (ADR-0062 §8) ─────────────────────────────────
//
// 관광지 상세는 여기서 찍지 않는다 — search 가 요청 때 서버 렌더한다(ADR-0103).
// 지역 페이지는 계속 정적 HTML 이고, 시도 페이지의 대표 관광지는 개요 있는 문서 중
// 사진 있는 쪽을 먼저 싣는다(소셜 카드·리치 결과 경쟁력이 있는 쪽).

/**
 * 시도별 대표 관광지 후보 — 개요·제목이 있는 문서, 사진 있는 쪽 먼저.
 * @param {Array<Record<string, any>>} docs
 */
function regionTopCandidates(docs) {
  const rank = (a) => (a.imageUrl ? 0 : 1);
  return docs.filter((a) => a.hasOverview && a.title).sort((a, b) => rank(a) - rank(b));
}

/** 시군구 대표 관광지 질의 크기 — 서버 쪽 한 쪽 상한(100). 「더 보기」 목록까지 채우려고 꽉 받는다 */
const REGION_TOPS_SIZE = 100;
/** 지역 페이지 하나에 싣는 대표 관광지 수 */
const REGION_TOPS_SHOWN = 10;
/**
 * 시군구 페이지의 「관광지 더 보기」 수 — 대표 다음 순서로 이어 싣는다. 상세로 가는 링크가 대표 10개뿐이면
 * sitemap 밖 상세는 크롤러가 닿을 길이 거의 없고, sitemap 안 상세도 내부 링크 신호가 약하다.
 */
const REGION_MORE_SHOWN = 40;

/**
 * 시군구 대표 관광지 조회 — 시군구마다 `GET /api/search/attractions` 1회(SPA 지역 화면과 같은 질의, 크기만 30).
 * 검색 응답에 시군구 축이 없어 시도 샤드 결과로는 짝지을 수 없다. 약 500회라 하나만 실패해도 섹션 실패가
 * 되므로 호출마다 백오프 재시도를 한다(공용 getJson 은 그대로 둔다). 재시도까지 실패하면 예외 — 섹션 실패다.
 * @param {(path: string) => Promise<any>} [get] 조회 함수 — 테스트가 주입한다
 * @returns {Promise<Map<string, Array<Record<string, any>>>>} `lang/시군구코드` → 검색 응답의 관광지 목록
 */
export async function fetchRegionTops(
  regions,
  get = getJson,
  { concurrency = 4, retryDelays = [500, 1000] } = {},
) {
  const targets = LANGS.flatMap((lang) =>
    (regions[lang] ?? []).filter((r) => r.level === 'SIGUNGU').map((r) => ({ lang, code: r.code })),
  );
  const fetchOne = async ({ lang, code }) => {
    const params = new URLSearchParams({
      lang,
      sidoCode: code.slice(0, 2),
      sigunguCode: code.slice(2),
      category: SIGHT_CATEGORIES.join(','),
      size: String(REGION_TOPS_SIZE),
    });
    const path = `/api/search/attractions?${params.toString().replace(/%2C/g, ',')}`;
    for (let attempt = 0; ; attempt += 1) {
      try {
        return (await get(path)).attractions ?? [];
      } catch (err) {
        if (attempt >= retryDelays.length) throw err;
        await new Promise((done) => setTimeout(done, retryDelays[attempt]));
      }
    }
  };
  const started = Date.now();
  const tops = new Map();
  for (let i = 0; i < targets.length; i += concurrency) {
    const batch = targets.slice(i, i + concurrency);
    const results = await Promise.all(batch.map(fetchOne));
    batch.forEach((t, j) => tops.set(`${t.lang}/${t.code}`, results[j]));
  }
  console.log(`[seo] 시군구 대표 관광지 조회 ${targets.length}회 · ${((Date.now() - started) / 1000).toFixed(1)}초`);
  return tops;
}

/**
 * 시군구 대표 관광지 — 조회 결과를 지역 색인(indexDoc) 항목으로 바꿔 고른다.
 * 색인에 없는 id 는 뺀다(행사 등 sitemap 밖 문서). 개요 없는 문서도 뺀다(시도 대표와 같은 기준).
 * 티어 A 먼저, 그다음 개요 있는 문서 — 각 묶음 안에서는 검색 응답 순서를 지킨다.
 */
function sigunguTops(found, docsById) {
  const docs = (found ?? []).map((a) => docsById.get(a.id)).filter((d) => d?.hasOverview && d.title);
  return [...docs.filter(isTierA), ...docs.filter((d) => !isTierA(d))].slice(0, REGION_TOPS_SHOWN + REGION_MORE_SHOWN);
}

/**
 * 지역 상세 정적 HTML — "제주 가볼 만한 곳" 류 질의의 무 JS 착지점 (ADR-0071 §9).
 * @param {string} shell
 * @param {'ko'|'en'} lang
 * @param {Record<string, any>} region
 * @param {{ parent?: Record<string, any> | null, children?: Array<Record<string, any>>,
 *           top?: Array<Record<string, any>>, bothLangs?: boolean }} [context]
 */
export function renderRegionDetail(
  shell,
  lang,
  region,
  { parent = null, children = [], top = [], more = [], landings = [], bothLangs = false } = {},
) {
  const meta = regionMeta(lang, region, region.attractionCount);
  const canonical = regionUrl(lang, region.code);
  const visitGuide = regionVisitGuide(lang, region);
  const hubName = lang === 'en' ? 'Explore Korea' : '한국 관광지 탐색';
  const crumbs = [
    { name: hubName, url: placeUrl(lang) },
    ...(parent ? [{ name: regionDisplayName(lang, parent), url: regionUrl(lang, parent.code) }] : []),
    { name: meta.heading, url: canonical },
  ];
  const childLinks = children
    .map((c) => `<li><a href="${regionPath(lang, c.code)}">${escapeHtml(regionDisplayName(lang, c))}</a></li>`)
    .join('');
  const attractionLinks = (list) =>
    list.map((a) => `<li><a href="${attractionPath(lang, a.id)}">${escapeHtml(a.title)}</a></li>`).join('');
  const topLinks = attractionLinks(top);
  const moreLinks = attractionLinks(more);
  // 색인을 연 속성 랜딩만 — 스위치가 꺼져 있으면 0개다
  const landingLinks = landings
    .map((l) => `<li><a href="${landingPath(lang, l.entry.code, l.entry.attr)}">${escapeHtml(l.heading)}</a></li>`)
    .join('');
  return compose(shell, {
    lang,
    ...meta,
    canonical,
    siteName: placeBrand(lang),
    // 지역 대표 사진은 갖고 있지 않다 — 서비스 카드가 받는다. 사진이 있다면 그쪽이 이긴다.
    imageAlt: meta.heading,
    // 지역 페이지는 관광지 상세와 달리 진짜 번역쌍 — 양쪽에 실제로 있을 때만 hreflang
    ...(bothLangs ? { alternates: placeHreflangAlternates(`/regions/${region.code}`) } : {}),
    jsonLd: [touristDestinationJsonLd(lang, region, top), breadcrumbJsonLd(lang, crumbs)],
    body: shellBody(
      `<nav><a href="${placePath(lang, '')}">${escapeHtml(hubName)}</a>` +
        (parent
          ? ` › <a href="${regionPath(lang, parent.code)}">${escapeHtml(regionDisplayName(lang, parent))}</a>`
          : '') +
        `</nav>` +
        `<h1>${escapeHtml(meta.heading)}</h1>` +
        `<p class="place-detail-overview">${escapeHtml(regionIntro(lang, region, region.attractionCount))}</p>` +
        (visitGuide ? `<p class="place-detail-overview">${escapeHtml(visitGuide)}</p>` : '') +
        (childLinks
          ? `<h2>${lang === 'en' ? 'Browse by district' : '시·군·구별로 보기'}</h2><ul>${childLinks}</ul>`
          : '') +
        (topLinks
          ? `<h2>${lang === 'en' ? 'Top attractions' : '대표 관광지'}</h2><ul>${topLinks}</ul>`
          : '') +
        (moreLinks
          ? `<h2>${lang === 'en' ? 'More attractions' : '관광지 더 보기'}</h2><ul>${moreLinks}</ul>`
          : '') +
        (landingLinks
          ? `<h2>${lang === 'en' ? 'Lists by feature' : '조건별 목록'}</h2><ul>${landingLinks}</ul>`
          : ''), lang
    ),
  });
}

/**
 * place 상세 단계가 쓸 파일 목록 — 쓰기와 분리해 산출물을 단위 검증한다.
 * @param {string} shell
 * @param {Record<string, Array<Record<string, any>>>} places indexDoc 결과(언어별)
 * @param {Record<string, Array<Record<string, any>>>} regions 지역 색인(언어별)
 * @param {{ regionTops?: Map<string, Array<Record<string, any>>>, landingPages?: Array<Record<string, any>> }} [opts]
 *   시군구 대표 조회 결과(fetchRegionTops)와 속성 랜딩 산출물(placeLandingPages — 색인을 연 것만 링크)
 * @returns {Array<{ path: string, html: string }>}
 */
export function placeDetailPages(shell, places, regions, { regionTops = new Map(), landingPages = [] } = {}) {
  const pages = [];
  const bothLangCodes = new Set(
    (regions.ko ?? []).map((r) => r.code).filter((code) => (regions.en ?? []).some((r) => r.code === code)),
  );
  for (const lang of LANGS) {
    const prefix = lang === 'en' ? 'prerender/en' : 'prerender';
    const regionsLang = regions[lang] ?? [];
    const sidoByCode = new Map(regionsLang.filter((r) => r.level === 'SIDO').map((r) => [r.code, r]));
    const docsById = new Map((places[lang] ?? []).map((d) => [d.id, d]));

    // 대표 관광지 짝짓기 — 훑을 때 쓴 시도 샤드가 그대로 말해 준다 (indexDoc.sidoCode)
    const bySido = new Map();
    for (const doc of regionTopCandidates(places[lang] ?? [])) {
      if (!bySido.has(doc.sidoCode)) bySido.set(doc.sidoCode, []);
      bySido.get(doc.sidoCode).push(doc);
    }

    // 건수 0 은 색인 대상이 아니라 fetchRegionIndex 가 이미 걸렀다 (thin content)
    for (const region of regionsLang) {
      const isSido = region.level === 'SIDO';
      const parent = isSido ? null : (sidoByCode.get(region.code.slice(0, 2)) ?? null);
      const children = isSido ? regionsLang.filter((r) => r.level === 'SIGUNGU' && r.code.startsWith(region.code)) : [];
      // 시도는 시도 샤드에서, 시군구는 빌드 때 시군구마다 조회한 결과(fetchRegionTops)에서 고른다
      const picks = isSido
        ? (bySido.get(region.code) ?? []).slice(0, REGION_TOPS_SHOWN)
        : sigunguTops(regionTops.get(`${lang}/${region.code}`), docsById);
      const top = picks.slice(0, REGION_TOPS_SHOWN);
      const more = picks.slice(REGION_TOPS_SHOWN);
      const landings = isSido
        ? []
        : landingPages.filter((p) => p.indexed && p.entry.lang === lang && p.entry.code === region.code);
      pages.push({
        path: `${prefix}/regions/${region.code}.html`,
        html: renderRegionDetail(shell, lang, region, {
          parent,
          children,
          top,
          more,
          landings,
          bothLangs: bothLangCodes.has(region.code),
        }),
      });
    }
  }
  return pages;
}

async function renderPlaceDetails(shell, places, regions, opts = {}) {
  const pages = placeDetailPages(shell, places, regions, opts);
  for (const { path, html } of pages) await emit(path, html);
  if (pages.length > 0) console.log(`[seo] place 지역 상세 프리렌더 ${pages.length}장`);
  return pages;
}

/**
 * 허브(국·영)에서 `<a href>` 만 따라갔을 때 깊이 3 안에 닿는 티어 A 상세 수 — 빌드 로그용.
 * 허브·지역 프리렌더 산출물의 링크를 그대로 따라간다(JS 없이 크롤러가 보는 그래프).
 * @param {Array<{ path: string, html: string }>} pages 허브·지역 프리렌더 산출물
 * @returns {Record<string, { within: number, total: number }>}
 */
export function placeLinkDepth(pages, places, maxDepth = 3) {
  const hubUrl = { [`prerender/_hosts/${PLACE_HOST}.html`]: '/', [`prerender/_hosts/${PLACE_HOST}.en.html`]: '/en' };
  const urlOf = (path) => hubUrl[path] ?? path.replace(/^prerender/, '').replace(/\.html$/, '');
  const htmlByUrl = new Map(pages.map((p) => [urlOf(p.path), p.html]));
  const depth = new Map([['/', 0], ['/en', 0]]);
  const queue = ['/', '/en'];
  while (queue.length > 0) {
    const url = queue.shift();
    const next = depth.get(url) + 1;
    if (next > maxDepth) continue;
    for (const m of (htmlByUrl.get(url) ?? '').matchAll(/<a href="([^"]+)"/g)) {
      if (depth.has(m[1])) continue;
      depth.set(m[1], next);
      if (htmlByUrl.has(m[1])) queue.push(m[1]);
    }
  }
  return Object.fromEntries(
    LANGS.map((lang) => {
      const tierA = (places[lang] ?? []).filter(isTierA);
      return [lang, { within: tierA.filter((d) => depth.has(attractionPath(lang, d.id))).length, total: tierA.length }];
    }),
  );
}

// ─── place 속성 랜딩 프리렌더 ─────────────────────────────────────────────────
//
// 「부산 중구 주차 가능 관광지」처럼 속성 하나 × 시군구 하나. 대상은 커밋된 목록(place-landings.json)
// 뿐이고 빌드는 고르지 않는다. 색인은 PLACE_LANDINGS_INDEXABLE 하나가 연다(기본 닫힘).

/** 랜딩 하나에 보이는 결과 수 — 선정 스크립트가 중복도를 잰 id 수와 같다 */
const LANDING_RESULTS = 30;

const landingKey = (e) => `${e.lang}/${e.code}/${e.attr}`;

/**
 * 항목의 지역 행(시도·시군구). 시군구가 그 언어의 지역 색인(지역 페이지가 있는 코드)에 없으면 null —
 * 행정구역 개편으로 코드가 사라진 경우다. 그 랜딩은 만들지 않는다(옛 주소는 nginx 가 301).
 */
function landingRegions(entry, regions) {
  const rows = regions[entry.lang] ?? [];
  const sigungu = rows.find((r) => r.level === 'SIGUNGU' && r.code === entry.code);
  const sido = rows.find((r) => r.level === 'SIDO' && r.code === entry.code.slice(0, 2));
  return sigungu && sido ? { sido, sigungu } : null;
}

/**
 * 속성 랜딩 조회 — 항목마다 필터 질의 1회(size 30). N 은 이 응답의 `totalElements` 다
 * (facet 은 실패 때 null 이라 쓰지 않는다). 질의는 선정 스크립트·SPA 프리셋과 같다:
 * 관광 분류 + 속성 파라미터 하나 + 시도 2자리·시군구 3자리. 하나라도 실패하면 예외 — 섹션 실패다.
 * 모집단 밖 항목은 페이지를 만들지 않으므로 조회하지 않는다.
 * @returns {Promise<Map<string, Record<string, any>>>} `lang/code/attr` → 검색 응답
 */
export async function fetchPlaceLandings(landings, regions, get = getJson) {
  const results = new Map();
  for (const entry of landings) {
    if (!landingRegions(entry, regions)) continue;
    const def = PLACE_LANDING_ATTRS.find((a) => a.attr === entry.attr);
    if (!def) throw new Error(`알 수 없는 랜딩 속성: ${landingKey(entry)}`);
    const params = new URLSearchParams({
      lang: entry.lang,
      category: SIGHT_CATEGORIES.join(','),
      sidoCode: entry.code.slice(0, 2),
      sigunguCode: entry.code.slice(2),
      [def.param.key]: def.param.value,
      sort: 'relevance',
      page: '0',
      size: String(LANDING_RESULTS),
    });
    results.set(landingKey(entry), await get(`/api/search/attractions?${params.toString().replace(/%2C/g, ',')}`));
  }
  return results;
}

/** 주소 앞부분 — 시도·시군구·도로명까지 */
function addressHead(address) {
  return sourceText(address).split(/\s+/).slice(0, 3).join(' ');
}

/**
 * 속성 랜딩 산출물 — 쓰기와 분리해 단위 검증한다.
 *
 * - 모집단 밖 항목은 만들지 않고 경고한다(행정구역 개편 — 옛 주소는 nginx 가 시도 허브로 301).
 * - 은퇴·하한 미달 항목은 만들되 noindex·sitemap·llms 제외(이미 생긴 주소를 빌드 사이에 없애지 않는다). 미달은 경고.
 * - 랜딩 간 title·description 이 겹치면 빌드를 세운다.
 * @param {string} shell
 * @param {{ landings: Array<Record<string, any>>, regions: Record<string, Array<Record<string, any>>>,
 *           results: Map<string, Record<string, any>>, indexable?: boolean }} input
 * @returns {{ pages: Array<{ path: string, html: string, entry: Record<string, any>, url: string, heading: string,
 *           count: number | null, asOf: string | null, indexed: boolean, alternates?: Array<Record<string, string>> }>,
 *           warnings: string[] }}
 */
export function placeLandingPages(shell, { landings, regions, results, indexable = PLACE_LANDINGS_INDEXABLE }) {
  const warnings = [];
  const prepared = [];
  for (const entry of landings ?? []) {
    const where = landingRegions(entry, regions);
    if (!where) {
      warnings.push(`속성 랜딩 ${landingKey(entry)} — 시군구 ${entry.code} 가 지역 색인에 없어 만들지 않습니다(행정구역 개편이면 목록을 고치세요)`);
      continue;
    }
    const data = results.get(landingKey(entry)) ?? null;
    const count = data?.totalElements ?? null;
    const shown = (data?.attractions ?? []).slice(0, LANDING_RESULTS);
    const asOf = landingAsOf(shown);
    const enough = count != null && count >= PLACE_LANDING_MIN_RESULTS;
    if (!enough && !entry.retired) {
      warnings.push(`속성 랜딩 ${landingKey(entry)} — 현재 ${count ?? '건수 없음'}건으로 하한 ${PLACE_LANDING_MIN_RESULTS}건 미달, noindex 로 냅니다`);
    }
    prepared.push({ entry, ...where, count, asOf, shown, linkable: !entry.retired && enough });
  }

  // 국·영 둘 다 색인되는 (code, attr) 에만 hreflang 을 건다
  const indexedKeys = new Set(prepared.filter((p) => indexable && p.linkable).map((p) => landingKey(p.entry)));
  const pages = prepared.map((p) => {
    const { entry, sido, sigungu, count, asOf, shown } = p;
    const lang = entry.lang;
    const meta = landingMeta(lang, sido, sigungu, entry.attr, { count, asOf });
    const path = landingPath(lang, entry.code, entry.attr);
    const url = `${PLACE_ORIGIN}${path}`;
    const indexed = indexable && p.linkable;
    const other = lang === 'en' ? 'ko' : 'en';
    const paired = indexed && indexedKeys.has(landingKey({ ...entry, lang: other }));
    const alternates = paired ? placeHreflangAlternates(`/regions/${entry.code}/${entry.attr}`) : undefined;

    const hubName = lang === 'en' ? 'Explore Korea' : '한국 관광지 탐색';
    const sigunguName = regionDisplayName(lang, sigungu);
    const items = shown
      .map((a) => {
        const category = placeCategoryLabel(a.category, lang);
        const address = addressHead(a.address);
        return (
          `<li><a href="${attractionPath(lang, a.id)}">${escapeHtml(sourceText(a.title) || `#${a.id}`)}</a>` +
          ` · ${escapeHtml(category)}${address ? ` · ${escapeHtml(address)}` : ''}</li>`
        );
      })
      .join('');
    // 형제: 같은 언어에서 같은 시군구 다른 속성 · 같은 시도 같은 속성 — 비은퇴·현재 N 이 하한 이상인 것만
    const siblings = prepared.filter(
      (s) =>
        s !== p &&
        s.linkable &&
        s.entry.lang === lang &&
        ((s.entry.code === entry.code && s.entry.attr !== entry.attr) ||
          (s.entry.code !== entry.code && s.entry.code.slice(0, 2) === entry.code.slice(0, 2) && s.entry.attr === entry.attr)),
    );
    const siblingLinks = siblings
      .map(
        (s) =>
          `<li><a href="${landingPath(lang, s.entry.code, s.entry.attr)}">${escapeHtml(
            landingMeta(lang, s.sido, s.sigungu, s.entry.attr).heading,
          )}</a></li>`,
      )
      .join('');

    const html = compose(shell, {
      lang,
      title: meta.title,
      description: meta.description,
      canonical: url,
      siteName: placeBrand(lang),
      image: ogCardUrl(PLACE_ORIGIN, 'place'),
      imageAlt: meta.heading,
      noindex: !indexed,
      ...(alternates ? { alternates } : {}),
      body: shellBody(
        `<nav><a href="${placePath(lang, '')}">${escapeHtml(hubName)}</a>` +
          ` › <a href="${regionPath(lang, sido.code)}">${escapeHtml(regionDisplayName(lang, sido))}</a>` +
          ` › <a href="${regionPath(lang, sigungu.code)}">${escapeHtml(sigunguName)}</a></nav>` +
          `<h1>${escapeHtml(meta.heading)}</h1>` +
          (meta.sentence ? `<p>${escapeHtml(meta.sentence)}</p>` : '') +
          (items ? `<ul>${items}</ul>` : '') +
          (siblingLinks
            ? `<h2>${lang === 'en' ? 'Related lists' : '함께 보기'}</h2><ul>${siblingLinks}</ul>`
            : '') +
          `<p><a href="${regionPath(lang, sigungu.code)}">${escapeHtml(
            lang === 'en' ? `All attractions in ${sigunguName}` : `${sigunguName} 관광지 전체 보기`,
          )}</a> · <a href="${placePath(lang, '')}">${escapeHtml(hubName)}</a></p>`,
      ),
    });
    return {
      path: prerenderFile(path, indexed),
      html,
      entry,
      url,
      heading: meta.heading,
      title: meta.title,
      description: meta.description,
      count,
      asOf,
      indexed,
      alternates,
    };
  });

  // 품질 게이트 — 같은 title·description 의 랜딩이 둘이면 서로를 깎는다. 쓰기 전에 세운다
  for (const field of ['title', 'description']) {
    const seen = new Map();
    for (const page of pages) {
      const prev = seen.get(page[field]);
      if (prev) {
        throw new PartialSeoFailure(`속성 랜딩 ${field} 중복 — ${prev} · ${landingKey(page.entry)}: "${page[field]}"`);
      }
      seen.set(page[field], landingKey(page.entry));
    }
  }
  return { pages, warnings };
}

/**
 * 랜딩·편집 페이지의 프리렌더 파일 경로. 색인하지 않는 페이지는 `prerender/_noindex/` 아래 같은 경로로 쓴다 —
 * nginx 가 원래 자리에 파일이 없으면 `@place_noindex` 에서 이 자리를 찾고 `X-Robots-Tag: noindex, follow` 를 붙인다.
 * 색인 판단은 여기 한 곳이고 nginx 는 스위치를 모른다. 식은 nginx 의 `/prerender/_noindex$uri.html` 과 같다.
 * @param {string} pathname 페이지 주소의 경로(`/regions/11110/free`, `/en/regions/…`, `/guides/{slug}`)
 */
function prerenderFile(pathname, indexed) {
  return `prerender${indexed ? '' : '/_noindex'}${pathname}.html`;
}

/**
 * 속성 랜딩의 place sitemap 항목 — 색인을 연 것만(스위치 · 비은퇴 · 하한 이상).
 * lastmod 는 표시 30건의 원천 수정일 최댓값이고, 없으면 비운다(빌드일로 대신 적지 않는다).
 */
export function placeLandingSitemapEntries(pages = []) {
  return pages
    .filter((p) => p.indexed)
    .map((p) => ({
      loc: p.url,
      ...(p.asOf ? { lastmod: p.asOf } : {}),
      priority: '0.5',
      ...(p.alternates ? { alternates: p.alternates } : {}),
    }));
}

// ─── place 편집 페이지 (/guides) ────────────────────────────────────────────
//
// 본문은 render-content 가 레포 md 에서 만든 생성 JSON 의 `parts` 다(분할은 그쪽 한 곳). 여기서는 html 조각을
// 그대로 잇고, 카드 자리는 상세 응답을 고정 템플릿 + 평문화(guideCard) + escapeHtml 로 채운다.

/** 생성 JSON 전부. 폴더가 없으면 render-content 단계가 빠진 빌드다 — 예외(섹션 실패) */
async function readGuides() {
  const names = (await readdir(GUIDES_JSON_DIR)).filter((n) => n.endsWith('.json')).sort();
  return Promise.all(names.map(async (n) => JSON.parse(await readFile(resolve(GUIDES_JSON_DIR, n), 'utf8'))));
}

/**
 * 편집 페이지 카드 조회 — 관광지마다 `GET /api/search/attractions/{id}` 1회. 404 는 null 로 남긴다.
 * @returns {Promise<Map<string, Record<string, any> | null>>}
 */
export async function fetchPlaceGuideCards(guides, get = (path) => getJson(path, { notFound: true })) {
  const cards = new Map();
  for (const guide of guides) {
    for (const id of guide.attractionIds) {
      if (!cards.has(id)) cards.set(id, await get(`/api/search/attractions/${id}`));
    }
  }
  return cards;
}

function guideCardHtml(attraction) {
  const c = guideCard(attraction);
  const rows = c.rows.map((r) => `<dt>${escapeHtml(r.label)}</dt><dd>${escapeHtml(r.value)}</dd>`).join('');
  return (
    `<section data-guide-card-id="${escapeHtml(c.id)}"><h3><a href="${attractionPath('ko', c.id)}">${escapeHtml(c.name)}</a></h3>` +
    (c.address ? `<p>${escapeHtml(c.address)}</p>` : '') +
    `<dl>${rows}</dl></section>`
  );
}

/**
 * 편집 페이지 산출물 — 쓰기와 분리해 단위 검증한다.
 *
 * - draft: noindex·「검수 전 초안」 띠, sitemap·llms·목록 제외. 카드 관광지가 404 면 그 카드만 빼고 경고.
 * - published: 카드 관광지가 404 면 빌드를 세운다(원본 경로·id 를 메시지에). 복구는 그 id 를 본문 표지·attractionIds 에서
 *   빼거나 draft 로 되돌리는 커밋 하나다.
 * - 목록(`guides/index.html`)은 published 가 1장 이상일 때만 만든다 — 0장이면 nginx 가 404.
 * - 본문의 속성 랜딩 링크가 이번 빌드에서 하한 미만이면 경고한다(목록 밖·은퇴는 render-content 가 이미 세웠다).
 * @param {string} shell
 * @param {{ guides: Array<Record<string, any>>, cards: Map<string, Record<string, any> | null>, buildDate: string,
 *           landingPages?: Array<Record<string, any>> }} input
 */
export function placeGuidePages(shell, { guides = [], cards = new Map(), buildDate, landingPages = [] }) {
  const warnings = [];
  const landingCount = new Map(
    landingPages.map((p) => [landingPath(p.entry.lang, p.entry.code, p.entry.attr), p.count]),
  );
  const pages = guides.map((guide) => {
    const published = guide.status === 'published';
    const missing = guide.attractionIds.filter((id) => cards.get(id) == null);
    if (missing.length > 0 && published) {
      throw new PartialSeoFailure(
        `편집 페이지 ${guide.source} — 관광지 ${missing.join(', ')} 이(가) 404 입니다. ` +
          '그 id 를 본문 표지·attractionIds 에서 빼거나 status: draft 로 되돌리세요.',
      );
    }
    for (const id of missing) warnings.push(`편집 페이지 ${guide.source} — 관광지 ${id} 404, 그 카드를 빼고 냅니다(draft)`);

    const content = guide.parts
      .map((part) => {
        if ('html' in part) return part.html; // render-content 검사를 통과한 레포 원본
        const a = cards.get(part.cardId);
        return a ? guideCardHtml(a) : '';
      })
      .join('');
    for (const m of content.matchAll(/href="(\/(?:en\/)?regions\/[^/"]+\/[^/"]+)"/g)) {
      const count = landingCount.get(m[1]);
      if (count == null || count < PLACE_LANDING_MIN_RESULTS) {
        warnings.push(`편집 페이지 ${guide.source} — 속성 랜딩 ${m[1]} 이 이번 빌드에서 ${count == null ? '건수 없음' : `${count}건`}으로 하한 ${PLACE_LANDING_MIN_RESULTS}건 미달`);
      }
    }

    const meta = guideMeta(guide);
    const url = guideUrl(guide.slug);
    const html = compose(shell, {
      lang: 'ko',
      title: meta.title,
      description: meta.description,
      canonical: url,
      siteName: placeBrand('ko'),
      image: ogCardUrl(PLACE_ORIGIN, 'place'),
      imageAlt: meta.heading,
      noindex: !published,
      body: shellBody(
        `<nav><a href="${placePath('ko', '')}">한국 관광지 탐색</a>` +
          (published ? ` › <a href="${guidePath()}">${escapeHtml(GUIDE_INDEX_META.heading)}</a>` : '') +
          '</nav>' +
          (published ? '' : `<p role="note"><strong>${escapeHtml(GUIDE_DRAFT_BAND)}</strong></p>`) +
          `<h1>${escapeHtml(meta.heading)}</h1>` +
          `<p>${escapeHtml(guideCardAsOf(buildDate))}</p>` +
          `<article>${content}</article>`,
      ),
    });
    return { path: prerenderFile(guidePath(guide.slug), published), html, guide, url, indexed: published };
  });

  const listed = pages.filter((p) => p.indexed);
  let index = null;
  if (listed.length > 0) {
    const url = guideUrl();
    index = {
      path: 'prerender/guides/index.html',
      url,
      html: compose(shell, {
        lang: 'ko',
        title: GUIDE_INDEX_META.title,
        description: GUIDE_INDEX_META.description,
        canonical: url,
        siteName: placeBrand('ko'),
        image: ogCardUrl(PLACE_ORIGIN, 'place'),
        imageAlt: GUIDE_INDEX_META.heading,
        body: shellBody(
          `<nav><a href="${placePath('ko', '')}">한국 관광지 탐색</a></nav>` +
            `<h1>${escapeHtml(GUIDE_INDEX_META.heading)}</h1><ul>` +
            listed
              .map((p) => `<li><a href="${guidePath(p.guide.slug)}">${escapeHtml(p.guide.title)}</a> — ${escapeHtml(p.guide.description)}</li>`)
              .join('') +
            '</ul>',
        ),
      }),
    };
  }
  return { pages, index, warnings };
}

/**
 * 편집 페이지의 place sitemap 항목 — published 와 목록만. lastmod 는 검수일
 * @param {{ pages: Array<Record<string, any>>, index?: Record<string, any> | null }} [guidePages]
 */
export function placeGuideSitemapEntries(guidePages = { pages: [], index: null }) {
  if (!guidePages.index) return [];
  return [
    { loc: guidePages.index.url, priority: '0.5' },
    ...guidePages.pages
      .filter((p) => p.indexed)
      .map((p) => ({ loc: p.url, ...(isoDate(p.guide.reviewedAt) ? { lastmod: isoDate(p.guide.reviewedAt) } : {}), priority: '0.6' })),
  ];
}

/**
 * 혜택 허브 프리렌더 (ADR-0069, 2026-08-24 색인 개방).
 *
 * 초기 HTML 도 SPA 와 같은 /go/ 링크, rel 및 카드별 제휴 고지를 제공한다.
 * 리다이렉터는 계속 robots 에서 제외한다.
 *
 * 언퍼러(카카오톡·슬랙·X)는 JS 를 실행하지 않으므로 OG 는 여기서 확정돼야 한다.
 */
async function renderDealHub(shell, sections = []) {
  await emit(`prerender/_hosts/${DEAL_HOST}.html`, renderDealHubHtml(shell, sections));
}

/** 허브 HTML — 파일 쓰기와 분리해 렌더 규칙만 단위 검증한다 (renderRegionDetail 과 같은 형태) */
export function renderDealHubHtml(shell, sections = []) {
  const meta = dealHubMeta();
  const filled = sections.filter((s) => (s.offers ?? []).length > 0);
  const body = filled
    .map((section) => {
      const items = section.offers
        .map((o) => {
          const line = [dealOfferKind(o), o.merchant, o.benefit, o.title].filter(Boolean).join(' · ');
          const summary = o.summary ? ` ${o.summary}` : '';
          const rel = o.disclosureRequired ? 'sponsored nofollow noopener' : 'nofollow noopener';
          const disclosure = o.disclosureRequired ? ` <span>${escapeHtml(DEAL_AFFILIATE_NOTE)}</span>` : '';
          const href = `/go/${encodeURIComponent(o.slug)}`;
          return `<li><a href="${escapeHtml(href)}" rel="${rel}" target="_blank">${escapeHtml(line)}${escapeHtml(summary)}${disclosure}</a></li>`;
        })
        .join('');
      return `<h2>${escapeHtml(section.category.label)}</h2><ul>${items}</ul>`;
    })
    .join('');
  return compose(shell, {
    lang: 'ko',
    title: meta.title,
    description: meta.description,
    canonical: meta.canonical,
    siteName: DEAL_SITE_NAME,
    image: meta.image,
    imageAlt: DEAL_BRAND,
    jsonLd: [
      collectionPageJsonLd('ko', meta, meta.canonical, { name: DEAL_SITE_NAME, url: DEAL_ORIGIN }),
      websiteJsonLd({ name: DEAL_SITE_NAME, url: DEAL_ORIGIN }),
    ],
    body: shellBody(
      `<h1>${escapeHtml(DEAL_BRAND)}</h1><p>${escapeHtml(meta.description)}</p><p>${escapeHtml(DEAL_CONDITIONS_NOTE)}</p>${body}`,
    ),
  });
}

/**
 * 혜택 카탈로그 — 허브 프리렌더 본문과 llms.txt 가 함께 쓴다.
 * 오퍼는 수십 건 규모라 허브 응답 한 번이면 전량이다.
 */
async function fetchDealSections() {
  const sections = await getJson('/api/v1/deal/sections');
  return Array.isArray(sections) ? sections : [];
}

export function dealSitemapEntries() {
  // 허브 한 장이 전부다. 카테고리·오퍼별 URL 을 만들지 않는 이유는 오퍼가 수십 건인
  // 지금 그것을 쪼개면 링크 두세 개짜리 doorway page 가 되어, 열려는 색인을 오히려 깎아서다.
  // 검색은 `?q=` 로 같은 URL 위에서 돈다 (canonical 은 항상 `/`).
  return [{ loc: dealUrl('/'), priority: '1.0' }];
}

export function dealLlmsTxt(sections) {
  const body = sections
    .filter((s) => (s.offers ?? []).length > 0)
    .map((section) => {
      const items = section.offers
        .map((o) => `- ${o.merchant} · ${o.benefit} — ${o.title}${o.summary ? ` (${o.summary})` : ''}`)
        .join('\n');
      return `## ${section.category.label}\n${items}`;
    })
    .join('\n\n');
  return `# ${DEAL_BRAND}

> 여행 · 커머스 · 디지털구독 · 교육 · 생활 카테고리의 혜택 링크를 모아 분류하고,
> 이름 · 제공처 · 혜택으로 검색할 수 있게 정리한 곳입니다.
> 제휴 링크에는 "제휴 링크 · 구매 시 수수료를 받습니다" 고지가 붙습니다.

${body}

## 참고
- [혜택 허브](${DEAL_ORIGIN}/)
`;
}

/**
 * 랭킹 보드 색인 — sitemap 용 slug 목록.
 *
 * 경로 화면(`/route`)은 넣지 않는다. 입력에 따라 결과가 달라지는 도구라 색인해도
 * 크롤러가 볼 것은 빈 폼뿐이다.
 */
async function fetchRankingBoardIndex() {
  const boards = await getJson('/api/v1/ranking/boards');
  return Array.isArray(boards) ? boards : [];
}

/**
 * 여러 카페가 함께 파는 음료의 카페별 비교. 음료명 목록이 브랜드 수를 주고, 기준을 넘는 것만 비교를 받는다.
 * 값은 카페 공식 영양정보라 수집 주기(월 단위) 사이에는 바뀌지 않는다 — 빌드 시점에 굳혀도 낡지 않는다.
 */
async function fetchCafeDrinkComparisons() {
  const names = await getJson(`/api/v1/ranking/cafe/drink-names?minBrands=${CAFE_INDEX_MIN_BRANDS}`);
  const indexed = (Array.isArray(names) ? names : []).filter((n) => n.brandCount >= CAFE_INDEX_MIN_BRANDS);
  const drinks = [];
  for (const n of indexed) {
    const brands = await getJson(`/api/v1/ranking/cafe/drink-names/compare?name=${encodeURIComponent(n.drinkName)}`);
    const rows = Array.isArray(brands) ? brands : [];
    // 비교 표에는 별칭으로 묶인 브랜드도 실린다. 제목에 적는 카페 수는 표의 줄 수와 같아야 한다.
    drinks.push({ drinkName: n.drinkName, brandCount: rows.length || n.brandCount, brands: rows });
  }
  return drinks;
}

/** 브랜드별 음료 목록 — 화면(`/cafe/brand/:slug`)과 같은 목록 API 의 메뉴별 대표 레시피를 싣는다. */
export async function fetchCafeBrandMenus() {
  const brands = await getJson('/api/v1/ranking/cafe/brands');
  const listed = [];
  for (const brand of Array.isArray(brands) ? brands : []) {
    const page = await getJson(`/api/v1/ranking/cafe/drinks?brand=${encodeURIComponent(brand.brandSlug)}&grouped=true&size=200`);
    const menus = (page?.brandGroups ?? []).flatMap((group) => group.menus ?? []).map((menu) => menu.representative).filter(Boolean);
    // 표의 줄 수가 서버가 센 메뉴 수와 다르면 일부가 빠진 표다 — 그대로 내보내지 않는다.
    if (page?.menuCount != null && page.menuCount !== menus.length) {
      throw new Error(`${brand.brandSlug} 메뉴 ${page.menuCount}종 가운데 ${menus.length}종만 받았습니다`);
    }
    // 공개할 음료가 없는 브랜드는 주소를 만들지 않는다.
    if (menus.length > 0) {
      listed.push({ brandSlug: brand.brandSlug, brandName: brand.brandName, checkedAt: brand.checkedAt, sourceUrls: brand.sourceUrls ?? [], menus: sortCafeBrandMenus(menus) });
    }
  }
  return listed;
}

/**
 * 화면의 브랜드 목록 기본 순서(1회 제공량 당류 낮은 순)와 같다. 여러 잔 분량 제품과 열량에 맞지 않는 당류,
 * 밝히지 않은 값은 뒤로 보내고, 값이 같으면 음료 식별자순이다.
 */
export function sortCafeBrandMenus(menus) {
  const sugar = (r) => (r.multiServing || r.sugarDoubtful || r.sugarG == null || !Number.isFinite(Number(r.sugarG)) ? null : Number(r.sugarG));
  return [...menus].sort((a, b) => {
    const l = sugar(a), r = sugar(b);
    if (l === null || r === null) return l === null ? (r === null ? String(a.drinkKey).localeCompare(String(b.drinkKey)) : 1) : -1;
    return l - r || String(a.drinkKey).localeCompare(String(b.drinkKey));
  });
}

export function cafeDrinkPath(drinkName) {
  return `/cafe/drink/${encodeURIComponent(drinkName)}`;
}

/** 그 음료의 대표 메뉴 가운데 가장 최근에 확인한 날. 자료가 없으면 lastmod 를 싣지 않는다. */
export function cafeDrinkLastmod(drink) {
  const dates = (drink.brands ?? []).map((b) => b.representative?.checkedAt).filter((d) => /^\d{4}-\d{2}-\d{2}$/.test(d ?? ''));
  return dates.length ? dates.sort().at(-1) : undefined;
}

export function rankSitemapEntries(boards, cafeDrinks = [], cafeBrands = []) {
  const cafeLastmod = cafeDrinks.map(cafeDrinkLastmod).filter(Boolean).sort().at(-1);
  return [
    { loc: rankUrl('/'), priority: '0.9' },
    { loc: rankUrl('/events'), priority: '0.8' },
    { loc: rankUrl('/cafe'), priority: '0.7', lastmod: cafeLastmod },
    { loc: rankUrl('/prompts'), priority: '0.7' },
    ...cafeDrinks.map((d) => ({ loc: rankUrl(cafeDrinkPath(d.drinkName)), priority: '0.6', lastmod: cafeDrinkLastmod(d) })),
    ...cafeBrands.map((b) => ({ loc: rankUrl(cafeBrandPath(b.brandSlug)), priority: '0.6', lastmod: b.checkedAt })),
    ...boards.map((b) => ({ loc: rankUrl(`/boards/${b.slug}`), priority: '0.6' })),
  ];
}

/**
 * 랭킹 허브 프리렌더 (ADR-0081).
 *
 * 보드 상세는 찍지 않는다 — 값이 매일 바뀌는데 프리렌더는 빌드 시점에 굳는다. 굳은 가격을
 * 내보내면 크롤러가 어제 값을 오늘 문서로 읽는다. 주소는 sitemap 이 알리고, 내용은
 * 라우트 + useSeo 가 채운다.
 */
async function renderRankHub(shell, boards = [], cafeDrinks = [], cafeBrands = []) {
  const meta = rankHubMeta();
  // 보드 링크는 제목·범위만 싣는다 — 값(가격·순위)은 매일 바뀌어 프리렌더에 굳히면 크롤러가
  // 어제 값을 오늘 문서로 읽는다. 주소를 아는 것과 값을 아는 것은 다른 일이다.
  // 2026-09-13 실측: 허브 본문에 링크가 하나도 없어 보드 URL 은 sitemap 에만 있었다.
  const boardLinks = boards
    .map((b) => `<li><a href="/boards/${escapeHtml(b.slug)}">${escapeHtml(b.title)}</a>${b.scopeName ? ` · ${escapeHtml(b.scopeName)}` : ''}</li>`)
    .join('');
  const html = compose(shell, {
    lang: 'ko',
    title: meta.title,
    description: meta.description,
    canonical: meta.canonical,
    siteName: RANK_SITE_NAME,
    image: meta.image,
    imageAlt: RANK_BRAND,
    jsonLd: [websiteJsonLd({ name: RANK_SITE_NAME, url: RANK_ORIGIN })],
    body: shellBody(
      `<h1>${escapeHtml(RANK_BRAND)}</h1><p>${escapeHtml(meta.description)}</p>` +
        '<h2><a href="/events">오늘 뭐하지?</a></h2><p>지역별 오늘 진행 중인 축제·공연·전시와 행사 상세를 확인하세요.</p>' +
        '<h2><a href="/prompts">분야별 프롬프트 동료 리뷰</a></h2><p>분야·업무별 예시로 시작하고, 직접 쓰던 프롬프트와 동료 리뷰를 나눠요.</p>' +
        `<h2><a href="/cafe">카페 음료 성분 비교</a></h2><p>커피와 카페 음료의 카페인·당류·칼로리를 브랜드와 식약처가 공개한 영양정보로 비교합니다.</p>` +
        cafeDrinkLinks(cafeDrinks) +
        (boardLinks ? `<h2>주유소 최저가</h2><p>${escapeHtml(RANK_COVERAGE_NOTE)} ${escapeHtml(RANK_GAS_SOURCE)}</p><ul>${boardLinks}</ul>` : ''),
    ),
  });
  await emit(`prerender/_hosts/${RANK_HOST}.html`, html);
  const peerMeta = peerPromptsMeta();
  await emit(`prerender/_hosts/${RANK_HOST}/prompts.html`, compose(shell, {
    lang: 'ko', title: peerMeta.title, description: peerMeta.description, canonical: peerMeta.canonical,
    siteName: RANK_SITE_NAME, image: peerMeta.image, imageAlt: RANK_BRAND,
    body: shellBody('<h1>분야별 프롬프트 동료 리뷰</h1><p>' + escapeHtml(peerMeta.description) + '</p>' +
      '<h2>사용 맥락과 한계를 함께 공유하세요</h2><p>소프트웨어·데이터·디자인·마케팅·비즈니스·교육 분야의 업무 목적, 모델과 프롬프트 원문을 공유합니다. 동료가 유용했던 점, 한계와 테스트 맥락을 남깁니다.</p>' +
      '<h2>분야와 업무로 찾아보세요</h2><p>분야와 분석·작성·검토·기획·요약 업무 태그를 함께 선택해 필요한 프롬프트를 찾습니다. 작성자는 업무 태그를 최대 세 개 선택할 수 있으며 생략해도 됩니다.</p>' +
      '<section id="examples"><h2>사용 예시</h2><p>편집자가 작성한 원문과 가상 입력·출력 예시를 살펴보고 내 초안으로 가져와 수정할 수 있습니다. 예시 출력은 설명용이며 실제 모델 응답이나 회원 리뷰가 아닙니다. 예시는 평점·순위에 포함되지 않습니다.</p></section>' +
      '<h2>작성하고 미리 본 뒤 공개하세요</h2><p>로그인 전에도 작성과 미리보기를 할 수 있습니다. 초안은 같은 브라우저 탭에 보관하며 로그인 후 최종 게시 동작을 해야 공개됩니다.</p>' +
      '<p>리뷰 세 개부터 같은 분야 안에서 평점 평균과 리뷰 수로 비교합니다. 리뷰가 적거나 없는 글은 순위 미정으로 표시합니다. 분야·역할은 본인 소개이며 검증된 전문가 자격이 아닙니다.</p>' +
      '<p><a href="/prompts/new">프롬프트 공유하기</a> · <a href="/">랭킹 홈</a></p>'),
  }));
  await emit(`prerender/_hosts/${RANK_HOST}/cafe.html`, renderCafeHtml(shell, cafeDrinks, cafeBrands));
  for (const brand of cafeBrands) {
    if (!/^[a-z0-9-]+$/.test(brand.brandSlug)) continue;
    await emit(`prerender/_hosts/${RANK_HOST}/cafe/brand/${brand.brandSlug}.html`, renderCafeBrandHtml(shell, brand, cafeBrands));
  }
  for (const drink of cafeDrinks) {
    // nginx 는 디코딩한 경로로 파일을 찾는다 — 파일 이름은 음료명 그대로다.
    if (drink.drinkName.includes('/')) continue;
    await emit(`prerender/_hosts/${RANK_HOST}/cafe/drink/${drink.drinkName}.html`, renderCafeDrinkHtml(shell, drink, cafeDrinks));
  }
}

function cafeDrinkLinks(cafeDrinks = []) {
  if (cafeDrinks.length === 0) return '';
  const items = cafeDrinks
    .map((d) => `<li><a href="${escapeHtml(cafeDrinkPath(d.drinkName))}">${escapeHtml(d.drinkName)} 카페별 비교</a> · 카페 ${d.brandCount}곳</li>`)
    .join('');
  return `<h2>많이 비교하는 음료</h2><ul>${items}</ul>`;
}

function cafeBrandLinks(cafeBrands = [], except = undefined) {
  const items = cafeBrands
    .filter((b) => b.brandSlug !== except)
    .map((b) => `<li><a href="${escapeHtml(cafeBrandPath(b.brandSlug))}">${escapeHtml(b.brandName)} 음료</a></li>`)
    .join('');
  return items ? `<h2>${except ? '다른 브랜드' : '브랜드별 음료'}</h2><ul>${items}</ul>` : '';
}

/** Host-scoped route HTML follows ADR-0062's nginx _hosts/$host lookup. */
export function renderCafeHtml(shell, cafeDrinks = [], cafeBrands = []) {
  const meta = cafeMeta();
  return compose(shell, {
    lang: 'ko', title: meta.title, description: meta.description, canonical: meta.canonical,
    siteName: RANK_SITE_NAME, image: meta.image, jsonLd: meta.jsonLd,
    body: shellBody('<h1>카페 음료 성분 비교</h1><p>' + escapeHtml(meta.description) + '</p><h2>당류, 카페인, 칼로리 한눈에 비교해 보세요!</h2><p><a href="/cafe/search">음료 검색</a> · <a href="/cafe/filter">조건별로 찾아보기</a></p>' + cafeDrinkLinks(cafeDrinks) + cafeBrandLinks(cafeBrands) + '<p>공식 기본 레시피 기준 · 미공개는 0이 아닙니다. 디카페인은 0mg와 다릅니다.</p>'),
  });
}

function cafeCaffeineText(row) {
  if (row.caffeineStatus === 'DECAF') return '디카페인';
  if (row.caffeineStatus === 'UNDISCLOSED' || row.caffeineMg == null) return '미공개';
  return `${Number(row.caffeineMg)}mg`;
}

function cafeAmount(value, unit) {
  return value == null ? '미공개' : `${Number(value)}${unit}`;
}

/**
 * 한 브랜드의 음료 목록 — 메뉴마다 대표 레시피 한 줄. 상표 안내와 자료 출처를 함께 싣는다.
 * 화면은 온도·사이즈별 레시피를 모두 세므로 표에 개수를 적지 않는다(적으면 화면의 개수와 어긋난다).
 */
export function renderCafeBrandHtml(shell, brand, cafeBrands = []) {
  const meta = cafeMeta({ brand: { slug: brand.brandSlug, name: brand.brandName } });
  const rows = brand.menus
    .map((r) => {
      const basis = [r.temperature, r.sizeLabel, r.cupVolumeMl != null ? `${Number(r.cupVolumeMl)}ml` : null, r.multiServing ? '여러 잔 분량' : null].filter(Boolean).join(' · ');
      return `<tr><th scope="row">${escapeHtml(r.menuName ?? '')}</th><td>${escapeHtml(basis || '기본')}</td>` +
        `<td>${escapeHtml(cafeCaffeineText(r))}</td><td>${escapeHtml(r.sugarDoubtful ? '확인 필요' : cafeAmount(r.sugarG, 'g'))}</td><td>${escapeHtml(cafeAmount(r.kcal, 'kcal'))}</td></tr>`;
    })
    .join('');
  const sources = [...new Set((brand.sourceUrls ?? []).map((url) => { try { return new URL(url).origin; } catch { return null; } }).filter(Boolean))].slice(0, 3)
    .map((origin) => `<a href="${escapeHtml(origin)}" rel="nofollow noopener">${escapeHtml(origin.replace(/^https?:\/\/(www\.)?/, ''))}</a>`)
    .join(' · ');
  return compose(shell, {
    lang: 'ko', title: meta.title, description: meta.description, canonical: meta.canonical,
    siteName: RANK_SITE_NAME, image: meta.image, jsonLd: meta.jsonLd,
    body: shellBody(
      `<h1>${escapeHtml(brand.brandName)} 음료 비교</h1><p>${escapeHtml(meta.description)}</p>` +
        `<table><caption>${escapeHtml(brand.brandName)} 음료 · 메뉴마다 온도·사이즈 한 가지 · 1회 제공량 기준 · 당류 낮은 순</caption>` +
        `<thead><tr><th scope="col">음료</th><th scope="col">온도·사이즈</th><th scope="col">카페인</th><th scope="col">당류</th><th scope="col">칼로리</th></tr></thead>` +
        `<tbody>${rows}</tbody></table>` +
        '<p>공식 기본 레시피 기준 · 미공개는 0이 아닙니다. 디카페인은 0mg와 다릅니다.</p>' +
        (sources ? `<p>자료 출처: ${sources}${brand.checkedAt ? ` · 확인일 ${escapeHtml(brand.checkedAt)}` : ''}</p>` : '') +
        '<p>상호와 로고는 각 권리자의 상표이며 브랜드와 제휴하지 않습니다.</p>' +
        cafeBrandLinks(cafeBrands, brand.brandSlug) +
        '<p><a href="/cafe">카페 음료 성분 비교</a> · <a href="/cafe/search">음료 검색</a></p>',
    ),
  });
}

/** 음료 하나의 카페별 비교 — 화면(`/cafe/drink/:name`)과 같은 비교 API 의 대표 메뉴를 표로 싣는다. */
export function renderCafeDrinkHtml(shell, drink, cafeDrinks = []) {
  const meta = cafeMeta({ drinkName: drink.drinkName, brandCount: drink.brandCount });
  const related = cafeRelatedDrinkNames(drink.drinkName, cafeDrinks)
    .map((name) => `<li><a href="${escapeHtml(cafeDrinkPath(name))}">${escapeHtml(name)} 카페별 비교</a></li>`)
    .join('');
  const rows = drink.brands
    .map((b) => {
      const r = b.representative ?? {};
      const basis = [r.temperature, r.sizeLabel, r.cupVolumeMl != null ? `${Number(r.cupVolumeMl)}ml` : null].filter(Boolean).join(' · ');
      return `<tr><th scope="row">${escapeHtml(b.brandName)}</th><td>${escapeHtml(r.menuName ?? '')}</td><td>${escapeHtml(basis || '기본')}</td>` +
        `<td>${escapeHtml(cafeCaffeineText(r))}</td><td>${escapeHtml(r.sugarDoubtful ? '확인 필요' : cafeAmount(r.sugarG, 'g'))}</td><td>${escapeHtml(cafeAmount(r.kcal, 'kcal'))}</td></tr>`;
    })
    .join('');
  return compose(shell, {
    lang: 'ko', title: meta.title, description: meta.description, canonical: meta.canonical,
    siteName: RANK_SITE_NAME, image: meta.image, jsonLd: meta.jsonLd,
    body: shellBody(
      `<h1>${escapeHtml(drink.drinkName)} 카페별 비교</h1><p>${escapeHtml(meta.description)}</p>` +
        `<table><caption>카페 ${drink.brandCount}곳의 대표 ${escapeHtml(drink.drinkName)} · 1회 제공량 기준</caption>` +
        `<thead><tr><th scope="col">카페</th><th scope="col">메뉴</th><th scope="col">온도·사이즈</th><th scope="col">카페인</th><th scope="col">당류</th><th scope="col">칼로리</th></tr></thead>` +
        `<tbody>${rows}</tbody></table>` +
        '<p>공식 기본 레시피 기준 · 미공개는 0이 아닙니다. 디카페인은 0mg와 다릅니다.</p>' +
        (related ? `<h2>다른 음료 비교</h2><ul>${related}</ul>` : '') +
        '<p><a href="/cafe">카페 음료 성분 비교</a> · <a href="/cafe/search">다른 음료 검색</a></p>',
    ),
  });
}

/**
 * 광고주 콘솔 루트 셸 (ADR-0098). 본문은 로그인 뒤에 그려지므로 내용은 없고, `noindex` 를
 * 첫 바이트부터 싣는 것이 목적이다 — 없으면 이 호스트의 `/` 가 SPA 셸의 기본 메타로 나간다.
 */
async function renderAdsConsoleShell(shell) {
  const meta = adsConsoleMeta();
  const html = compose(shell, {
    lang: 'ko',
    title: meta.title,
    description: meta.description,
    canonical: meta.canonical,
    siteName: ADS_BRAND,
    noindex: true,
    body: '',
  });
  await emit(`prerender/_hosts/${ADS_HOST}.html`, html);
}

/**
 * rank 의 AEO 진입 문서. 6개 색인 호스트 중 유일하게 없었다 (2026-09-13 실측 404).
 * 보드 목록은 sitemap 이 갖고, 여기는 무엇을 어디서 보면 되는지만 적는다.
 */
function rankLlmsTxt(boards = [], cafeDrinks = [], cafeBrands = []) {
  const list = boards.slice(0, 40).map((b) => `- [${b.title}](${rankUrl(`/boards/${b.slug}`)})`).join('\n');
  const drinks = cafeDrinks.map((d) => `- [${d.drinkName} 카페별 비교](${rankUrl(cafeDrinkPath(d.drinkName))})`).join('\n');
  const brands = cafeBrands.map((b) => `- [${b.brandName} 음료](${rankUrl(cafeBrandPath(b.brandSlug))})`).join('\n');
  return [
    `# ${RANK_SITE_NAME}`,
    '',
    '> 무엇이든 줄 세워 보여주는 리더보드. 카페 음료의 카페인·당류·칼로리를 브랜드와 식약처가 공개한 영양정보로 비교하고, 지역별 최저가 주유소 순위를 보여준다.',
    '',
    '## 시작점',
    `- [허브](${RANK_ORIGIN}/)`,
    `- [카페 음료 성분 비교](${RANK_ORIGIN}/cafe)`,
    `- [오늘 뭐하지?](${RANK_ORIGIN}/events): 오늘 진행 중인 행사`,
    `- [전체 URL 목록](${RANK_ORIGIN}/sitemap.xml)`,
    '',
    '## 데이터',
    `- ${RANK_COVERAGE_NOTE}`,
    `- ${RANK_GAS_SOURCE}`,
    '- 순위는 현재값이 아니라 스냅샷 원장이다 — 등락은 이전 스냅샷과의 차이다',
    '',
    ...(drinks ? ['## 카페 음료 비교', drinks, ''] : []),
    ...(brands ? ['## 카페 브랜드별 음료', brands, ''] : []),
    ...(list ? ['## 보드', list, ''] : []),
  ].join('\n');
}

/**
 * 혜택 허브 robots (2026-08-24 색인 개방).
 *
 * `/go/` 는 계속 막는다 — 아웃바운드 리다이렉터라 크롤러에게는 사이트 밖으로 나가는
 * 문일 뿐이고, 제휴 트래킹 URL 이 색인되면 안 된다. 이 차단은 색인 개방과 무관하게
 * thin affiliate 방어의 한 축이므로 절대 풀지 않는다.
 */
export function dealRobotsTxt() {
  return `User-agent: *
Allow: /
Disallow: /go/

Sitemap: ${DEAL_ORIGIN}/sitemap.xml
`;
}

/**
 * 블로그 색인.
 *
 * 공개 목록 API 를 페이지 단위로 훑는다. 전용 "전체" 엔드포인트를 새로 뚫지 않는 이유는
 * 그 경로가 공개면에 하나 더 생기고, 글이 수천 편이 되기 전에는 페이징 몇 번이 더 싸기 때문이다.
 */
async function fetchBlogIndex() {
  const categories = flattenBlogCategories(await getJson('/api/v1/blog/categories'));
  const posts = [];
  for (let page = 0; page < BLOG_MAX_PAGES; page += 1) {
    const result = await getJson(`/api/v1/blog/posts?page=${page}&size=${BLOG_PAGE_SIZE}`);
    posts.push(...(result.items ?? []));
    if (page + 1 >= (result.totalPages ?? 1)) break;
  }
  return { posts, categories };
}

const BLOG_PAGE_SIZE = 50;
/** 안전장치 — 글이 이 수를 넘으면 sitemap 을 쪼개야 한다는 신호다 */
const BLOG_MAX_PAGES = 40;

function flattenBlogCategories(nodes) {
  return (nodes ?? []).flatMap((node) => [node, ...flattenBlogCategories(node.children)]);
}

/**
 * 블로그 홈 프리렌더.
 *
 * 글 상세는 백엔드가 직접 서빙하므로(ADR-0072 §6) 여기서 찍지 않는다. 홈만 찍는 이유는
 * 목록의 메타가 고정이고, **최근 글 링크가 크롤러의 진입로**가 되기 때문이다 —
 * sitemap 에만 있고 내부 링크가 없는 URL 은 잘 크롤되지 않는다.
 */
async function renderBlogHub(shell, blog) {
  const meta = blogHubMeta(blog.posts?.length ?? 0);
  const links = (blog.posts ?? [])
    .slice(0, 30)
    .map((p) => `<li><a href="/posts/${p.slug}">${escapeHtml(p.title)}</a></li>`)
    .join('');
  const nav = blogCategoryNav(blog);
  const html = compose(shell, {
    lang: 'ko',
    title: meta.title,
    description: meta.description,
    canonical: meta.canonical,
    siteName: BLOG_BRAND,
    image: meta.image,
    imageAlt: BLOG_BRAND,
    body: shellBody(
      `<h1>${escapeHtml(BLOG_BRAND)}</h1><p>${escapeHtml(meta.description)}</p>` +
        `<nav>${nav}</nav><ul>${links}</ul>`,
    ),
  });
  await emit(`prerender/_hosts/${BLOG_HOST}.html`, html);
}

function blogCategoryNav(blog) {
  return blogCategoriesWithPosts(blog)
    .map((c) => `<a href="/c${c.path}">${escapeHtml(c.name)}</a>`)
    .join(' · ');
}

/** 분류 목록 — 화면처럼 하위 분류의 글까지 싣는다. 글이 없는 분류는 noindex 로만 낸다. */
export function blogCategoryPages(shell, blog) {
  return (blog.categories ?? []).map((category) => {
    const posts = (blog.posts ?? []).filter(
      (p) => p.categoryPath === category.path || p.categoryPath?.startsWith(`${category.path}/`),
    );
    const items = posts
      .map((p) => {
        const date = String(p.publishedAt ?? '').slice(0, 10);
        return `<li><h2><a href="/posts/${p.slug}">${escapeHtml(p.title)}</a></h2>` +
          `<p>${escapeHtml(p.summary ?? '')}</p>` +
          `<p>${escapeHtml(p.categoryName)}${date ? ` · <time datetime="${date}">${date}</time>` : ''}</p></li>`;
      })
      .join('');
    return {
      path: `prerender/_hosts/${BLOG_HOST}/c${category.path}.html`,
      html: compose(shell, {
        ...blogCategoryMeta(category),
        lang: 'ko',
        siteName: BLOG_BRAND,
        image: ogCardUrl(BLOG_ORIGIN, 'blog'),
        imageAlt: BLOG_BRAND,
        body: shellBody(
          `<nav><a href="/">${escapeHtml(BLOG_BRAND)}</a></nav><h1>${escapeHtml(category.name)}</h1>` +
            (category.description ? `<p>${escapeHtml(category.description)}</p>` : '') +
            (items ? `<ul>${items}</ul>` : '<p>이 분류에는 아직 글이 없습니다.</p>') +
            `<nav>${blogCategoryNav(blog)}</nav>`,
        ),
      }),
    };
  });
}

// ─── 가상여행 정적 페이지 ────────────────────────────────────────────────────

/** 앱 밖의 정적 HTML 이라 라우터에도 카탈로그에도 없다 — 호스트별 sitemap 이 여기서 받는다. */
export function spaceSitemapEntries(origin) {
  return [...SPACE_EXPERIENCES, ...SPACE_EXHIBITS]
    .filter(({ href }) => href.startsWith(`${origin}/`))
    .map(({ href }) => ({ loc: href, priority: '0.8' }));
}

/**
 * 디오라마 HTML 에 대표 주소와 공유 카드를 넣는다. 원본은 디오라마 레포가 통째로 다시 만들어 덮어쓰므로
 * 파일이 아니라 빌드 산출물에 넣는다. 모든 호스트가 같은 파일을 내므로 대표 주소가 없으면 중복 문서가 된다.
 */
export function withDioramaMeta(html, { href, image, imageAlt }) {
  const head = html.slice(0, html.indexOf('</head>'));
  const title = head.match(/<title>([^<]+)<\/title>/)?.[1];
  const description = head.match(/<meta\s+name="description"\s+content="([^"]+)"/)?.[1];
  if (!title || !description) throw new PartialSeoFailure(`디오라마에 제목이나 설명이 없습니다: ${href}`);
  if (/rel="canonical"/.test(head)) return html;
  // 제목·설명은 원본에서 이미 이스케이프된 값이라 그대로 옮긴다
  const tags = [
    `<link rel="canonical" href="${href}" />`,
    '<meta property="og:type" content="website" />',
    `<meta property="og:title" content="${title.replace(/"/g, '&quot;')}" />`,
    `<meta property="og:description" content="${description}" />`,
    `<meta property="og:url" content="${href}" />`,
    `<meta property="og:image" content="${PLACE_ORIGIN}${image}" />`,
    `<meta property="og:image:alt" content="${escapeHtml(imageAlt)}" />`,
    '<meta name="twitter:card" content="summary_large_image" />',
  ].join('');
  return html.replace('</title>', () => `</title>${tags}`);
}

export function dioramaPages() {
  return [...SPACE_EXPERIENCES, ...SPACE_EXHIBITS]
    .filter(({ href }) => href.startsWith(`${PLACE_ORIGIN}/dioramas/`))
    .map(({ href, parent }) => {
      const { image, imageAlt } = SPACE_EXPERIENCES.find((s) => s.href === href || s.id === parent);
      return { href, file: new URL(href).pathname.slice(1), image, imageAlt };
    });
}

/** 구글봇은 파일마다 압축을 푼 크기로 앞 2MB 까지만 읽는다. */
export const GOOGLEBOT_FILE_LIMIT = 2 * 1024 * 1024;

/**
 * 디오라마 HTML 하나로 내보낼 파일 목록. 뷰어 스크립트를 통째로 품어 구글봇 한도를 넘는 HTML 은
 * 가장 큰 스크립트를 옆 파일로 뺀다. 이름에 내용 해시를 넣어 CDN 이 옛 스크립트를 내주지 않게 한다.
 */
export function dioramaFiles(source, page) {
  const html = withDioramaMeta(source, page);
  if (Buffer.byteLength(html) <= GOOGLEBOT_FILE_LIMIT) return [{ file: page.file, body: html }];
  const [script] = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].sort((a, b) => b[1].length - a[1].length);
  const hash = createHash('sha256').update(script?.[1] ?? '').digest('hex').slice(0, 16);
  const file = page.file.replace(/\.html$/, `.${hash}.js`);
  const slim = script
    ? `${html.slice(0, script.index)}<script src="${basename(file)}"></script>${html.slice(script.index + script[0].length)}`
    : html;
  if (Buffer.byteLength(slim) > GOOGLEBOT_FILE_LIMIT) {
    throw new PartialSeoFailure(`디오라마 HTML 이 구글봇 한도 2MB 를 넘습니다: ${page.href}`);
  }
  return [{ file, body: script[1] }, { file: page.file, body: slim }];
}

async function writeDioramaPages() {
  for (const page of dioramaPages()) {
    const source = await readFile(resolve(DIST, page.file), 'utf8');
    for (const { file, body } of dioramaFiles(source, page)) await writeFile(resolve(DIST, file), body);
  }
}

function blogLlmsTxt(blog) {
  const recent = (blog.posts ?? [])
    .slice(0, 20)
    .map((p) => `- [${p.title}](${blogPostUrl(p.slug)})`)
    .join('\n');
  return `# ${BLOG_BRAND}

> 서버·검색·데이터부터 취미와 일상까지, 직접 만들고 겪은 것을 기록합니다.

## 분류
${blogCategoriesWithPosts(blog).map((c) => `- [${c.name}](${blogCategoryUrl(c.path)})`).join('\n')}

## 최근 글
${recent}

## 참고
- [전체 URL 목록](${BLOG_ORIGIN}/sitemap.xml)
`;
}

/**
 * 분류별 용어집 — `/tech/<slug>` 13장.
 *
 * 개념 하나에 URL 하나를 주지 않는 이유는 copy.mjs 의 이 절 주석에 있다: 풀이가 중앙값 29자라
 * 개념당 한 장이면 얇은 페이지가 162장 생긴다. 분류로 묶으면 한 장이 8~20개 용어를 들고 있어
 * 그 자체로 읽히고, `DefinedTermSet` 이 정확히 이 모양이다.
 * @param {string} shell
 * @param {Array<Record<string, any>>} concepts
 */
async function renderTechGlossaries(shell, concepts) {
  const byCategory = groupConcepts(concepts);
  const nav = techGlossaryNav(byCategory);
  for (const [category, items] of byCategory) {
    const meta = techGlossaryMeta(category, items);
    const terms = items
      .map(
        (c) =>
          `<dt>${escapeHtml(c.name)}${c.synonyms?.length ? ` <span>(${escapeHtml(c.synonyms.join(', '))})</span>` : ''}</dt>` +
          `<dd>${escapeHtml(c.description || '')}</dd>`,
      )
      .join('');
    const html = compose(shell, {
      lang: 'ko',
      ...meta,
      siteName: PORTAL_BRAND,
      imageAlt: meta.heading,
      jsonLd: [
        definedTermSetJsonLd(category, items),
        breadcrumbJsonLd('ko', [
          { name: 'IT 개념 사전', url: portalUrl('/tech') },
          { name: meta.heading, url: meta.canonical },
        ]),
      ],
      body: shellBody(
        `<nav><a href="/tech">IT 개념 사전</a></nav>` +
          `<h1>${escapeHtml(meta.heading)}</h1><p>${escapeHtml(meta.description)}</p>` +
          `<dl>${terms}</dl>` +
          `<h2>다른 분류</h2>${nav}`,
      ),
    });
    await emit(`prerender/tech/${techCategorySlug(category)}.html`, html);
  }
  if (byCategory.size > 0) console.log(`[seo] 용어집 ${byCategory.size}장 · 개념 ${concepts.length}개`);
}

/**
 * 분류별로 묶는다. 개념이 0개인 분류는 만들지 않는다 — 빈 용어집은 얇은 페이지 그 자체다.
 * 순서는 TECH_CATEGORY_KO 의 선언 순서를 따른다(개수순이면 개념이 늘 때마다 목차가 흔들린다).
 * @param {Array<Record<string, any>>} concepts
 * @returns {Map<string, Array<Record<string, any>>>}
 */
function groupConcepts(concepts) {
  const map = new Map();
  for (const category of Object.keys(TECH_CATEGORY_KO)) {
    const items = (concepts ?? [])
      .filter((c) => c.category === category)
      .sort((a, b) => String(a.name).localeCompare(String(b.name), 'ko'));
    if (items.length > 0) map.set(category, items);
  }
  return map;
}

/** @param {Map<string, Array<Record<string, any>>>} byCategory */
function techGlossaryNav(byCategory) {
  const items = [...byCategory.entries()]
    .map(
      ([category, items]) =>
        `<li><a href="${techGlossaryPath(category)}">${escapeHtml(TECH_CATEGORY_KO[category])}</a> · ${items.length}개</li>`,
    )
    .join('');
  return `<ul>${items}</ul>`;
}

async function renderPortalPages(shell, concepts = [], { techDrills = {}, techDrillPreloads = {} } = {}) {
  // /tech 는 용어집 13장으로 들어가는 문이다 — 그 링크가 없으면 sitemap 에만 있는 주소가 되고,
  // 내부 링크 없는 URL 은 잘 크롤되지 않는다.
  const glossaryNav = techGlossaryNav(groupConcepts(concepts));
  for (const path of Object.keys(PORTAL_PAGES)) {
    const drillPage = DRILL_PAGES.find((p) => p.path === path);
    if (drillPage) {
      await emit(`prerender${path}.html`, renderTechDrillHtml(shell, techDrills[path], drillPage, techDrillPreloads[path]));
      continue;
    }
    if (path === '/about') {
      await emit(`prerender${path}.html`, renderAboutHtml(shell));
      continue;
    }
    if (path === '/data-sources') {
      await emit(`prerender${path}.html`, renderDataSourcesHtml(shell));
      continue;
    }
    const html = portalPageHtml(shell, path, { glossaryNav });
    // 루트만 호스트 키로 — 같은 번들이 game/place 호스트도 서빙하므로 / 는 호스트로 갈린다
    await emit(path === '/' ? `prerender/_hosts/${PORTAL_HOST}.html` : `prerender${path}.html`, html);
  }
}

/**
 * 포털 페이지 한 장(소개·데이터 출처·검색 아키텍처 밖의 일반 페이지) — 쓰기와 분리해 단위 검증한다.
 * @param {string} path PORTAL_PAGES 의 키
 * @param {{ glossaryNav?: string }} [opts] `/tech` 의 분류별 용어집 목록
 */
export function portalPageHtml(shell, path, { glossaryNav = '' } = {}) {
  const meta = PORTAL_PAGES[path];
  const nav = Object.keys(PORTAL_PAGES)
    .map((p) => `<a href="${p}">${escapeHtml(PORTAL_PAGES[p].title.split(' — ')[0])}</a>`)
    .join(' · ');
  return compose(shell, {
    lang: 'ko',
    title: meta.title,
    description: meta.description,
    canonical: portalUrl(path),
    siteName: PORTAL_BRAND,
    image: ogCardUrl(PORTAL_ORIGIN, 'portal'),
    imageAlt: PORTAL_BRAND,
    // Person 전체 노드는 apex 홈 한 곳에만 둔다 — 나머지 페이지는 personRef 의 `@id` 로
    // 이 노드를 가리킨다. 프로필이 바뀌면 고칠 자리가 하나다.
    jsonLd: path === '/' ? [websiteJsonLd(), personJsonLd()] : [],
    body: shellBody(
      `<h1>${escapeHtml(meta.title.split(' — ')[0])}</h1><p>${escapeHtml(meta.description)}</p>` +
        `<nav>${nav}</nav>` +
        // 홈 카드가 서울 관광지를 보이므로 같은 맥락의 지역 페이지로 한 줄 잇는다(바닥글은 place 루트만 가리킨다)
        (path === '/' ? `<p><a href="${regionUrl('ko', '11')}">서울 가볼 만한 곳</a></p>` : '') +
        (path === '/tech' ? `<h2>분류별 용어집</h2>${glossaryNav}` : '') +
        (path === '/spaces' ? '<ul>' + SPACE_EXPERIENCES.map((space) =>
          `<li><a href="${escapeHtml(space.href)}"><h2>${escapeHtml(space.title)}</h2><p>${escapeHtml(space.description)}</p><span>${escapeHtml(space.action)}</span></a></li>`
        ).join('') + '</ul>' : ''),
      // 서브도메인으로 가는 링크는 shellBody 의 바닥글이 모든 페이지에 붙인다
    ),
  });
}

/**
 * 신뢰 문서(소개·데이터 출처)의 compose 메타. 광고 심사·크롤러가 초기 HTML 로 읽는 문서라
 * 다른 포털 페이지처럼 요약 한 줄이 아니라 본문 전체를 싣는다.
 */
function trustPageMeta(path) {
  const meta = PORTAL_PAGES[path];
  return {
    lang: 'ko',
    title: meta.title,
    description: meta.description,
    canonical: portalUrl(path),
    siteName: PORTAL_BRAND,
    image: ogCardUrl(PORTAL_ORIGIN, 'portal'),
    imageAlt: PORTAL_BRAND,
    jsonLd: [],
  };
}

/** About 문단 조각 — 문자열은 글, `{ href, label }` 은 링크. */
function aboutInlineHtml(part) {
  return typeof part === 'string'
    ? escapeHtml(part)
    : `<a href="${escapeHtml(part.href)}">${escapeHtml(part.label)}</a>`;
}

/** `/about` — 절은 페이지와 같은 상수 `ABOUT_SECTIONS` 에서 온다. */
export function renderAboutHtml(shell) {
  const sections = ABOUT_SECTIONS.map((section) => {
    const paragraphs = section.paragraphs.map((parts) => `<p>${parts.map(aboutInlineHtml).join('')}</p>`).join('');
    const items = section.items?.length
      ? `<ul>${section.items
          .map((it) => `<li><a href="${escapeHtml(it.href)}">${escapeHtml(it.label)}</a> — ${escapeHtml(it.desc)}</li>`)
          .join('')}</ul>`
      : '';
    return `<section><h2>${escapeHtml(section.heading)}</h2>${paragraphs}${items}</section>`;
  }).join('');
  return compose(shell, {
    ...trustPageMeta('/about'),
    body: shellBody(`<h1>사이트 소개</h1>${sections}`),
  });
}

/**
 * `/data-sources` — 원천 표 전체와 라이선스 고지. `rows` 는 이스케이프를 시험하려고 인자로 받는다.
 *
 * @param {string} shell
 * @param {{ data: string, source: string, license: string, note: string }[]} [rows]
 */
export function renderDataSourcesHtml(shell, rows = DATA_SOURCES) {
  const meta = PORTAL_PAGES['/data-sources'];
  const body = rows
    .map(
      (r) =>
        `<tr><td>${escapeHtml(r.data)}</td><td>${escapeHtml(r.source)}</td>` +
        `<td>${escapeHtml(r.license)}</td><td>${escapeHtml(r.note)}</td></tr>`,
    )
    .join('');
  const notices = DATA_SOURCE_NOTICES.map(
    (n) =>
      `<li>${escapeHtml(n.text)}` +
      (n.href ? ` <a href="${escapeHtml(n.href)}" rel="noopener noreferrer">${escapeHtml(n.label)}</a>` : '') +
      '</li>',
  ).join('');
  return compose(shell, {
    ...trustPageMeta('/data-sources'),
    body: shellBody(
      `<h1>데이터 출처</h1><p>${escapeHtml(meta.description)}</p>` +
        '<table><thead><tr><th>데이터</th><th>원천</th><th>라이선스</th><th>비고</th></tr></thead>' +
        `<tbody>${body}</tbody></table>` +
        `<h2>라이선스 고지</h2><ul>${notices}</ul>`,
    ),
  });
}

function assertTechDrillGenerated(generated) {
  assertDrill(generated);
  if (typeof generated.sourceHash !== 'string') throw new Error('드릴다운 생성물에 sourceHash 가 없다');
}

/**
 * 드릴다운 페이지의 지연 청크(페이지 · 화면 · 데이터)와 그 CSS 를 미리 받는 태그.
 * 이게 없으면 브라우저는 메인 번들을 받아 실행하고 라우트를 고른 뒤에야 이 청크를 요청한다 — 왕복이 하나 더 줄 선다.
 * 메인 진입 청크와 셸이 이미 부르는 파일은 빼고, 매니페스트의 정적 import 를 따라간다.
 * @param {Record<string, { file: string, src?: string, isEntry?: boolean, imports?: string[], css?: string[] }>} manifest
 * @param {import('../src/pages/tech/drillPages.mjs').DrillPage} page
 * @param {string} shell 빌드된 index.html — 이미 부르는 파일(메인 진입이 미리 받는 공용 청크)은 다시 적지 않는다
 */
export function drillPreloadTags(manifest, page, shell = '') {
  const key = `src/pages/tech/${page.module}.tsx`;
  if (!manifest[key]) throw new Error(`vite 매니페스트에 ${key} 가 없다 — drillPages 의 module 과 파일 이름이 다르다`);
  const js = [];
  const css = new Set();
  const seen = new Set();
  const visit = (k) => {
    const e = manifest[k];
    if (!e || seen.has(k) || e.isEntry) return;
    seen.add(k);
    if (!shell.includes(`/${e.file}`)) js.push(e.file);
    for (const c of e.css ?? []) if (!shell.includes(`/${c}`)) css.add(c);
    for (const i of e.imports ?? []) visit(i);
  };
  visit(key);
  return [
    ...js.map((f) => `<link rel="modulepreload" crossorigin href="/${escapeHtml(f)}">`),
    ...[...css].map((f) => `<link rel="preload" as="style" href="/${escapeHtml(f)}">`),
  ].join('');
}

/**
 * tech 드릴다운(`/tech/search` …) — 화면은 노드를 눌러 펼치는 그림이라 정적 HTML 에는 1단계 단계를 목록으로 둔다.
 * 단계마다 이름 · 적용 상태 · 일반 개념 · 이 서비스의 적용 내용 — 크롤러가 읽는 본문이다.
 * @param {import('../src/pages/tech/drillPages.mjs').DrillPage} page
 * @param {string} [preload] drillPreloadTags 가 만든 태그 — head 끝에 넣는다
 */
export function renderTechDrillHtml(shell, generated, page, preload = '') {
  assertTechDrillGenerated(generated);
  const { root, concepts, diagrams, updated, sourceHash } = generated;
  const meta = PORTAL_PAGES[page.path];
  const canonical = portalUrl(page.path);
  const stage = (id) => {
    const c = concepts[id];
    const status = c.applied?.status;
    return (
      `<li><h3>${escapeHtml(c.name)}${status ? ` <span>(${escapeHtml(STATUS_LABEL[status])})</span>` : ''}</h3>` +
      `<p>${escapeHtml(c.description)}</p>` +
      (c.applied?.summary ? `<p>${escapeHtml(c.applied.summary)}</p>` : '') +
      '</li>'
    );
  };
  const items = diagrams[root].nodes.map((n) => stage(n.id) + (n.lanes ?? []).map(stage).join('')).join('');
  const html = compose(shell, {
    lang: 'ko',
    title: meta.title,
    description: meta.description,
    canonical,
    siteName: PORTAL_BRAND,
    image: ogCardUrl(PORTAL_ORIGIN, 'portal'),
    imageAlt: PORTAL_BRAND,
    jsonLd: [
      techArticleJsonLd(page.path, page.title, updated),
      breadcrumbJsonLd('ko', [
        { name: '홈', url: portalUrl('/') },
        { name: 'IT', url: portalUrl('/tech') },
        { name: page.title, url: canonical },
      ]),
    ],
    body: shellBody(
      `<div data-source-hash="${escapeHtml(sourceHash)}">` +
        `<h1>${escapeHtml(page.title)}</h1><p>${escapeHtml(concepts[root].description)}</p>` +
        `<section aria-label="${escapeHtml(concepts[root].name)}"><h2>${escapeHtml(concepts[root].name)}</h2><ol>${items}</ol></section>` +
        '</div>',
    ),
  });
  return preload ? html.replace('</head>', `${preload}</head>`) : html;
}

// ─── llms.txt (AEO) ─────────────────────────────────────────────────────────

/**
 * 답변형 검색·LLM 이 사이트를 요약할 때 읽는 진입 문서.
 * sitemap 이 "전부"를 담당하고, 여기는 "무엇을 어디서 보면 되는지"만 짧게 적는다.
 */
function gameLlmsTxt(games) {
  const lines = [
    `# ${BRAND}`,
    '',
    `> 설치도 가입도 없이 브라우저에서 바로 실행되는 무료 웹게임 ${games.length}종. 개인이 직접 만들어 운영한다.`,
    '',
    '## 시작점',
    `- [게임 허브 (한국어)](${GAME_ORIGIN}/)`,
    `- [Game hub (English)](${GAME_ORIGIN}/en)`,
    `- [전체 URL 목록](${GAME_ORIGIN}/sitemap.xml)`,
    '',
    '## 장르',
    ...GENRES.filter((genre) => games.some((g) => g.genre === genre)).map(
      (genre) =>
        `- [${genreLabelOf(genre, 'ko')} / ${genreLabelOf(genre, 'en')}](${gameUrl('ko', `/games/genre/${genreSlug(genre)}`)})`,
    ),
    '',
    '## 게임',
  ];
  for (const game of games) {
    const desc = descriptionOf(game, 'ko').replace(/\s+/g, ' ').trim().slice(0, 120);
    lines.push(`- [${titleOf(game, 'ko')}](${gameUrl('ko', `/games/${game.slug}`)}): ${desc}`);
  }
  lines.push('');
  return lines.join('\n');
}

/**
 * @param {Record<string, Array<unknown>>} places
 * @param {Array<Record<string, any>>} [landingPages]
 * @param {{ pages: Array<Record<string, any>>, index?: Record<string, any> | null }} [guidePages]
 */
export function placeLlmsTxt(places, landingPages = [], guidePages = { pages: [] }) {
  // 속성 랜딩은 색인을 연 것만 싣는다(스위치 · 은퇴 · 하한) — sitemap 과 같은 조건
  const landings = landingPages.filter((p) => p.indexed);
  // 편집 페이지는 published 만 — sitemap 과 같은 조건
  const guides = guidePages.pages.filter((p) => p.indexed);
  return [
    `# ${PLACE_BRAND_EN} (${PLACE_BRAND_KO})`,
    '',
    '> 한국관광공사 TourAPI 데이터로 만든 한국 관광지 검색. 지역·테마·현재 위치로 찾고 지도·사진·주소를 함께 본다.',
    '',
    '## 시작점',
    `- [한국어 허브](${PLACE_ORIGIN}/)`,
    `- [English hub](${PLACE_ORIGIN}/en)`,
    `- [시장 가게·품목 찾기](${PLACE_ORIGIN}/markets)`,
    `- [Find market shops & goods](${PLACE_ORIGIN}/en/markets)`,
    `- [전체 URL 목록 (sitemap index)](${PLACE_ORIGIN}/sitemap.xml)`,
    '',
    '## 데이터',
    `- 관광지 상세: 국문 ${(places.ko ?? []).length}건 · 영문 ${(places.en ?? []).length}건`,
    `- 상세 주소 형식: ${PLACE_ORIGIN}/attractions/{id} (영문 ${PLACE_ORIGIN}/en/attractions/{id})`,
    '- 국문과 영문은 TourAPI 가 별도 콘텐츠로 관리해 같은 장소라도 id 가 다르다',
    '- 출처: 한국관광공사 TourAPI (공공데이터)',
    '',
    '## 공개 API',
    `- 검색: ${API_ORIGIN}/api/search/attractions?lang=ko&keyword={검색어}`,
    `- 상세: ${API_ORIGIN}/api/search/attractions/{id}`,
    `- 시장·가게 검색: ${API_ORIGIN}/api/v1/place/markets/search?q={검색어}&lang=ko&page=0&size=20`,
    '',
    ...(landings.length > 0
      ? ['## 속성별 관광지', ...landings.map((p) => `- [${p.heading}](${p.url})`), '']
      : []),
    ...(guides.length > 0
      ? [`## ${GUIDE_INDEX_META.heading}`, ...guides.map((p) => `- [${p.guide.title}](${p.url})`), '']
      : []),
  ].join('\n');
}

function portalLlmsTxt() {
  return [
    `# ${PORTAL_BRAND}`,
    '',
    '> 백엔드 엔지니어 권기덕이 직접 설계·구현하고 운영 중인 서비스 모음. 커머스 MSA 플랫폼을 기반으로 관광 검색, 웹 게임, IT 개념 사전을 함께 서비스한다.',
    '',
    // 색인 대상 호스트는 **빠짐없이** 적는다. 답변형 검색이 사이트를 훑는 진입 문서가
    // 이것 하나라, 여기 없는 호스트는 apex 에서 가는 길이 사이트맵에도 없어(호스트 경계를
    // 넘지 못한다) 발견 경로가 통째로 없다 — blog·deal·rank 가 그 상태였다.
    // resume 는 넣지 않는다 (ADR-0064 — 색인 대상이 아니다).
    '## 서비스',
    `- [한국 관광지 검색](${PLACE_ORIGIN}/): TourAPI 기반 관광지 검색 · 지도 탐색`,
    `- [무료 웹게임](${GAME_ORIGIN}/): 설치 없이 브라우저에서 실행되는 웹게임 아케이드`,
    `- [블로그](${BLOG_ORIGIN}/): 서버·검색·데이터를 직접 만들고 겪은 기록`,
    `- [랭킹 리더보드](${RANK_ORIGIN}/): 지역별 최저가 주유소 등 집계와 등락`,
    `- [혜택 링크 허브](${DEAL_ORIGIN}/): 카테고리별 혜택·제휴 링크 큐레이션`,
    `- [IT 개념 사전](${PORTAL_ORIGIN}/tech): 분야별 IT 개념과 그 관계를 그래프로 살펴보는 사전`,
    ...DRILL_PAGES.map(
      (p) => `- [${p.title}](${PORTAL_ORIGIN}${p.path}): ${p.area} 파이프라인을 단계별로 좁혀 보는 다이어그램 — 단계마다 일반 개념 · 이 서비스의 적용 상태 · 코드`,
    ),
    `- [포트폴리오](${PORTAL_ORIGIN}/portfolio): 검색·전시·커머스·인프라·AI 도메인에서 만든 것들`,
    `- [스토어 데모](${PORTAL_ORIGIN}/shop): MSA 커머스 플랫폼 데모 (검색·추천·주문)`,
    '',
    '## 참고',
    `- 각 서비스 호스트마다 별도 sitemap 과 llms.txt 가 있다`,
    `- [데이터 출처](${PORTAL_ORIGIN}/data-sources): 원천·라이선스 목록`,
    `- [전체 URL 목록](${PORTAL_ORIGIN}/sitemap.xml)`,
    '',
  ].join('\n');
}

/** Host-keyed market discovery shells; query states share these canonical URLs. */
export function placeMarketPages(shell) {
  return LANGS.map((lang) => {
    const meta = marketIndexMeta(lang);
    return {
      path: `prerender/_hosts/${PLACE_HOST}${placePath(lang, '/markets')}.html`,
      html: compose(shell, {
        lang, ...meta, canonical: placeUrl(lang, '/markets'), siteName: placeBrand(lang),
        image: ogCardUrl(PLACE_ORIGIN, 'place'), imageAlt: meta.heading,
        alternates: placeHreflangAlternates('/markets'),
        body: shellBody(`<nav><a href="${placePath(lang)}">${escapeHtml(placeBrand(lang))}</a></nav><h1>${escapeHtml(meta.heading)}</h1><p>${escapeHtml(meta.description)}</p>`, lang),
      }),
    };
  });
}

export function placeMarketSitemapEntries() {
  return LANGS.map((lang) => ({ loc: placeUrl(lang, '/markets'), priority: '0.8', alternates: placeHreflangAlternates('/markets') }));
}
