import { marbleEditorial, drawCopy } from './gameEditorial.mjs';

/**
 * SEO 카피 · 구조화 데이터 SSOT.
 *
 * 런타임 훅(useSeo)과 빌드타임 프리렌더(scripts/prerender-seo.mjs)가 동일한 문자열을
 * 만들어야 크롤러가 본 색인 결과와 SPA 전환 후 탭 타이틀이 어긋나지 않는다.
 * 그래서 순수 JS 로 두고 양쪽에서 import 한다 (빌드 스크립트는 TS 를 로드하지 못함).
 */

/**
 * 라우트마다 개수가 달라지는 head 태그(hreflang·JSON-LD)에 붙는 표시.
 *
 * useSeo 는 이 표시가 붙은 것만 지우고 다시 심는다. 그래서 **미리 심어 둔 쪽도 같은 표시를
 * 달아야 한다** — 안 달면 하이드레이션이 기존 것을 못 찾아 같은 블록을 한 벌 더 붙인다.
 * 프리렌더(prerender-seo.mjs)와 블로그 서버 렌더(BlogMetaRenderer.kt)가 이 값을 쓴다.
 */
export const SEO_MULTI_ATTR = 'data-seo-multi';

export const GAME_ORIGIN = 'https://game.1989v.com';
export const PORTAL_ORIGIN = 'https://1989v.com';
/** 이력서 호스트 (ADR-0064). 색인 대상이 아니다 — robots 로 전면 차단한다. */
export const RESUME_ORIGIN = 'https://resume.1989v.com';
export const BRAND = '1989v 게임';
/** 브랜드는 도메인과 일치시킨다 — place/game/resume 서브도메인이 모두 이 아래다 (ADR-0066) */
export const PORTAL_BRAND = '1989v';

/** 장르 라벨 — gameApi.ts 가 재수출한다 (장르 추가 시 여기만 고친다) */
export const GENRE_LABELS_KO = {
  ARCADE: '아케이드',
  ACTION: '액션',
  PUZZLE: '퍼즐',
  RPG: 'RPG',
  STRATEGY: '전략',
  DEFENSE: '디펜스',
  VERSUS: '대전',
  CASUAL: '캐주얼',
  DECIDER: '순서 정하기',
};

export const GENRE_LABELS_EN = {
  ARCADE: 'Arcade',
  ACTION: 'Action',
  PUZZLE: 'Puzzle',
  RPG: 'RPG',
  STRATEGY: 'Strategy',
  DEFENSE: 'Tower Defense',
  VERSUS: 'Versus',
  CASUAL: 'Casual',
  DECIDER: 'Decider',
};

/** URL 세그먼트로 쓰는 장르 슬러그 ↔ enum */
export function genreSlug(genre) {
  return genre.toLowerCase();
}

export function genreFromSlug(slug) {
  const upper = String(slug || '').toUpperCase();
  return upper in GENRE_LABELS_KO ? upper : null;
}

export function genreLabelOf(genre, lang) {
  const table = lang === 'en' ? GENRE_LABELS_EN : GENRE_LABELS_KO;
  return table[genre] ?? genre;
}

/** meta description 상한 — 검색결과 스니펫이 잘리는 지점 */
const DESC_MAX = 155;

export function clampDescription(text, max = DESC_MAX) {
  const flat = String(text || '')
    .replace(/\s+/g, ' ')
    .trim();
  if (flat.length <= max) return flat;
  const cut = flat.slice(0, max - 1);
  const lastSpace = cut.lastIndexOf(' ');
  return `${(lastSpace > max * 0.6 ? cut.slice(0, lastSpace) : cut).trim()}…`;
}

// ─── URL ────────────────────────────────────────────────────────────────────

/** 게임 영역의 정규 URL. 한국어는 루트, 영문은 /en 프리픽스 (hreflang 쌍) */
export function gamePath(lang, sub = '') {
  return `${({ en: '/en', ja: '/ja', 'zh-CN': '/zh-cn' })[lang] ?? ''}${sub}` || '/';
}

export function gameUrl(lang, sub = '') {
  return `${GAME_ORIGIN}${gamePath(lang, sub)}`;
}

export function gameDetailUrl(lang, slug) {
  return gameUrl(lang, `/games/${slug}`);
}

/** ko/en 상호 참조 + x-default(영문 — 비한국어권 트래픽이 기본) */
export function hreflangAlternates(sub = '') {
  return [
    { hreflang: 'ko', href: gameUrl('ko', sub) },
    { hreflang: 'en', href: gameUrl('en', sub) },
    { hreflang: 'x-default', href: gameUrl('en', sub) },
  ];
}

// ─── 페이지별 카피 ───────────────────────────────────────────────────────────

/** Homepage introduction shared by the live subtitle and initial HTML. */
export function gameHubIntro(lang) {
  return lang === 'en'
    ? 'Play free browser games on 1989v 게임 — no download or sign-up. Choose your genre and start playing.'
    : '1989v 게임은 설치·회원가입 없이 즐기는 무료 웹게임 서비스입니다. 원하는 장르를 골라 바로 플레이하세요.';
}

/** 게임 홈의 첫 화면 문구 — 화면과 초기 HTML 이 같은 문장을 쓴다. 제목은 두 줄이고 끝 낱말(accent)만 강조색으로 그린다 */
export function gameHubHero(lang) {
  return lang === 'en'
    ? {
        eyebrow: 'Web games you can play right away, no install',
        lines: ['No download.', ''],
        accent: 'Play right now!',
        lead: 'Light browser games, ready whenever you are.',
        searchPlaceholder: 'Search games (e.g. puzzle, defense, versus)',
      }
    : {
        eyebrow: '설치 없이 바로 즐기는 웹게임 플랫폼',
        lines: ['다운로드 없이', '지금 바로'],
        accent: '플레이!',
        lead: '가볍게 즐기는 웹게임을 언제든 브라우저에서 만나보세요',
        searchPlaceholder: '게임 검색 (예: 퍼즐, 디펜스, 대전)',
      };
}

/** 게임 홈 제목(h1)을 한 줄로 이은 글 — 초기 HTML 이 쓰고, 화면의 h1 도 공백을 접으면 이것과 같다 */
export function gameHubHeroText(lang) {
  const hero = gameHubHero(lang);
  return [hero.eyebrow, ...hero.lines, hero.accent].filter(Boolean).join(' ');
}

export function hubMeta(lang, gameCount) {
  const count = Number.isInteger(gameCount) && gameCount >= 0 ? gameCount : null;
  const enCount = count === null ? '' : `${count} `;
  const koCount = count === null ? '' : ` ${count}종`;
  return lang === 'en'
    ? {
        title: `Free Online Games — Play Instantly in Your Browser | ${BRAND}`,
        description: clampDescription(
          `Play ${enCount}free browser games on ${BRAND} — no download, no sign-up. Puzzle, action, tower defense, RPG and strategy.`,
        ),
        heading: 'Free Online Games',
      }
    : {
        title: `무료 웹게임 아케이드 — 설치 없이 브라우저에서 바로 | ${BRAND}`,
        description: clampDescription(
          `${BRAND}의 무료 웹게임${koCount}을 설치·회원가입 없이 브라우저에서 바로 즐기세요. 퍼즐·액션·디펜스·RPG·전략 게임을 한곳에서 플레이하세요.`,
        ),
        heading: '무료 웹게임 아케이드',
      };
}

/** 홈페이지 안내 — 실제 화면과 초기 HTML이 같은 문구·링크를 쓴다. */
export function gameHubGuide(lang) {
  const en = lang === 'en';
  return {
    heading: en ? 'Choose a game and start playing' : '웹게임 고르고 시작하기',
    paragraphs: en ? [
      'Browse by genre, narrow the list with tags, or sort by Trending, New and Top Rated. Pick one selects a game from the current list.',
      'Open a game to read its introduction, player mode and mobile support, then press Play. Games run in your browser without installing an app; controls and supported devices vary by game.',
      'You can start playing without an account. Sign in to keep personal play records. You can also rate games. Saved progress and online multiplayer are available only in games that support them.',
    ] : [
      '장르별로 둘러보고 태그로 목록을 좁히거나 인기·신작·평점 순으로 정렬해 보세요. 게임 뽑기 버튼을 누르면 지금 목록에서 게임 하나를 골라 줍니다.',
      '게임을 열어 소개와 플레이 인원, 모바일 지원 여부를 확인한 뒤 플레이 버튼을 누르세요. 앱 설치 없이 브라우저에서 실행되며, 조작법과 지원 기기는 게임마다 다릅니다.',
      '계정 없이 플레이를 시작할 수 있습니다. 로그인하면 개인 플레이 기록을 남길 수 있습니다. 게임을 평가하는 기능도 제공합니다. 진행 저장과 온라인 멀티플레이는 해당 기능을 지원하는 게임에서 이용할 수 있습니다.',
    ],
    // 접힌 안내를 여는 문구 — 무엇이 들어 있는지 이름으로 말한다
    more: en ? 'How to choose · guides by play style' : '게임 고르는 법 · 플레이 방식별 안내',
    genres: Object.keys(GENRE_LABELS_KO).map((genre) => ({
      label: genreLabelOf(genre, lang),
      href: gamePath(lang, `/games/genre/${genreSlug(genre)}`),
    })),
  };
}

/** Public decision-game navigation, shared by initial HTML and React. */
export function gameDiscoveryLinks(lang) {
  const en = lang === 'en';
  return {
    heading: en ? 'Pick names and decide an order with friends' : '친구와 이름 뽑기·순서 정하기',
    links: [
      { href: gamePath(lang, '/draw'), label: en ? 'Random picker & party decision games' : '랜덤레이스 · 내기 게임' },
      { href: gamePath(lang, '/games/marble-race'), label: en ? 'Pinball random picker · Marble Race' : '핀볼 추첨 · 구슬 레이스' },
      { href: gamePath(lang, '/games/genre/decider'), label: en ? 'More decision games' : '순서 정하기 게임 더 보기' },
    ],
  };
}

export function drawMeta(lang) {
  const { title, description, heading } = drawCopy(lang);
  return { title, description: clampDescription(description), heading, canonical: gameUrl(lang, '/draw') };
}

export function genreMeta(lang, genre, games, gameCount = games.length) {
  const label = genreLabelOf(genre, lang);
  const count = Number.isInteger(gameCount) && gameCount >= 0 ? gameCount : null;
  const enCount = count === null ? '' : `${count} `;
  const koCount = count === null ? '' : ` ${count}종`;
  const picks = games
    .slice(0, 3)
    .map((g) => titleOf(g, lang))
    .join(', ');
  return lang === 'en'
    ? {
        title: `Free ${label} Games — Play Online, No Download | ${BRAND}`,
        description: clampDescription(
          `${enCount}free ${label.toLowerCase()} games you can play right in your browser${picks ? ` — including ${picks}` : ''}. No download, no sign-up.`,
        ),
        heading: `${label} Games`,
      }
    : {
        title: `무료 ${label} 게임 모음 — 브라우저에서 바로 플레이 | ${BRAND}`,
        description: clampDescription(
          `설치 없이 즐기는 ${label} 웹게임${koCount}${picks ? `. ${picks} 등을 브라우저에서 바로 플레이하세요` : ''}.`,
        ),
        heading: `${label} 게임`,
      };
}

export function titleOf(game, lang) {
  if (game.slug === 'marine-command') return lang === 'en' ? 'Archer Expedition' : '궁수 키우기: 거점 원정';
  if (game.slug === 'archer-outbreak') return lang === 'en' ? 'Archer Outbreak' : '궁수 키우기: 좀비 개척';
  return lang === 'en' && game.titleEn ? game.titleEn : game.title;
}

export function descriptionOf(game, lang) {
  if (game.slug === 'marble-race') return marbleEditorial(lang).description;
  if (lang === 'en') return game.descriptionEn || game.description || '';
  return game.description || '';
}

export function detailMeta(lang, game) {
  if (game.slug === 'marble-race') {
    const { title, heading, description } = marbleEditorial(lang);
    return { title, heading, description: clampDescription(description) };
  }
  const name = titleOf(game, lang);
  const raw = descriptionOf(game, lang);
  const label = genreLabelOf(game.genre, lang);
  const fallback =
    lang === 'en'
      ? `Play ${name}, a free ${label.toLowerCase()} game, online in your browser — no download required.`
      : `${name} — 설치 없이 브라우저에서 바로 즐기는 무료 ${label} 게임.`;
  return {
    title:
      lang === 'en'
        ? `${name} — Free ${label} Browser Game | ${BRAND}`
        : `${name} — 설치 없이 하는 ${label} 웹게임 | ${BRAND}`,
    description: clampDescription(raw.length >= 50 ? raw : `${raw} ${fallback}`.trim()),
    heading: name,
  };
}

// ─── 구조화 데이터 (schema.org) ──────────────────────────────────────────────

function absoluteAsset(url) {
  if (!url) return null;
  return url.startsWith('http') ? url : `${GAME_ORIGIN}${url}`;
}

/** 소셜 카드 규격 — 전용 OG 이미지는 이 크기로 만든다 */
export const OG_IMAGE_W = 1200;
export const OG_IMAGE_H = 630;

/**
 * 소셜 카드 이미지. SVG 는 대부분의 언퍼러(카카오톡/슬랙/X/페이스북)가 렌더하지 못하므로
 * 래스터만 노출한다.
 *
 * 전용 OG 카드(`/games/thumbs/og/<slug>.png`, 1200×630)가 있으면 그것을 쓴다.
 * 목록용 썸네일은 320×180 이라 큰 카드 최소치(600×315)에 한참 못 미쳐,
 * 그대로 `summary_large_image` 로 내보내면 뭉개진 카드가 나온다.
 */
export function socialImage(game) {
  if (game.ogImageUrl) return absoluteAsset(game.ogImageUrl);
  const url = game.thumbnailUrl || '';
  return /\.(png|jpe?g|webp)$/i.test(url) ? absoluteAsset(url) : null;
}

/** 전용 OG 카드가 아니라 작은 썸네일로 대체된 상태인가 (큰 카드로 내보내면 안 된다) */
export function socialImageIsSmall(game) {
  return !game.ogImageUrl;
}

/**
 * 허브(`/`, `/en`)의 소셜 카드. 게임별 카드와 달리 슬러그가 없어 고정 경로다.
 * 사이트를 통째로 공유하는 순간이 링크가 생기는 자리라, 여기가 비면 텍스트 카드만 나간다.
 */
export const HUB_OG_IMAGE = `${GAME_ORIGIN}/games/thumbs/og/hub.png`;

/**
 * 호스트별 기본 소셜 카드 (`scripts/make-og-cards.mjs` 가 굽는다).
 *
 * 사진이 있는 문서(관광지·표지 있는 글·게임)는 그 사진이 이기고, **없을 때 이 카드가 받는다.**
 * 없으면 텍스트 카드로 나가는데, 링크를 만드는 순간은 대개 메신저 공유라 카드 품질이 곧 유입이다.
 *
 * key 는 `public/og/<key>.png` 와 같아야 한다 — 없는 파일을 og:image 로 선언하면 언퍼러는
 * 그걸 '카드 없음' 이 아니라 **깨진 카드**로 그린다. 목록의 단일 원본은 make-og-cards.mjs 다.
 * 주소는 그 면의 호스트로 만든다 — 한 벌의 번들이 모든 호스트를 서빙하므로 어디서나 열린다.
 */
export function ogCardUrl(origin, key) {
  return `${origin}/og/${key}.png`;
}

/** 이미지 MIME — 확장자에서 읽는다. 고정으로 png 를 적으면 jpg 사진에 거짓말을 하게 된다 */
export function imageMimeType(url) {
  const ext = (String(url || '').split('?')[0].match(/\.([a-z0-9]+)$/i) || [])[1];
  if (!ext) return null;
  const lower = ext.toLowerCase();
  if (lower === 'jpg' || lower === 'jpeg') return 'image/jpeg';
  if (lower === 'png' || lower === 'webp' || lower === 'gif') return `image/${lower}`;
  return null;
}

export function videoGameJsonLd(lang, game) {
  const image = socialImage(game);
  const json = {
    '@context': 'https://schema.org',
    '@type': 'VideoGame',
    name: titleOf(game, lang),
    description: clampDescription(descriptionOf(game, lang), 300),
    url: gameDetailUrl(lang, game.slug),
    inLanguage: lang,
    genre: genreLabelOf(game.genre, lang),
    // 검색 의도 어휘 — 장르 + 태그 + 「웹게임/브라우저 게임」. 참조작 이름은 쓰지 않는다
    keywords: [genreLabelOf(game.genre, lang), ...(game.tags || []), ...(lang === 'en' ? ['browser game', 'web game'] : ['웹게임', '브라우저 게임'])].join(', '),
    gamePlatform: 'Web Browser',
    applicationCategory: 'Game',
    operatingSystem: 'Any',
    ...(game.slug === 'landslide' ? { playMode: ['SinglePlayer', 'MultiPlayer'] } : {}),
    // 개발자 이름이 시드에 따로 있으면 그것을, 없으면 운영자 본인이다
    author: game.developerName && game.developerName !== 'kgd'
      ? { '@type': 'Organization', name: game.developerName }
      : personRef,
    publisher: { '@type': 'Organization', name: BRAND, url: GAME_ORIGIN, founder: personRef },
    offers: { '@type': 'Offer', price: '0', priceCurrency: 'KRW', availability: 'https://schema.org/InStock' },
  };
  if (image) json.image = image;
  if (game.ratingCount > 0) {
    json.aggregateRating = {
      '@type': 'AggregateRating',
      ratingValue: Number(game.ratingAvg).toFixed(1),
      ratingCount: game.ratingCount,
      bestRating: 10,
      worstRating: 1,
    };
  }
  return json;
}

export function breadcrumbJsonLd(lang, trail) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: trail.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: item.name,
      item: item.url,
    })),
  };
}

export function itemListJsonLd(lang, games) {
  return {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    numberOfItems: games.length,
    itemListElement: games.map((game, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      url: gameDetailUrl(lang, game.slug),
      name: titleOf(game, lang),
    })),
  };
}

// ─── 포털(apex) ─────────────────────────────────────────────────────────────

export function portalUrl(path = '/') {
  return `${PORTAL_ORIGIN}${path}`;
}

export function portalTitle(name) {
  return name ? `${name} — ${PORTAL_BRAND}` : `${PORTAL_BRAND} — 만든 서비스들`;
}

// ─── 이력서 호스트 ───────────────────────────────────────────────────────────

/**
 * 탭 제목만 담당한다. 이력서는 검색 노출 대상이 아니므로 description·구조화 데이터를 두지 않는다
 * (ADR-0064) — 게이트로 닫는 문서를 색인시키는 것은 모순이고, 실명·연락처가 검색결과에 남으면
 * 되돌리기 어렵다.
 */
export function resumeTitle(name) {
  return name ? `${name} — Resume 권기덕` : 'Resume — 권기덕';
}

/**
 * 사이트 신원. 구글은 검색결과에 표기할 사이트명을 홈페이지의 WebSite 에서 먼저 읽으므로
 * **호스트 루트마다 자기 이름·자기 url** 로 넣어야 한다. 인자를 비우면 apex 다.
 */
/**
 * 사이트를 만들고 운영하는 사람. **호스트를 가리지 않는 하나의 `@id`** 다.
 *
 * 게임은 `Organization "kgd"`, 블로그는 이름만 있는 `Person`, 관광지는 저자 표시가 아예
 * 없어서 — 검색엔진이 보기에 세 사이트를 **서로 다른 주체**가 만든 것이었다. 같은 `@id` 로
 * 묶어야 한쪽에서 쌓인 신뢰가 나머지에 닿는다 (E-E-A-T).
 *
 * `sameAs` 는 **실재하는 프로필만** 적는다 — 없는 주소를 적으면 대조에 실패해 신호가
 * 도움이 아니라 잡음이 된다. 화면(AboutSection)에 걸려 있는 것과 같은 주소다.
 */
export const PERSON_ID = `${PORTAL_ORIGIN}/#person`;

export function personJsonLd() {
  return {
    '@context': 'https://schema.org',
    '@type': 'Person',
    '@id': PERSON_ID,
    name: '권기덕',
    alternateName: 'kgd',
    url: `${PORTAL_ORIGIN}/portfolio`,
    jobTitle: '백엔드 엔지니어',
    sameAs: [
      'https://github.com/1989v',
      'https://www.linkedin.com/in/gideok-kwon-57531b2a9/',
    ],
  };
}

/**
 * 다른 문서에서 이 사람을 가리키는 참조.
 *
 * `sameAs` 같은 본문은 apex 홈의 전체 노드가 갖고, 여기는 `@id` 와 이름만 둔다 —
 * 소비자는 `@id` 로 두 노드를 합친다. 페이지마다 전체 노드를 복제하면 프로필이 바뀔 때
 * 고칠 자리가 늘어난다.
 */
export const personRef = { '@type': 'Person', '@id': PERSON_ID, name: '권기덕' };

/** 운영자 본인의 블로그 핸들. 등록제 다중 저자라 남의 글을 본인 것으로 묶으면 안 된다 */
export const OWNER_BLOG_HANDLE = 'kgd';

export function websiteJsonLd(site) {
  const { name, url, searchUrlTemplate } = site ?? {
    name: PORTAL_BRAND,
    url: PORTAL_ORIGIN,
    searchUrlTemplate: `${PORTAL_ORIGIN}/search?q={search_term_string}`,
  };
  const json = {
    '@context': 'https://schema.org',
    '@type': 'WebSite',
    name,
    url,
    inLanguage: 'ko',
  };
  if (searchUrlTemplate) {
    json.potentialAction = {
      '@type': 'SearchAction',
      target: { '@type': 'EntryPoint', urlTemplate: searchUrlTemplate },
      'query-input': 'required name=search_term_string',
    };
  }
  return json;
}

/** site 를 넘기지 않으면 게임 허브 소속으로 본다 — place 등 다른 호스트는 반드시 넘긴다 */
export function collectionPageJsonLd(lang, meta, canonical, site = { name: BRAND, url: GAME_ORIGIN }) {
  return {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: meta.title,
    description: meta.description,
    url: canonical,
    inLanguage: lang,
    isPartOf: { '@type': 'WebSite', name: site.name, url: site.url },
  };
}

// ─── place (K-관광) ──────────────────────────────────────────────────────────

export const PLACE_ORIGIN = 'https://place.1989v.com';
export const PLACE_BRAND_KO = 'K-관광';
export const PLACE_BRAND_EN = 'K-Tour';

/** 카테고리 라벨 — PlacePage 의 필터 칩과 같은 문자열을 써야 색인 문구가 화면과 어긋나지 않는다 */
export const PLACE_CATEGORY_KO = {
  nature: '자연', history: '역사', culture: '문화', leisure: '레포츠',
  shopping: '쇼핑', food: '음식', stay: '숙박', etc: '기타',
  festival: '행사', course: '여행코스', market: '전통시장',
};

export const PLACE_CATEGORY_EN = {
  nature: 'Nature', history: 'History', culture: 'Culture', leisure: 'Leisure',
  shopping: 'Shopping', food: 'Food', stay: 'Stay', etc: 'Etc',
  festival: 'Events', course: 'Courses', market: 'Markets',
};

export function placeBrand(lang) {
  return lang === 'en' ? PLACE_BRAND_EN : PLACE_BRAND_KO;
}

export function placeCategoryLabel(category, lang) {
  const table = lang === 'en' ? PLACE_CATEGORY_EN : PLACE_CATEGORY_KO;
  return table[category] ?? (lang === 'en' ? 'Attraction' : '관광지');
}

/** place 호스트에서는 루트가 허브다 (게임과 같은 규칙, ADR-0065) */
export function placePath(lang, sub = '') {
  return `${({ en: '/en', ja: '/ja', 'zh-CN': '/zh-cn' })[lang] ?? ''}${sub}` || '/';
}

export function placeUrl(lang, sub = '') {
  return `${PLACE_ORIGIN}${placePath(lang, sub)}`;
}

/**
 * 관광지 상세 주소. 경로에 attractions 를 넣어 영문 검색 키워드를 URL 에 남긴다.
 * id 는 검색 API 가 해석하는 문서 id — contentId 로는 조회되지 않는다.
 */
export function attractionPath(lang, id) {
  return placePath(lang, `/attractions/${id}`);
}

export function attractionUrl(lang, id) {
  return `${PLACE_ORIGIN}${attractionPath(lang, id)}`;
}

/**
 * 지역 페이지 주소 (ADR-0071 §9). 세그먼트는 **법정동 코드**다 — 시도 2자리(41), 시군구 5자리(41110).
 * 이름 슬러그를 쓰지 않는 이유: 행정구역명은 바뀐다(강원도 → 강원특별자치도, 2026년 실측).
 * 코드는 안정적이고, 검색엔진이 관련성을 읽는 곳은 URL 이 아니라 title/h1 이다.
 */
export function regionPath(lang, code) {
  return placePath(lang, `/regions/${code}`);
}

export function regionUrl(lang, code) {
  return `${PLACE_ORIGIN}${regionPath(lang, code)}`;
}

/** 화면·색인에 쓰는 지역 표시명 — 영문명이 비면 한글명을 그대로 쓴다(없는 번역을 지어내지 않는다) */
export function regionDisplayName(lang, region) {
  return (lang === 'en' && region.nameEn) || region.name;
}

/** Full region introduction shared by the visible body and the capped metadata.
 * @param {number | null} [attractionCount] Unknown counts stay absent, just as in regionMeta.
 */
export function regionIntro(lang, region, attractionCount = null) {
  const name = regionDisplayName(lang, region);
  const isSido = region.level === 'SIDO';
  const count = attractionCount != null && attractionCount > 0 ? attractionCount : null;
  return lang === 'en'
    ? `Visit ${name}, South Korea: ${count ? `${count.toLocaleString('en')} ` : ''}tourist attractions${
        isSido ? ' by district' : ''
      } — nature, history, culture and leisure spots with maps, photos and directions from official tourism data.`
    : `${name} 여행에서 가볼 만한 자연·역사·문화·레포츠 관광지${count ? ` ${count.toLocaleString('ko')}곳을` : '를'} ${
        isSido ? '시·군·구별로 ' : ''
      }모았습니다. 한국관광공사 공식 데이터로 지도·사진과 가는 길을 확인하세요.`;
}

/** Short regional planning guidance, limited to the reviewed province pages. */
const REGION_VISIT_GUIDES = {
  '11': {
    ko: '서울 여행은 궁궐·역사 명소, 박물관·문화 공간, 공원 등 관심 있는 테마부터 골라보세요. 자치구별 목록에서 방문지를 좁힌 뒤 상세 페이지의 운영시간과 가까운 역·정류장을 확인하면 이동 계획을 세우기 좋습니다.',
    en: 'For places to visit in Seoul, start with your interests: palaces and historic sites, museums and cultural spaces, or parks. Browse by district, then check the listed opening hours and nearby stations or bus stops to plan your stops.',
  },
  '50': {
    ko: '제주 가볼 만한 곳은 제주시와 서귀포시 목록으로 나누어 찾아보세요. 자연·역사·문화 등 테마와 위치를 함께 비교하고, 상세 페이지에 제공된 운영시간·휴무·주차 정보를 확인해 방문지를 골라보세요.',
    en: 'Find places to visit on Jeju Island through the Jeju-si and Seogwipo-si lists. Compare nature, history and cultural attractions by location, and check the opening hours, closed days and parking information available on each detail page.',
  },
  '26': {
    ko: '부산 여행은 해안·해수욕장과 역사·문화 공간 등 관심 있는 테마부터 골라보세요. 구·군별 목록에서 위치를 비교하고, 상세 페이지의 가까운 역·정류장과 제공된 방문 정보를 확인하면 동선을 정하기 좋습니다.',
    en: 'For things to do in Busan, explore coastal and beach attractions alongside historic and cultural places. Compare locations by district, then check nearby stations and bus stops and the available visitor information on each detail page.',
  },
};

export function regionVisitGuide(lang, region) {
  if (region.level !== 'SIDO' || !Object.hasOwn(REGION_VISIT_GUIDES, region.code)) return null;
  return REGION_VISIT_GUIDES[region.code][lang === 'en' ? 'en' : 'ko'];
}

/**
 * 지역 페이지 메타 — "제주 가볼 만한 곳"(ko) / "Things to Do in Jeju"(en) 류
 * 지역×의도 키워드가 title 앞머리에 오도록 짠다 (ADR-0071 §9).
 * @param {number | null} [attractionCount] 관광 분류 건수 — 모르면 null (0 과 다르다)
 */
export function regionMeta(lang, region, attractionCount = null) {
  const name = regionDisplayName(lang, region);
  const count = attractionCount != null && attractionCount > 0 ? attractionCount : null;
  if (lang === 'en') {
    return {
      title: `Things to Do in ${name}${count ? ` — ${count.toLocaleString('en')} Attractions & Map` : ' — Attractions & Map'} | ${PLACE_BRAND_EN}`,
      description: clampDescription(regionIntro(lang, region, attractionCount)),
      heading: `Things to do in ${name}`,
      image: ogCardUrl(PLACE_ORIGIN, 'place'),
    };
  }
  return {
    title: `${name} 가볼 만한 곳${count ? ` ${count.toLocaleString('ko')}곳` : ''} — 관광지 지도·여행 명소 | ${PLACE_BRAND_KO}`,
    description: clampDescription(regionIntro(lang, region, attractionCount)),
    heading: `${name} 가볼 만한 곳`,
    image: ogCardUrl(PLACE_ORIGIN, 'place'),
  };
}

/**
 * 관광 성격의 분류 — 목록·주변목록에 올리는 것 (place `Attraction.SIGHT_CATEGORIES` 와 같다).
 *
 * 적재의 절반 이상이 음식·쇼핑이라 **분류를 안 걸면 상점 목록이 된다.** 실제로 상세 페이지
 * 주변목록이 이걸 안 보내서 명동에서 국문·영문 모두 7건 전부 쇼핑이 나왔다 (2026-09-03).
 * 화면마다 각자 배열을 들고 있던 게 원인이라 여기 한 곳에 둔다 — 허브·지역 화면(`placeApi.ts` 가
 * 다시 내보낸다)과 속성 랜딩 선정 스크립트·프리렌더가 같은 배열을 쓴다.
 */
export const SIGHT_CATEGORIES = /** @type {const} */ (['nature', 'history', 'culture', 'leisure']);

/**
 * 속성 랜딩 슬러그 표 — 「부산 중구 주차 가능 관광지」처럼 속성 하나 × 시군구 하나의 주소.
 * 이 표가 유일한 정의다: 선정 스크립트·프리렌더·SPA 프리셋이 모두 여기서 읽는다.
 *
 * - `param`: 검색 API 필터(필터 질의의 `totalElements` 가 랜딩 건수 N 이다 — facet 은 실패 때 null 이라 N 으로 쓰지 않는다)
 * - `facetKey`: 선정 예비 후보를 고르는 facet 건수 키. `pet.PARTIAL`·`ELEVATOR`·`RESTROOM` 은 세지 않는다 — 이름이 센 것과 같아야 한다
 * - `chipId`: 허브 속성 칩 id(`placeAttributes.ts` `ATTRIBUTE_CHIPS`)
 * - `langs`: 영문은 원천에 반려동물·무장애 값이 없어 parking·free 만
 *
 * `barrier-free` 를 「휠체어 대여」라 부르는 이유: 원천 `wheelchair` 칸의 긍정 원문은 대부분 대여·보유
 * 안내라 「휠체어로 이용 가능」(접근성)을 약속하지 않는다. 허브 칩 라벨(「휠체어」)은 그대로 둔다.
 */
export const PLACE_LANDING_ATTRS = Object.freeze([
  { attr: 'parking', param: { key: 'parking', value: 'YES' }, facetKey: 'parking.YES', chipId: 'parking', nameKo: '주차 가능', nameEn: 'Parking', langs: ['ko', 'en'] },
  { attr: 'pet', param: { key: 'pet', value: 'ALLOWED' }, facetKey: 'pet.ALLOWED', chipId: 'petAllowed', nameKo: '반려동물 동반', nameEn: null, langs: ['ko'] },
  { attr: 'barrier-free', param: { key: 'barrierFree', value: 'WHEELCHAIR' }, facetKey: 'barrierFree.WHEELCHAIR', chipId: 'bfWheelchair', nameKo: '휠체어 대여', nameEn: null, langs: ['ko'] },
  { attr: 'free', param: { key: 'admission', value: 'FREE' }, facetKey: 'admission.FREE', chipId: 'admissionFree', nameKo: '입장 무료', nameEn: 'Free admission', langs: ['ko', 'en'] },
]);

/** 랜딩 하나가 성립하는 최소 건수 N — 미만이면 선정하지 않고, 빌드 때 미달이면 noindex 로 남긴다 */
export const PLACE_LANDING_MIN_RESULTS = 10;
/** 언어별 속성당 랜딩 상한 */
export const PLACE_LANDING_MAX_PER_ATTR = 5;
/** 국·영 합산 랜딩 상한 */
export const PLACE_LANDING_MAX_TOTAL = 20;
/** 같은 언어·같은 시군구 랜딩끼리 상위 결과 id 의 Jaccard 상한 — 넘으면 같은 목록이라 하나만 둔다 */
export const PLACE_LANDING_MAX_JACCARD = 0.5;

/** 속성 랜딩 주소 — `/regions/{시군구 5자리}/{attr}`. 지역 페이지 주소 아래에 붙는다 */
export function landingPath(lang, code, attr) {
  return placePath(lang, `/regions/${code}/${attr}`);
}

/**
 * 속성 랜딩 메타 — 프리렌더와 SPA 가 같은 함수를 쓴다.
 * 시도 이름을 앞에 붙이는 이유: 「중구」는 서울·부산·대구·인천·대전·울산에 다 있다.
 * 전체 건수(속성을 뺀 M)는 싣지 않는다 — 속성 필터 질의 응답에 그 값이 없다.
 * @param {{ count?: number | null, asOf?: string | null }} [opts] count 는 필터 질의의 totalElements(모르면 생략 — 문장을 내지 않는다),
 *   asOf 는 표시된 결과의 `modifiedAt` 최댓값(없으면 「원천 갱신 기준」 꼬리를 뺀다)
 * @returns {{ title: string, description: string, heading: string, sentence?: string }}
 */
export function landingMeta(lang, sido, sigungu, attr, opts = {}) {
  const { count = null, asOf = null } = opts;
  const def = PLACE_LANDING_ATTRS.find((a) => a.attr === attr);
  if (!def) throw new Error(`unknown landing attr: ${attr}`);
  const sidoName = regionDisplayName(lang, sido);
  const sigunguName = regionDisplayName(lang, sigungu);
  const hasCount = count != null;
  if (lang === 'en') {
    const attrName = def.nameEn ?? def.nameKo;
    const heading = `${attrName} Attractions in ${sigunguName}, ${sidoName}`;
    const n = hasCount ? count.toLocaleString('en') : null;
    return {
      title: `${heading} — Map & Directions | ${PLACE_BRAND_EN}`,
      description: clampDescription(
        `${attrName} tourist attractions in ${sigunguName}, ${sidoName}, South Korea${n ? ` — ${n} spots` : ''}, with maps, photos and directions from official tourism data.`,
      ),
      heading,
      sentence: hasCount ? `${attrName} attractions in ${sigunguName}, ${sidoName}: ${n}${asOf ? ` — as of source update ${asOf}` : ''}` : undefined,
    };
  }
  const heading = `${sidoName} ${sigunguName} ${def.nameKo} 관광지`;
  const n = hasCount ? count.toLocaleString('ko') : null;
  return {
    title: `${heading} — 지도·가는 길 | ${PLACE_BRAND_KO}`,
    description: clampDescription(
      `${sidoName} ${sigunguName}의 ${def.nameKo} 관광지${n ? ` ${n}곳` : ''}을 모았습니다. 한국관광공사 공식 데이터로 지도·사진과 가는 길을 확인하세요.`,
    ),
    heading,
    sentence: hasCount ? `${sidoName} ${sigunguName}에서 ${def.nameKo} 관광지 ${n}곳${asOf ? ` — 원천 갱신 기준 ${asOf}` : ''}` : undefined,
  };
}

/**
 * 랜딩 문장의 기준일 — 표시된 결과의 원천 수정일(`modifiedAt`, 시간대 없음) 날짜 부분 최댓값, 없으면 null.
 * 시간대 변환을 하지 않는다 — 원천 날짜를 그대로 보인다. 프리렌더와 SPA 가 같은 함수를 쓴다.
 * @param {Array<{ modifiedAt?: string | null }>} [attractions]
 * @returns {string | null}
 */
export function landingAsOf(attractions = []) {
  return (
    attractions
      .map((a) => /^(\d{4}-\d{2}-\d{2})/.exec(String(a.modifiedAt ?? ''))?.[1])
      .filter(Boolean)
      .sort()
      .pop() ?? null
  );
}

// ─── place 편집 페이지 (/guides) ─────────────────────────────────────────────
//
// 원본은 레포의 `src/content/guides/{slug}.md` 이고 국문만 있다. 색인 여부는 원본 머리말 `status` 가 정한다 —
// published 만 색인·sitemap·llms·목록에 오르고, draft 는 noindex 로 나간다(속성 랜딩 스위치와 무관).

/** 검수 전 원본(status: draft) 화면 위의 띠 — 프리렌더와 SPA 가 같은 문구를 쓴다 */
export const GUIDE_DRAFT_BAND = '검수 전 초안';

/** 편집 페이지 주소 — slug 가 없으면 목록 `/guides` */
export function guidePath(slug = '') {
  return placePath('ko', slug ? `/guides/${slug}` : '/guides');
}

export function guideUrl(slug = '') {
  return `${PLACE_ORIGIN}${guidePath(slug)}`;
}

/** @param {{ title: string, description: string }} guide */
export function guideMeta(guide) {
  return {
    title: `${guide.title} | ${PLACE_BRAND_KO}`,
    description: clampDescription(guide.description),
    heading: guide.title,
  };
}

export const GUIDE_INDEX_META = {
  title: `여행 가이드 — 조건으로 고른 관광지 | ${PLACE_BRAND_KO}`,
  description: clampDescription('요금·휴무·주차·반려동물 조건으로 관광지를 골라 비교한 글 모음. 한국관광공사 공식 데이터 기준.'),
  heading: '여행 가이드',
};

/**
 * 카드 영역 기준일 문구. 카드 값은 그리는 시점의 색인값이라 글의 검수일(`reviewedAt`)과 다를 수 있다 —
 * 프리렌더는 빌드 날짜, SPA 는 조회 날짜(둘 다 KST)를 넣는다.
 */
export function guideCardAsOf(date) {
  return `색인 기준 ${date}`;
}

/** KST 날짜 `YYYY-MM-DD` */
export function kstDate(now = new Date()) {
  return new Date(now.getTime() + 9 * 3_600_000).toISOString().slice(0, 10);
}

/**
 * 편집 페이지 관광지 카드 — 이름·주소·요금·휴무·주차·반려동물. 프리렌더(escapeHtml)와 SPA(React 텍스트)가
 * 같은 함수의 평문을 그린다. 값이 없으면 「정보 없음」 — 「불가」로 바꾸지 않는다(모름 ≠ 없음).
 * 문구는 상세 방문 요약(`placeAttributes.ts` visitSummary)의 주차·반려 표기를 따른다.
 * @param {Record<string, any>} a  `GET /api/search/attractions/{id}` 응답
 * @returns {{ id: string, name: string, address: string, rows: Array<{ label: string, value: string }> }}
 */
export function guideCard(a) {
  const na = '정보 없음';
  // 원문(「가능 (22대)」)이 있으면 원문, 없으면 해석값 — 둘을 이으면 「주차 가능 · 가능」처럼 겹친다
  const parking = sourceText(a.parking) || (a.attrParking === 'YES' ? '주차 가능' : a.attrParking === 'NO' ? '주차 불가' : '');
  const pet =
    a.petPolicy === 'ALLOWED' ? '반려동물 동반 가능'
      : a.petPolicy === 'PARTIAL' ? '반려동물 일부 구역 동반 가능'
        : sourceText(a.petAcmpyType);
  // feeText 는 색인이 정규화한 평문이라 sourceText 를 다시 걸지 않는다(디코드된 「<어린이>」가 태그로 지워진다)
  const fee = a.feeText != null ? a.feeText : sourceText(a.useFee);
  return {
    id: String(a.id),
    name: sourceText(a.title) || `#${a.id}`,
    address: sourceText(a.address),
    rows: [
      { label: '요금', value: fee || na },
      { label: '휴무', value: sourceText(a.restDate) || na },
      { label: '주차', value: parking || na },
      { label: '반려동물', value: pet || na },
    ],
  };
}

/** TouristDestination + 대표 관광지 ItemList — 지역 페이지의 구조화 데이터 (ADR-0071 §9) */
export function touristDestinationJsonLd(lang, region, attractions = []) {
  const name = regionDisplayName(lang, region);
  const json = {
    '@context': 'https://schema.org',
    '@type': 'TouristDestination',
    name,
    url: regionUrl(lang, region.code),
    inLanguage: lang,
    address: { '@type': 'PostalAddress', addressRegion: name, addressCountry: 'KR' },
    isPartOf: { '@type': 'WebSite', name: placeBrand(lang), url: PLACE_ORIGIN },
  };
  if (region.latitude != null && region.longitude != null) {
    json.geo = { '@type': 'GeoCoordinates', latitude: region.latitude, longitude: region.longitude };
  }
  if (attractions.length > 0) {
    json.includesAttraction = attractions.slice(0, 10).map((a) => ({
      '@type': 'TouristAttraction',
      name: a.title,
      url: attractionUrl(lang, a.id),
    }));
  }
  return json;
}

/**
 * place 허브·목록의 ItemList — 게임의 itemListJsonLd 는 slug/장르 등 게임 필드에 묶여 있어
 * 쓰지 못한다. 이름이 있는 문서만 싣는다 (id 뿐인 항목은 리치 결과에 도움이 안 된다).
 */
export function placeItemListJsonLd(lang, attractions) {
  const named = attractions.filter((a) => a.title);
  return {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    numberOfItems: named.length,
    itemListElement: named.map((a, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      url: attractionUrl(lang, a.id),
      name: a.title,
    })),
  };
}

export const PLACE_HUB_LANGS = ['ko', 'en', 'ja', 'zh-CN'];

export function placeHreflangAlternates(sub = '') {
  if (!sub) return [...PLACE_HUB_LANGS.map(lang => ({ hreflang: lang, href: placeUrl(lang) })), { hreflang: 'x-default', href: placeUrl('en') }];
  return [
    { hreflang: 'ko', href: placeUrl('ko', sub) },
    { hreflang: 'en', href: placeUrl('en', sub) },
    { hreflang: 'x-default', href: placeUrl('en', sub) },
  ];
}

/**
 * 관광지 상세의 hreflang — 국문 문서와 영문 문서가 **언어 대체 짝**(색인 `alternateId`)일 때만 부른다.
 * TourAPI 국·영은 id 가 다른 별개 문서라 짝은 search 재색인이 판정해 싣고, 짝 스위치
 * (`search.alternate-pairs.enabled`, 기본 꺼짐)가 꺼져 있으면 `alternateId` 가 늘 비어 여기까지 오지 않는다.
 * 어느 쪽이 국문인지는 요청 경로가 아니라 문서 언어(docLang)로 정한다. 순서·x-default 는 허브와 같다.
 * 서버 렌더(`AttractionPageRenderer`)와 같은지는 `AttractionHreflangParityTest` 가 골든으로 본다.
 */
export function attractionHreflangAlternates(docLang, id, alternateId) {
  const koId = docLang === 'en' ? alternateId : id;
  const enId = docLang === 'en' ? id : alternateId;
  return [
    { hreflang: 'ko', href: attractionUrl('ko', koId) },
    { hreflang: 'en', href: attractionUrl('en', enId) },
    { hreflang: 'x-default', href: attractionUrl('en', enId) },
  ];
}

/**
 * 최근 갱신 피드(RSS) — 허브·상세 `<head>` 의 `<link rel="alternate" type="application/rss+xml">` 한 줄.
 * 피드 본문은 search 가 요청 때 만든다(`AttractionFeedRenderer`, nginx `location = /feed.xml`·`/en/feed.xml`).
 * 서버 렌더도 같은 제목·주소를 낸다 — 이 값을 고치면 `AttractionFeedRenderer.feedTitle`·`feedPath` 도 고친다.
 * @param {'ko' | 'en'} lang
 * @returns {{ title: string, href: string }}
 */
export function placeFeed(lang) {
  return lang === 'en'
    ? { title: `${PLACE_BRAND_EN} — Recently Updated Attractions`, href: placeUrl('en', '/feed.xml') }
    : { title: `${PLACE_BRAND_KO} — 최근 바뀐 관광지`, href: placeUrl('ko', '/feed.xml') };
}

/** Homepage body copy; kept separate from the search snippet's 155-character cap. */
export function placeHubIntro(lang) {
  return lang === 'en'
    ? 'Find places to visit in South Korea by region and theme. Compare attraction photos, addresses, maps and available opening hours and visitor information, then check nearby stations and bus stops on each detail page.'
    : '한국 관광지 탐색에서 지역과 테마별로 가볼 만한 곳을 찾아보세요. 관광지 사진·주소·지도와 제공된 운영시간·방문 정보를 비교하고, 상세 페이지에서 가까운 역과 정류장을 확인할 수 있습니다.';
}

export function placeHubMeta(lang) {
  if (lang === 'ja' || lang === 'zh-CN') return {
    title: lang === 'ja' ? '韓国の観光スポット検索 — 地域・3Dガイド・旅程 | K-Travel' : '韩国旅游景点搜索 — 地区、3D导览与行程 | K-Travel',
    heading: lang === 'ja' ? '韓国の観光スポット' : '韩国旅游景点',
    description: lang === 'ja' ? '韓国の主要182スポットを日本語で検索。地域から探し、3Dガイドで周辺を確認して旅程を組み立てられます。さらに多くの旅行先は英語のカタログで検索できます。' : '用简体中文查找韩国182个主要景点，按地区筛选，查看3D导览并规划行程。更多旅行目的地可在英语目录中搜索。',
    image: ogCardUrl(PLACE_ORIGIN, 'place'),
  };
  return lang === 'en'
    ? {
        title: `Things to Do in Korea — Attractions by Region & Map | ${PLACE_BRAND_EN}`,
        description: clampDescription(
          'Find things to do across South Korea — search tourist attractions by region, theme, or your current location. Official Korea Tourism Organization data with maps, photos and addresses.',
        ),
        heading: 'Explore Korea',
        image: ogCardUrl(PLACE_ORIGIN, 'place'),
      }
    : {
        title: `한국 관광지 검색 — 지역별 가볼 만한 곳·여행지 지도 | ${PLACE_BRAND_KO}`,
        description: clampDescription(
          '전국 가볼 만한 곳을 지역·테마·내 주변으로 검색합니다. 한국관광공사 공식 데이터로 주소·지도·사진과 가는 길을 함께 확인하세요.',
        ),
        heading: '한국 관광지 탐색',
        image: ogCardUrl(PLACE_ORIGIN, 'place'),
      };
}

/**
 * 관광지 상세 메타 — 고유명사 검색("경복궁", "Gyeongbokgung")의 착지점이므로
 * 이름 뒤에 의도 키워드(관광 정보·가는 길·주변 / Visit·Things to Do Nearby)를 붙인다.
 * titleLocal(원어 병기명)은 제목에 다시 합치지 않는다 — 구조화 데이터의 alternateName 이 담당.
 */
export function attractionMeta(lang, attraction) {
  const name = attraction.title;
  const where = attraction.address || '';
  // 원천 개요는 평문이 아니다 — `<br />`·`&rsquo;` 가 섞여 온다. 스니펫에 그대로 실리면
  // 검색결과에 태그가 글자로 보인다.
  const overview = sourceText(attraction.overview);
  const { title, fallback } = attractionMetaCopy(lang, attraction, name, where);
  return {
    title,
    description: clampDescription(overview.length >= 60 ? overview : fallback),
    heading: name,
  };
}

/**
 * 유형별 제목과 개요가 짧을 때의 설명. 행사·숙박·여행코스는 검색 의도가 관광지와 달라(일정·장소 / 입실·위치 /
 * 코스 순서) 제목의 의도 키워드를 유형에 맞춘다. 유형은 원천 유형 코드로 고른다(구조화 데이터와 같은 축).
 * 서버 렌더(search `AttractionPageRenderer.attractionMeta`)가 같은 문자열을 만든다 — 골든 픽스처로 대조한다.
 */
function attractionMetaCopy(lang, attraction, name, where) {
  const displayName = attractionRegionalName(lang, attraction, name);
  const type = attraction.contentTypeId;
  const en = lang === 'en';
  if (PLACE_EVENT_TYPES.includes(type)) {
    return en
      ? {
          title: `${displayName} — Dates, Venue & Things to Do Nearby | ${PLACE_BRAND_EN}`,
          fallback: `${name} is a festival or event${where ? ` at ${where}` : ' in South Korea'}. See the dates, venue, map and things to do nearby.`,
        }
      : {
          title: `${displayName} 행사 정보 — 일정 · 장소 · 주변 가볼 만한 곳 | ${PLACE_BRAND_KO}`,
          fallback: `${name}${where ? ` — ${where}` : ''}에서 열리는 축제·행사입니다. 일정·장소와 지도, 주변 가볼 만한 곳을 함께 확인하세요.`,
        };
  }
  if (PLACE_STAY_TYPES.includes(type)) {
    return en
      ? {
          title: `${displayName} — Stay Info, Check-in & Things to Do Nearby | ${PLACE_BRAND_EN}`,
          fallback: `${name} is a place to stay${where ? ` at ${where}` : ' in South Korea'}. See check-in times, the map and things to do nearby.`,
        }
      : {
          title: `${displayName} 숙박 정보 — 입실·퇴실 · 주변 가볼 만한 곳 | ${PLACE_BRAND_KO}`,
          fallback: `${name}${where ? ` — ${where}` : ''}에 있는 숙소입니다. 입실·퇴실 시간과 지도, 주변 가볼 만한 곳을 함께 확인하세요.`,
        };
  }
  if (PLACE_COURSE_TYPES.includes(type)) {
    // 원천 코스 이름은 「… 코스」로 끝나는 것이 많다 — 그때 「여행코스」를 또 붙이면 「… 코스 여행코스」가 된다
    const course = name.trimEnd().endsWith('코스') ? name : `${name} 여행코스`;
    return en
      ? {
          title: `${displayName} — Travel Course, Stops & Time Needed | ${PLACE_BRAND_EN}`,
          fallback: `${name} is a travel course in South Korea. See the stops in order, total distance and time needed.`,
        }
      : {
          title: `${attractionRegionalName(lang, attraction, course)} — 코스 구성 · 거리 · 소요 시간 | ${PLACE_BRAND_KO}`,
          fallback: `${course}입니다. 코스를 이루는 관광지를 순서대로 보고 총 거리와 소요 시간을 확인하세요.`,
        };
  }
  const label = placeCategoryLabel(attraction.category, lang);
  return en
    ? {
        title: `Visit ${displayName} — Map, Photos & Things to Do Nearby | ${PLACE_BRAND_EN}`,
        fallback: `${name} is a ${label.toLowerCase()} attraction${where ? ` at ${where}` : ' in South Korea'}. See the map, photos, directions and things to do nearby.`,
      }
    : {
        title: `${displayName} 관광 정보 — 가는 길 · 주변 가볼 만한 곳 | ${PLACE_BRAND_KO}`,
        fallback: `${name}${where ? ` — ${where}` : ''}에 있는 ${label} 관광지입니다. 주소·지도·사진과 가는 길, 주변 가볼 만한 곳을 함께 확인하세요.`,
      };
}

/** Verified region fields only; do not infer translations from a street address.
 * Keep the source place name (including JSON-LD/H1) intact and qualify the title.
 * AttractionPageRenderer uses the same algorithm, checked by golden fixtures.
 */
function attractionRegionalName(lang, attraction, name) {
  const normalize = (value) => value.toLowerCase().replace(/\s+/gu, '');
  const parts = [];
  let seen = normalize(name);
  for (const raw of [attraction.sidoName, attraction.region?.sigunguName]) {
    const region = sourceText(raw).trim();
    if (!region || (lang === 'en' && /[가-힣]/u.test(region))) continue;
    const key = normalize(region);
    if (seen.includes(key)) continue;
    parts.push(region);
    seen += key;
  }
  return parts.length ? `${name} (${parts.join(lang === 'en' ? ', ' : ' ')})` : name;
}

/** 원천(TourAPI) 사진 호스트의 http 주소 앞부분 */
const TONG_HTTP = 'http://tong.visitkorea.or.kr/';

/**
 * 원천 사진 주소 → 표시용. 문자열이 `http://tong.visitkorea.or.kr/` 로 **시작할 때만** `https:` 로 바꾼다 —
 * 원천이 http 로 준 사진을 https 페이지에 그리면 브라우저가 혼합 콘텐츠로 경고한다.
 * 원천 값은 덮지 않고 표시 시점에만 바꾼다. 다른 호스트·null·빈 값은 그대로다.
 * HTML 문자열에 넣을 때는 이 뒤에 escape 를 거친다. search `AttractionSeoText.secureImageUrl` 이 같은 규칙이고
 * `SecureImageParityTest` 가 이 함수의 출력과 비교한다.
 *
 * @template {string | null | undefined} T
 * @param {T} url
 * @returns {T}
 */
export function secureImageUrl(url) {
  if (typeof url === 'string' && url.startsWith(TONG_HTTP)) {
    return /** @type {T} */ (`https:${url.slice('http:'.length)}`);
  }
  return url;
}

/** 원천 관광 유형 — 상세가 유형별 본문·구조화 데이터를 고르는 축. 국문·영문 코드 체계가 다르다. */
export const PLACE_EVENT_TYPES = ['15', '85'];

export const TODAY_EVENTS_META = {
  heading: '오늘 뭐하지?',
  title: '오늘 뭐하지? | 오늘 진행 중인 축제·공연·전시 | 1989v 랭킹',
  description: '오늘 진행 중인 전국 행사를 지역과 종류별로 찾아보세요. 축제, 공연, 전시회, 박람회, 스포츠경기 일정과 행사 상세를 확인할 수 있습니다.',
};
export const PLACE_STAY_TYPES = ['32', '80'];
export const PLACE_COURSE_TYPES = ['25'];

/**
 * 관광지 상세의 주 구조화 데이터 — 유형에 따라 행사 `Event` · 숙박 `LodgingBusiness` ·
 * 여행코스 `TouristTrip`, 나머지는 `TouristAttraction`. 서버 렌더(search `AttractionPageRenderer`)가
 * 같은 규칙으로 같은 필드를 만들고 `AttractionJsonLdParityTest` 가 이 함수의 출력과 비교한다.
 */
export function attractionJsonLd(lang, attraction) {
  const type = attraction.contentTypeId;
  if (PLACE_EVENT_TYPES.includes(type)) return eventJsonLd(lang, attraction);
  if (PLACE_STAY_TYPES.includes(type)) return lodgingJsonLd(lang, attraction);
  if (PLACE_COURSE_TYPES.includes(type)) return touristTripJsonLd(lang, attraction);
  return touristAttractionJsonLd(lang, attraction);
}

/** 유형과 무관하게 같은 앞부분 — 이름 · 설명 · 주소(URL) · 언어 · 사이트 · 원어 병기명 · 대표 사진 */
function placeJsonLdBase(lang, attraction, type) {
  const json = {
    '@context': 'https://schema.org',
    '@type': type,
    name: attraction.title,
    description: clampDescription(sourceText(attraction.overview) || attractionMeta(lang, attraction).description, 300),
    url: attractionUrl(lang, attraction.id),
    inLanguage: lang,
    isPartOf: { '@type': 'WebSite', name: placeBrand(lang), url: PLACE_ORIGIN },
  };
  // 원어 병기명(예: en "Dosan Park" 의 "도산공원") — 화면에는 별도 요소로 그리고,
  // 검색엔진에는 alternateName 으로 알린다. name 에 괄호로 다시 합치지 않는다.
  const local = (attraction.titleLocal || '').trim();
  if (local && local !== attraction.title) json.alternateName = local;
  if (attraction.imageUrl) json.image = secureImageUrl(attraction.imageUrl);
  return json;
}

function placePostalAddress(attraction) {
  return { '@type': 'PostalAddress', streetAddress: attraction.address, addressCountry: 'KR' };
}

function placeGeo(attraction) {
  return { '@type': 'GeoCoordinates', latitude: attraction.latitude, longitude: attraction.longitude };
}

/** 전화 · 주소 · 좌표 — 관광지와 숙박이 같은 필드를 싣는다 */
function addContactAndPlace(json, attraction) {
  if (attraction.tel) json.telephone = attraction.tel;
  if (attraction.address) json.address = placePostalAddress(attraction);
  if (attraction.latitude && attraction.longitude) json.geo = placeGeo(attraction);
}

/** TourAPI 소개 원문(introRaw, JSON 객체 문자열)의 한 키 → 평문. 없거나 깨졌으면 빈 문자열. */
export function placeIntroText(introRaw, key) {
  if (!introRaw) return '';
  let parsed;
  try {
    parsed = JSON.parse(introRaw);
  } catch {
    return '';
  }
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return '';
  const value = parsed[key];
  return value == null || typeof value === 'object' ? '' : sourceText(String(value));
}

/**
 * 행사 — 유효 기간(양 끝 포함, `YYYY-MM-DD`)과 장소. 날짜를 모르는 행사(UNKNOWN)는 기간을 싣지 않는다.
 * 장소 이름은 원문 「행사 장소」(`eventplace`), 없으면 행사 이름. 오늘에 따라 바뀌는 값은 싣지 않는다.
 */
export function eventJsonLd(lang, attraction) {
  const json = placeJsonLdBase(lang, attraction, 'Event');
  if (attraction.eventStart && attraction.eventEnd) {
    json.startDate = attraction.eventStart;
    json.endDate = attraction.eventEnd;
  }
  const location = { '@type': 'Place', name: placeIntroText(attraction.introRaw, 'eventplace') || attraction.title };
  if (attraction.address) location.address = placePostalAddress(attraction);
  if (attraction.latitude && attraction.longitude) location.geo = placeGeo(attraction);
  json.location = location;
  return json;
}

/** 숙박 — 예약 URL·예약 안내는 싣지 않는다(제휴 승인 전 예약 경로를 내지 않는다). */
export function lodgingJsonLd(lang, attraction) {
  const json = placeJsonLdBase(lang, attraction, 'LodgingBusiness');
  addContactAndPlace(json, attraction);
  return json;
}

/** 여행코스 — 구성 지점을 원천 순서 그대로 itinerary 로. 같은 언어 관광지로 이어진 지점만 주소를 갖는다. */
export function touristTripJsonLd(lang, attraction) {
  const json = placeJsonLdBase(lang, attraction, 'TouristTrip');
  const stops = attraction.courseStops ?? [];
  if (stops.length > 0) {
    json.itinerary = {
      '@type': 'ItemList',
      numberOfItems: stops.length,
      itemListElement: stops.map((stop, i) => ({
        '@type': 'ListItem',
        position: i + 1,
        item: {
          '@type': 'TouristAttraction',
          name: stop.name,
          ...(stop.attractionId != null ? { url: attractionUrl(lang, String(stop.attractionId)) } : {}),
        },
      })),
    };
  }
  return json;
}

export function touristAttractionJsonLd(lang, attraction) {
  const json = placeJsonLdBase(lang, attraction, 'TouristAttraction');
  if (attraction.imageUrl) json.image = attractionImageObject(attraction);
  addContactAndPlace(json, attraction);
  const area = attractionContainedInPlace(attraction);
  if (area) json.containedInPlace = area;
  // 원문에서 해석된 방문 속성만 싣는다 — 모르는 값을 「무료 아님」「매일 연다」로 바꾸지 않는다.
  // 서버 렌더(search AttractionPageRenderer)가 같은 규칙으로 같은 필드를 만든다.
  const openDays = attractionOpenDays(attraction);
  if (openDays) {
    // 시각은 해석하지 않는다(복잡한 영업시간은 범위 밖) — 여는 요일만 알린다
    json.openingHoursSpecification = {
      '@type': 'OpeningHoursSpecification',
      dayOfWeek: openDays.map((day) => `https://schema.org/${day}`),
    };
  }
  if (attraction.attrAdmission === 'FREE') json.isAccessibleForFree = true;
  else if (attraction.attrAdmission === 'PAID') json.isAccessibleForFree = false;
  return json;
}

/**
 * 공공누리 유형(원천 `copyrightDivCd`) → 이용 조건 페이지. 사진을 쓰는 조건이 출처표시(제1유형)·
 * 출처표시+변경금지(제3유형)인 것만 싣는다 — 상업 이용 금지(제2·4유형)나 모르는 값에 주소를 달면
 * 쓸 수 없는 조건을 쓸 수 있다고 알리게 된다.
 */
const KOGL_LICENSE = {
  Type1: 'https://www.kogl.or.kr/info/licenseType1.do',
  Type3: 'https://www.kogl.or.kr/info/licenseType3.do',
};

/** 대표 사진 → ImageObject. 원천 값은 허용 목록의 키로만 쓰고 URL 로 흘려보내지 않는다. */
function attractionImageObject(attraction) {
  const image = { '@type': 'ImageObject', contentUrl: secureImageUrl(attraction.imageUrl) };
  const license = Object.hasOwn(KOGL_LICENSE, attraction.copyrightDivCd ?? '') ? KOGL_LICENSE[attraction.copyrightDivCd] : null;
  if (license) image.license = license;
  image.creditText = '한국관광공사';
  return image;
}

/** 시군구 이름(지역 안 위치에 실려 온다) — 원문이라 정규화한다. 모르면 빈 문자열. */
function attractionSigunguName(attraction) {
  return sourceText(attraction.region?.sigunguName);
}

/** 소속 지역 — 시군구 › 시도, 이름만. 아는 단계만 싣고 하나도 모르면 null. */
function attractionContainedInPlace(attraction) {
  const sido = attraction.sidoName ? { '@type': 'AdministrativeArea', name: attraction.sidoName } : null;
  const sigungu = attractionSigunguName(attraction);
  if (!sigungu) return sido;
  return { '@type': 'AdministrativeArea', name: sigungu, ...(sido ? { containedInPlace: sido } : {}) };
}

/** 색인 요일 코드(MON…SUN) → schema.org 요일 이름. 순서가 곧 출력 순서다. */
const SCHEMA_WEEKDAYS = [
  ['MON', 'Monday'], ['TUE', 'Tuesday'], ['WED', 'Wednesday'], ['THU', 'Thursday'],
  ['FRI', 'Friday'], ['SAT', 'Saturday'], ['SUN', 'Sunday'],
];

/**
 * 정기휴무 상태(`closureState`·`closedWeekdays`, 색인 표기) → 여는 요일. 모르면 null.
 * `NO_WEEKLY` 는 명절·공휴일만 쉬는 곳이라 요일로는 매일 연다. 휴무 요일이 없는 `WEEKLY` 는
 * 색인 규칙상 모르는 값이다.
 */
function attractionOpenDays(attraction) {
  const state = attraction.closureState;
  if (state === 'ALWAYS_OPEN' || state === 'NO_WEEKLY') return SCHEMA_WEEKDAYS.map(([, name]) => name);
  if (state !== 'WEEKLY') return null;
  const closed = new Set(
    (attraction.closedWeekdays ?? []).filter((code) => SCHEMA_WEEKDAYS.some(([c]) => c === code)),
  );
  if (closed.size === 0) return null;
  const open = SCHEMA_WEEKDAYS.filter(([code]) => !closed.has(code)).map(([, name]) => name);
  return open.length ? open : null;
}

/**
 * 관광지 상세 breadcrumb — 허브 › 시도 › 시군구 › 관광지. 화면(AttractionPage)과 서버 렌더가 같은
 * 칸을 심어야 한다: 하이드레이션이 서버가 심은 것을 갈아끼우므로, 어긋나면 렌더 전후로
 * 지역 단계가 생겼다 사라진다. 시도는 색인이 들고 있는 이름(`sidoName`)을 쓴다 (ADR-0095).
 * 시군구는 시도 단계가 있고 시도·시군구 코드와 이름을 모두 알 때만 — 지역 페이지 주소가 두 코드를 잇는다.
 */
export function attractionBreadcrumbJsonLd(lang, attraction) {
  const sido = attraction.sidoName ? { code: attraction.sidoCode ?? '', name: attraction.sidoName } : null;
  const sigunguCode = attraction.region?.ldongSignguCd?.trim();
  const sigunguName = attractionSigunguName(attraction);
  const sigungu =
    sido && sido.code.trim() && sigunguCode && sigunguName ? { name: sigunguName, code: sido.code.trim() + sigunguCode } : null;
  return breadcrumbJsonLd(lang, [
    { name: lang === 'en' ? 'Explore Korea' : '한국 관광지 탐색', url: placeUrl(lang) },
    ...(sido ? [{ name: regionDisplayName(lang, sido), url: regionUrl(lang, sido.code) }] : []),
    ...(sigungu ? [{ name: sigungu.name, url: regionUrl(lang, sigungu.code) }] : []),
    { name: attraction.title, url: attractionUrl(lang, attraction.id) },
  ]);
}

/**
 * 원천 출처(`source`) → 표시명. 표에 없는 값과 null 은 null — TourAPI 로 짐작하지 않는다.
 * 방문 요약의 확인 상태와 바닥 출처 줄이 쓴다.
 */
const ATTRACTION_SOURCE_NAMES = {
  TOURAPI: { ko: '한국관광공사 TourAPI', en: 'Korea Tourism Organization TourAPI' },
  GOCAMPING: { ko: '한국관광공사 고캠핑', en: 'Korea Tourism Organization GoCamping' },
};

/**
 * @param {string | null | undefined} source
 * @param {'ko' | 'en'} lang
 * @returns {string | null}
 */
export function attractionSourceName(source, lang) {
  const names = Object.hasOwn(ATTRACTION_SOURCE_NAMES, source ?? '') ? ATTRACTION_SOURCE_NAMES[source] : null;
  return names ? names[lang === 'en' ? 'en' : 'ko'] : null;
}

/** 일반 전화번호 — 국가번호(+82)가 붙으면 앞자리 0 이 빠질 수 있다. */
const PHONE_NUMBER = /(?:\+82[- ]?0?|0)\d{1,3}[- ]?\d{3,4}[- ]?\d{4}/;
/** 대표번호(1330 · 1588-1234) — 일반 번호가 없을 때만 본다. `\b` 는 ASCII 기준이라 한글 바로 뒤도 경계다. */
const PHONE_REPRESENTATIVE = /\b1\d{3}(?:-\d{4})?\b/;

/**
 * 관광지 문의 원문 → 행동 줄의 전화 항목. 원문(`sourceText` 를 거친 평문)은 그대로 보이는 글로 두고,
 * 처음 나오는 번호 **하나만** `tel:` 링크로 만든다(숫자와 `+` 만 남긴다). 번호가 없으면 `href` 가 null 이고,
 * 원문이 비면 항목 자체가 없다(null). search `AttractionSeoText.attractionPhone` 이 같은 규칙이고
 * `PhoneParityTest` 가 이 함수의 출력과 비교한다.
 *
 * @param {string | null | undefined} raw
 * @returns {{ text: string, href: string | null } | null}
 */
export function attractionPhone(raw) {
  const text = sourceText(raw);
  if (!text) return null;
  const number = (text.match(PHONE_NUMBER) ?? text.match(PHONE_REPRESENTATIVE))?.[0];
  return { text, href: number ? `tel:${number.replace(/[^\d+]/g, '')}` : null };
}

/* ─── 개요 본문 정리 ────────────────────────────────────────────────────────
 * 원천(TourAPI)의 `overview` 는 **평문이 아니다.** 표본 720건에서 실제로 관측된 것:
 *   `<br />` 24 · `<br>` 3 · `<em>`/`<b>`/`<strong>`/`<div class=…>` 소수
 *   `&rsquo;` 32 · `&ldquo;`/`&rdquo;` 각 10 · `&nbsp;` 8 · `&ndash;` 5 · `&lt;`/`&gt;`/`&amp;` …
 * 국문은 대신 `\n` 이 들어온다(180건 중 30건).
 *
 * 지금까지 이걸 그대로 <p> 에 넣어서, 영문 화면에 `<br />` 와 `&rsquo;` 가 **글자로 보이고**
 * 국문은 개행이 공백으로 접혀 문단 구분이 사라졌다 (2026-09-05 라이브 실측).
 */

/** 관측된 엔티티만 명시적으로 푼다. innerHTML 을 쓰지 않는다 — 원천 문자열을 HTML 로 해석하면
 *  거기 담긴 것이 무엇이든 실행 경로가 열린다. 모르는 엔티티는 건드리지 않고 그대로 둔다. */
const ENTITIES = {
  '&nbsp;': ' ', '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&apos;': "'",
  '&lsquo;': '‘', '&rsquo;': '’', '&ldquo;': '“', '&rdquo;': '”',
  '&ndash;': '–', '&mdash;': '—', '&hellip;': '…', '&middot;': '·',
  '&deg;': '°', '&eacute;': 'é', '&times;': '×',
};

/**
 * 원천 개요 → 화면에 낼 평문. 줄바꿈은 `\n` 으로 남기고 화면이 `white-space: pre-line` 으로 살린다.
 *
 * 태그를 지우는 것이지 서식을 살리는 것이 아니다 — `<em>` 을 기울임으로 되살리려면 원천 HTML 을
 * 신뢰해야 하는데, 우리가 통제하지 않는 문자열이라 그러지 않는다. 줄바꿈만 뜻이 분명해 살린다.
 */
/**
 * 원천 텍스트 → 화면에 낼 평문. 개요만이 아니라 **이용정보에도 같은 것이 섞여 온다**
 * (표본 182개 중 21개: infoCenter `<br>` 11 · useTime `<br>` 8 · 개행 10).
 * 한 함수로 둔다 — 두 벌로 나뉘면 한쪽만 고쳐지고 다른 쪽에 태그가 남는다.
 */
/**
 * @param {string | null | undefined} raw
 * @returns {string}
 */
export function sourceText(raw) {
  if (!raw) return '';
  let text = raw.replace(/\r\n?/g, '\n');
  text = text.replace(/<br\s*\/?>/gi, '\n');
  text = text.replace(/<\/(p|div|li)>/gi, '\n');
  text = text.replace(/<[^>]*>/g, '');
  text = text.replace(/&[a-zA-Z]+;/g, (m) => ENTITIES[m.toLowerCase()] ?? m);
  text = text.replace(/&#(\d{1,6});/g, (_, code) => {
    const n = Number(code);
    // 제어문자는 되돌리지 않는다 — 화면에 보이지 않으면서 줄만 어그러뜨린다
    return n >= 32 && n <= 0x10ffff ? String.fromCodePoint(n) : '';
  });
  // 원천이 <br /><br /><br /> 처럼 겹쳐 보내는 곳이 있다 — 빈 줄은 하나까지만
  text = text.replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n');
  return text.trim();
}


// ─── /tech 분류별 용어집 ─────────────────────────────────────────────────────
//
// 개념마다 URL 을 만들지 않는다. 162개 중 description 중앙값이 29자이고 60자 이상은 2개뿐이라
// (2026-09-10 실측), 개념당 한 장이면 제목 + 한 문장짜리 얇은 페이지가 162장 생긴다.
// 이 레포는 같은 일을 이미 겪었다 — 개요 없는 관광지 36,092개가 사이트 전체를 '가치가 별로
// 없는 콘텐츠'로 반려당하게 했다 (ADR-0062 §8).
//
// 분류로 묶으면 한 장이 8~20개 용어와 풀이를 들고 있어 그 자체로 읽힌다.
// schema.org 도 이 모양에 이름이 있다 — `DefinedTermSet`.

/** 분류 한글 이름 — /tech 는 한국어 면이다. 영문 라벨은 화면 칩이 쓴다(types/index.ts) */
export const TECH_CATEGORY_KO = {
  BASICS: '프로그래밍 기초',
  DATA_STRUCTURE: '자료구조',
  ALGORITHM: '알고리즘',
  DESIGN_PATTERN: '디자인 패턴',
  CONCURRENCY: '동시성',
  DISTRIBUTED_SYSTEM: '분산 시스템',
  ARCHITECTURE: '아키텍처',
  INFRASTRUCTURE: '인프라',
  DATA: '데이터',
  SECURITY: '보안',
  NETWORK: '네트워크',
  TESTING: '테스트',
  LANGUAGE_FEATURE: '언어 기능',
};

/** URL 세그먼트 ↔ 분류 enum. 코드가 아니라 뜻이 읽히는 주소를 쓴다 */
export function techCategorySlug(category) {
  return String(category).toLowerCase().replace(/_/g, '-');
}

export function techCategoryFromSlug(slug) {
  const upper = String(slug || '').toUpperCase().replace(/-/g, '_');
  return upper in TECH_CATEGORY_KO ? upper : null;
}

export function techGlossaryPath(category) {
  return `/tech/${techCategorySlug(category)}`;
}

export function techGlossaryUrl(category) {
  return `${PORTAL_ORIGIN}${techGlossaryPath(category)}`;
}

/**
 * 용어집 메타. 정의형 질의("클로저란", "멱등성 뜻")의 착지점이라 제목에 분류명과
 * '용어' 를 함께 싣는다.
 * @param {string} category
 * @param {Array<Record<string, any>>} concepts 이 분류의 개념들
 */
export function techGlossaryMeta(category, concepts = []) {
  const name = TECH_CATEGORY_KO[category] ?? category;
  const n = concepts.length;
  const picks = concepts.slice(0, 4).map((c) => c.name).filter(Boolean).join(' · ');
  return {
    title: `${name} 용어집 — ${n}개 개념 정리 | ${PORTAL_BRAND}`,
    description: clampDescription(
      `${name} 분야의 개념 ${n}개를 한 장에 모았습니다${picks ? `. ${picks} 등` : ''} — 실제 서비스 코드에서 뽑아 뜻과 관계를 정리했습니다.`,
    ),
    canonical: techGlossaryUrl(category),
    image: ogCardUrl(PORTAL_ORIGIN, 'portal'),
    heading: `${name} 용어집`,
  };
}

/**
 * `DefinedTermSet` — 용어집의 schema.org 모양. 답변형 검색이 정의를 인용할 때 읽는다.
 * 풀이가 비어 있는 용어는 넣지 않는다 — 이름만 있는 항목은 정의가 아니다.
 */
export function definedTermSetJsonLd(category, concepts = []) {
  const name = TECH_CATEGORY_KO[category] ?? category;
  const url = techGlossaryUrl(category);
  return {
    '@context': 'https://schema.org',
    '@type': 'DefinedTermSet',
    '@id': url,
    name: `${name} 용어집`,
    url,
    inLanguage: 'ko',
    publisher: { '@type': 'Organization', name: PORTAL_BRAND, url: PORTAL_ORIGIN, founder: personRef },
    hasDefinedTerm: concepts
      .filter((c) => (c.description || '').trim())
      .map((c) => ({
        '@type': 'DefinedTerm',
        name: c.name,
        description: c.description,
        inDefinedTermSet: url,
        ...(c.synonyms?.length ? { alternateName: c.synonyms } : {}),
      })),
  };
}

// ─── 포털 페이지 카피 (프리렌더 · 런타임 공용) ───────────────────────────────

/**
 * apex 정적 페이지의 메타. 프리렌더가 초기 HTML 에 심고 useSeo 가 SPA 전환에서 같은 값을 쓴다.
 * 여기 없는 경로는 프리렌더 대상이 아니다.
 */
export const PORTAL_PAGES = {
  '/spaces': {
    title: portalTitle('가상여행'),
    description: '경주·제주를 입체 지도로 둘러보거나, 캐릭터로 물가를 걷고 찜질방에서 쉬어 보세요.',
  },
  '/': {
    title: portalTitle(''),
    description:
      '한국 관광지 검색, 웹게임, 블로그, IT 개념 사전, 쇼핑 데모까지 백엔드 엔지니어 권기덕이 직접 만들어 운영하는 서비스 모음입니다.',
  },
  '/tech': {
    title: portalTitle('IT 개념 사전'),
    description:
      '검색·주문 같은 서비스에서 시작해 IT 개념이 어떻게 이어지는지 그래프로 살펴보는 IT 개념 사전입니다. 개념에 연결된 실제 코드와 글도 함께 볼 수 있습니다.',
  },
  '/tech/search': {
    title: portalTitle('검색 아키텍처'),
    description:
      '콘텐츠 이해, 색인·파이프라인, 쿼리 이해·리트리벌·랭킹, 평가·로그, 서빙·운영까지 검색 시스템 전체를 다이어그램으로 단계별로 살펴봅니다. 적용 기록(적용·부분·미적용)이나 코드가 있는 단계에서는 그 내용도 함께 볼 수 있습니다.',
  },
  '/tech/recommendation': {
    title: portalTitle('추천 아키텍처'),
    description:
      '행동 신호가 추천 목록이 되기까지 신호 수집, 점수 보정, 후보 생성, 랭킹, 재정렬, 콜드 스타트, 서빙, 실험을 다이어그램으로 단계별로 살펴봅니다. 적용 기록이나 코드가 있는 단계에서는 그 내용도 함께 볼 수 있습니다.',
  },
  '/tech/order': {
    title: portalTitle('주문 · 결제 아키텍처'),
    description:
      '주문서 한 장이 결제 · 이행 · 정산까지 가는 과정을 서버 금액 계산, 멱등 접수, 주문 사가, 결제 결과 미상, 클레임, 복식부기 원장, 정산 배치 단계로 나눠 다이어그램으로 살펴봅니다. 적용 기록이나 코드가 있는 단계에서는 그 내용도 함께 볼 수 있습니다.',
  },
  '/tech/ads': {
    title: portalTitle('광고 아키텍처'),
    description:
      '광고 요청 하나가 노출 · 클릭 · 정산이 되기까지 문맥 타기팅, 빈도 · 페이싱, 1차가 경매, 서명 토큰과 무효 트래픽 방어, 가상 크레딧 원장을 다이어그램으로 단계별로 살펴봅니다. 적용 기록이나 코드가 있는 단계에서는 그 내용도 함께 볼 수 있습니다.',
  },
  '/tech/catalog': {
    title: portalTitle('상품 · 재고 아키텍처'),
    description:
      '상품 등록부터 장바구니 · 재고 예약 · 혜택 보류까지 판매자 입점, 상품 이벤트와 검색 색인, 재고 잠금 · 창고 선택 · 전부 아니면 전무 예약, 쿠폰 · 포인트 보류를 다이어그램으로 단계별로 살펴봅니다. 적용 기록이나 코드가 있는 단계에서는 그 내용도 함께 볼 수 있습니다.',
  },
  '/portfolio': {
    title: portalTitle('포트폴리오'),
    description: '검색·전시·커머스·인프라·AI 엔지니어링 도메인에서 만든 것들과 그때의 판단.',
  },
  '/shop': {
    title: portalTitle('스토어'),
    description: '상품을 검색하고 장바구니에 담아 주문까지 해 볼 수 있는 쇼핑 데모입니다.',
  },
  // 광고 심사는 이 문서를 **크롤러로** 확인한다 — SPA 렌더만 되고 초기 HTML 이 비어 있으면
  // '방침 없음'으로 읽힐 수 있어 다른 포털 페이지와 같이 프리렌더 대상에 둔다 (ADR-0076).
  '/privacy': {
    title: portalTitle('개인정보처리방침'),
    description:
      '1989v.com 과 하위 서비스가 수집하는 정보, 사용하는 쿠키와 제3자 도구, 보관 기간과 이용자의 선택권을 정리한 문서입니다.',
  },
  // 운영 주체·연락처도 심사가 크롤러로 찾는 문서라 같은 이유로 프리렌더한다.
  '/about': {
    title: portalTitle('사이트 소개'),
    description:
      '1989v.com 은 개인이 운영하는 사이트입니다. 관광정보·블로그·게임·혜택 모음 등 하위 서비스와 데이터 출처, 광고 고지를 정리했습니다.',
  },
  '/contact': {
    title: portalTitle('연락처'),
    description: '1989v.com 운영자에게 정보 정정·저작권·개인정보·제휴를 문의하는 방법입니다.',
  },
  // 원천·라이선스 목록 — 출처표시 의무가 있는 데이터를 쓰므로 크롤러가 읽는 초기 HTML 에도 둔다.
  '/data-sources': {
    title: portalTitle('데이터 출처'),
    description:
      '1989v.com 이 쓰는 공공데이터와 외부 API 의 원천·라이선스 목록입니다. 관광정보·날씨·대기질·지명 자료의 출처를 밝힙니다.',
  },
};

/**
 * 바닥글의 신뢰 링크 — 런타임 Footer 와 모든 프리렌더·상세 SSR 바닥글이 같은 순서로 그린다.
 * `path` 는 apex 경로다. 화면은 상대 경로로(서브도메인에서는 그 호스트가 같은 라우트를 그린다),
 * 초기 HTML 은 `PORTAL_ORIGIN` 을 붙인 절대 주소로 쓴다. 대상 페이지는 국문뿐이라 `labelEn` 은 라벨만 바꾼다.
 */
export const TRUST_LINKS = [
  { path: '/privacy', label: '개인정보처리방침', labelEn: 'Privacy policy' },
  { path: '/about', label: '사이트 소개', labelEn: 'About' },
  { path: '/contact', label: '연락처', labelEn: 'Contact' },
  { path: '/data-sources', label: '데이터 출처', labelEn: 'Data sources' },
];

/**
 * tech 드릴다운 페이지(`/tech/search` …)의 TechArticle. 페이지(useSeo)와 프리렌더가 이 함수 하나를 쓴다 — 둘이 다르면
 * 하이드레이션이 정적 HTML 의 구조화 데이터를 다른 값으로 갈아끼운다.
 * og:type 은 프리렌더가 website 로 고정하므로 글 성격은 여기서만 말한다.
 *
 * @param {string} path PORTAL_PAGES 의 드릴다운 경로
 * @param {string} headline 페이지 제목(h1)
 * @param {string} updated 드릴다운 데이터의 갱신일(YYYY-MM-DD)
 */
export function techArticleJsonLd(path, headline, updated) {
  const page = PORTAL_PAGES[path];
  if (!page) throw new Error(`PORTAL_PAGES 에 ${path} 가 없다`);
  return {
    '@context': 'https://schema.org',
    '@type': 'TechArticle',
    headline,
    description: page.description,
    url: portalUrl(path),
    inLanguage: 'ko',
    dateModified: updated,
    author: personRef,
    publisher: { '@type': 'Organization', name: PORTAL_BRAND, url: PORTAL_ORIGIN, founder: personRef },
  };
}

// ─── deal (혜택 링크 허브) ────────────────────────────────────────────────────

export const DEAL_ORIGIN = 'https://deal.1989v.com';
export const DEAL_BRAND = '모든 혜택';
/**
 * 검색엔진에 알리는 사이트 신원. 화면 라벨(DEAL_BRAND)과 나눠 둔다 — 일반명사는 브랜드
 * 질의를 잡지 못하므로 고유 토큰(1989v)을 붙인 이름을 og:site_name·WebSite.name 에 쓴다.
 */
export const DEAL_SITE_NAME = `${PORTAL_BRAND} 혜택`;

/**
 * 공정위 「추천·보증 등에 관한 표시·광고 심사지침」에 따른 경제적 이해관계 고지.
 *
 * 페이지 머리말이 아니라 **해당 카드 안에** 붙는다. 총괄 문구는 "일부 링크는"이라고밖에
 * 말하지 못해 어느 링크가 그 일부인지 알려주지 못하고, 수수료를 받지 않는 링크까지
 * 광고로 읽히게 한다. 지침이 요구하는 것도 추천이 이루어지는 지점에 근접한 표시다.
 *
 * "제휴"만 적지 않는 이유는 그 단어가 경제적 이해관계를 전달하지 못하기 때문이다.
 * 문구를 여기 두는 것은 네트워크마다 요구 문구가 다르고 약관이 바뀌어서다 — 고칠 곳은 한 군데.
 */
export const DEAL_AFFILIATE_NOTE = '제휴 링크 · 구매 시 수수료를 받습니다';

export function dealUrl(sub = '') {
  return `${DEAL_ORIGIN}${sub || '/'}`;
}

/**
 * 색인을 연다 (2026-08-24, ADR-0069 개정 — P1 의 noindex 해제).
 *
 * thin affiliate 판정을 막는 것은 색인 차단이 아니라 ① 아웃바운드의
 * `rel="sponsored nofollow"` ② `/go/` 크롤 차단 ③ 허브가 링크 목록만이 아니라
 * **검색 가능한 카탈로그**라는 사실이고, 셋 다 그대로 있다.
 *
 * 검색은 주소를 만들지 않는다 — 허브가 유일한 URL 이고 canonical 도 그것 하나다.
 * 질의마다 주소가 생기면 같은 카탈로그가 무한한 URL 로 갈라져 크롤 예산만 태운다.
 */
export function dealHubMeta() {
  return {
    title: `${DEAL_BRAND} — ${PORTAL_BRAND}`,
    description:
      '여행 · 커머스 · 디지털구독 · 교육 · 생활 카테고리의 혜택 링크를 한곳에 모았습니다. 쿠폰·적립·신규가입 프로모션을 이름·제공처로 검색하세요.',
    canonical: dealUrl('/'),
    image: ogCardUrl(DEAL_ORIGIN, 'deal'),
  };
}

// ─── rank (랭킹 리더보드) ─────────────────────────────────────────────────────

export const RANK_ORIGIN = 'https://rank.1989v.com';
export const RANK_BRAND = '모든 랭킹';
/** 화면 라벨(RANK_BRAND)과 나눈 검색 신원 — DEAL_SITE_NAME 과 같은 이유 */
export const RANK_SITE_NAME = `${PORTAL_BRAND} 랭킹`;

/**
 * 원천 표기. 오피넷은 **이용허락범위 제한 없음**이라 의무는 아니지만, 값의 출처를 밝히는 편이
 * 숫자를 믿을 근거가 된다. 보드 행의 `source_label` 이 원본이고 이건 그 폴백이다 (ADR-0081).
 */
export const RANK_GAS_SOURCE = '출처: 한국석유공사 오피넷';


/**
 * 우리가 아는 주유소의 범위.
 *
 * 원천이 지역 단위로 주는 것은 **최저가 상위 20곳**이라, 전국 모든 주유소를 아는 게 아니다.
 * 이걸 안 밝히면 목록에 없는 싼 주유소를 "없다"고 말한 셈이 된다.
 */
export const RANK_COVERAGE_NOTE =
  '시군구별 최저가 상위 20곳을 매일 받아 보여줍니다 — 전국 모든 주유소를 포함하지는 않습니다.';

export function rankUrl(sub = '') {
  return `${RANK_ORIGIN}${sub || '/'}`;
}

/**
 * deal 과 달리 **색인 대상이다.**
 *
 * 링크 모음이 아니라 집계와 등락이 우리가 만든 것이고, "OO구 최저가 주유소"는 검색 의도가
 * 뚜렷하다. thin affiliate 판정을 걱정해야 했던 쪽과 성격이 반대다 (ADR-0081 §8).
 */
export function rankHubMeta() {
  return {
    // 브랜드를 앞에 둔다 — 홈 화면 앱 이름이 제목 앞 구간(「1989v 랭킹」)에서 나온다.
    title: `${RANK_SITE_NAME} — 오늘의 행사 · 프롬프트 동료 리뷰 · 카페 성분 · 주유소 최저가`,
    description:
      '오늘 진행 중인 행사를 지역과 종류별로 찾고, 분야별 업무 프롬프트와 동료의 서술형 리뷰를 찾아보고, 카페 음료 성분과 지역별 최저가 주유소를 비교하는 랭킹 모음입니다.',
    canonical: rankUrl('/'),
    image: ogCardUrl(RANK_ORIGIN, 'rank'),
  };
}

export function peerPromptsMeta() {
  return {
    title: `분야별 프롬프트 동료 리뷰 | ${RANK_SITE_NAME}`,
    description: '분야와 분석·작성·검토·기획·요약 태그로 업무 프롬프트와 동료 리뷰를 찾아보세요. 입력·출력 예시로 시작하고 로그인 전에도 작성과 미리보기를 할 수 있습니다.',
    canonical: rankUrl('/prompts'),
    image: ogCardUrl(RANK_ORIGIN, 'rank'),
  };
}

/**
 * 음료명 비교 페이지(`/cafe/drink/:name`)를 색인하는 최소 브랜드 수.
 * 한두 곳뿐인 메뉴는 「카페별 비교」라는 제목에 맞는 내용이 없다 — 프리렌더·sitemap·화면 noindex 가 같은 값을 쓴다.
 */
export const CAFE_INDEX_MIN_BRANDS = 5;

/** 한 브랜드의 음료 목록 주소. 브랜드 식별자는 영문 소문자·숫자·하이픈뿐이다. */
export const cafeBrandPath = (slug) => `/cafe/brand/${slug}`;

const CAFE_HUB_NAME = '카페 음료 성분 비교';
const cafeTrail = (...rest) => breadcrumbJsonLd('ko', [{ name: RANK_SITE_NAME, url: rankUrl('/') }, { name: CAFE_HUB_NAME, url: rankUrl('/cafe') }, ...rest]);

/** Cafe owns its canonical entry; query combinations and individual variants stay out of the index.
 * `detailName` 은 상세 화면의 브랜드와 메뉴 이름이다. 상세는 색인하지 않고 탭 제목과 공유 제목만 음료에 맞춘다.
 * `brand` 는 한 브랜드의 음료 목록(`/cafe/brand/:slug`)이다. 이름을 아직 모르면 제목은 그대로 두고 대표 주소만 브랜드 주소로 둔다. `screen` 은 색인하지 않는 화면(검색 결과·내 주변·찜 등)의 제목이고 탭 제목 앞에 놓는다.
 * @param {{ filtered?: boolean, detail?: boolean, drinkKey?: string, drinkName?: string, brandCount?: number, detailName?: string, brand?: { slug: string, name?: string }, screen?: string }} options
 */
export function cafeMeta({ filtered = false, detail = false, drinkKey = undefined, drinkName = undefined, brandCount = 0, detailName = undefined, brand = undefined, screen = undefined } = {}) {
  if (drinkName) {
    const canonical = rankUrl(`/cafe/drink/${encodeURIComponent(drinkName)}`);
    return {
      title: `${drinkName} 카페인·당류·칼로리 카페별 비교 | 1989v 랭킹`,
      description: `카페마다 다른 ${drinkName} 성분을 비교합니다. 브랜드와 식약처가 공개한 영양정보의 카페인·당류·칼로리를 1회 제공량과 100ml 기준으로 확인하세요.`,
      canonical,
      noindex: filtered || brandCount < CAFE_INDEX_MIN_BRANDS,
      image: ogCardUrl(RANK_ORIGIN, 'rank'),
      jsonLd: [cafeTrail({ name: `${drinkName} 카페별 비교`, url: canonical })],
    };
  }
  if (brand && !detail) {
    const canonical = rankUrl(cafeBrandPath(brand.slug));
    return {
      title: brand.name ? `${brand.name} 음료 칼로리·카페인·당류 | 1989v 랭킹` : '카페 음료 성분 비교 · 커피 카페인·당류·칼로리 | 1989v 랭킹',
      description: `${brand.name ?? '카페'} 음료의 칼로리·당류·카페인을 한눈에 비교합니다. 브랜드와 식약처가 공개한 영양정보를 1회 제공량과 100ml 기준으로 확인하세요.`,
      canonical,
      noindex: filtered,
      image: ogCardUrl(RANK_ORIGIN, 'rank'),
      jsonLd: filtered || !brand.name ? [] : [cafeTrail({ name: `${brand.name} 음료`, url: canonical })],
    };
  }
  return {
    title: detail && detailName ? `${detailName} 카페인·당류·칼로리 | 1989v 랭킹` : filtered && screen ? `${screen} · 카페 음료 성분 비교 | 1989v 랭킹` : '카페 음료 성분 비교 · 커피 카페인·당류·칼로리 | 1989v 랭킹',
    description: detail && detailName
      ? `${detailName} 한 잔의 카페인·당류·칼로리를 브랜드와 식약처가 공개한 영양정보로 확인하세요.`
      : '메가MGC커피·컴포즈커피·빽다방·투썸플레이스 등 카페 음료와 커피의 카페인·당류·칼로리 성분을 브랜드와 식약처가 공개한 영양정보로 비교합니다. 1회 제공량과 100ml 기준, 디카페인과 미공개를 구분합니다.',
    canonical: rankUrl(drinkKey ? `/cafe/drinks/${encodeURIComponent(drinkKey)}` : '/cafe'),
    noindex: filtered || detail,
    image: ogCardUrl(RANK_ORIGIN, 'rank'),
    jsonLd: filtered || detail ? [] : [cafeTrail()],
  };
}

/**
 * 음료 비교 페이지 아래에 함께 걸 다른 음료 이름. 이름에 같은 낱말이 길게 겹치는 음료를 먼저, 모자라면 파는 곳이 많은 순으로 채운다.
 * @param {string} drinkName
 * @param {{ drinkName: string, brandCount: number }[]} names
 */
export function cafeRelatedDrinkNames(drinkName, names, limit = 8) {
  const overlap = (other) => {
    let longest = 0;
    for (let start = 0; start < drinkName.length; start++) {
      for (let end = start + longest + 1; end <= drinkName.length && other.includes(drinkName.slice(start, end)); end++) longest = end - start;
    }
    return longest;
  };
  return names
    .filter((n) => n.drinkName !== drinkName)
    .map((n) => ({ name: n.drinkName, shared: overlap(n.drinkName), brands: n.brandCount }))
    .sort((a, b) => (b.shared >= 2 ? b.shared : 0) - (a.shared >= 2 ? a.shared : 0) || b.brands - a.brands || a.name.localeCompare(b.name, 'ko'))
    .slice(0, limit)
    .map((n) => n.name);
}

export function rankBoardMeta(board) {
  const top = board.topName ?? board.entries?.[0]?.subjectName;
  return {
    title: `${board.title} — ${RANK_SITE_NAME}`,
    description: top
      ? `${board.title} 1위는 ${top}입니다. 순위는 매일 갱신되며 어제 대비 등락을 함께 보여줍니다.`
      : `${board.title} 순위. 매일 갱신되며 어제 대비 등락을 함께 보여줍니다.`,
    canonical: rankUrl(`/boards/${board.slug}`),
  };
}


// ─── ads (광고주 콘솔) ─────────────────────────────────────────────────────────

/** 광고주 콘솔 (ADR-0098). 로그인한 회원의 작업 화면이라 색인하지 않고 광고도 싣지 않는다(`ADSENSE_HOSTS` 밖). */
export const ADS_ORIGIN = 'https://ads.1989v.com';
export const ADS_BRAND = '1989v 광고';

/** 콘솔의 모든 화면 — 색인 대상이 아니다 */
export function adsConsoleMeta(title) {
  return {
    title: title ? `${title} | ${ADS_BRAND}` : ADS_BRAND,
    description: '1989v 서비스 지면에 가상 크레딧으로 광고를 집행하는 광고주 콘솔입니다.',
    canonical: `${ADS_ORIGIN}/`,
    noindex: true,
  };
}


// ─── blog (블로그 플랫폼) ─────────────────────────────────────────────────────

export const BLOG_ORIGIN = 'https://blog.1989v.com';
export const BLOG_BRAND = '1989v 블로그';

/**
 * 바닥글의 서비스 링크 — 어느 화면에서든 다른 서비스의 첫 화면으로 건너간다.
 * 한 서비스만 따로 걸면 그 링크만 튄다 — 색인되는 공개 서비스를 한 줄에 같이 둔다.
 */
export const FOOTER_SERVICES = [
  { href: PLACE_ORIGIN, label: '관광', labelEn: 'Travel' },
  { href: GAME_ORIGIN, label: '웹게임', labelEn: 'Games' },
  { href: BLOG_ORIGIN, label: '블로그', labelEn: 'Blog' },
  { href: `${PORTAL_ORIGIN}/tech`, label: 'IT 사전', labelEn: 'Tech glossary' },
  { href: RANK_ORIGIN, label: '랭킹', labelEn: 'Rankings' },
  { href: DEAL_ORIGIN, label: '혜택', labelEn: 'Deals' },
];

/**
 * 이 절의 문구는 **서버 렌더(`blog/feature` 의 `BlogSeoCopy`)와 쌍이다.**
 *
 * 글 상세·작성자 공간은 백엔드가 meta 를 주입한 HTML 을 내보내고(ADR-0072 §6), SPA 가
 * 마운트된 뒤에는 여기 함수들이 같은 값을 다시 쓴다. 한쪽만 고치면 크롤러가 본 제목과
 * 탭 제목이 갈라진다 — 고칠 때는 두 곳을 함께 고친다.
 */
export function blogUrl(sub = '') {
  return `${BLOG_ORIGIN}${sub || '/'}`;
}

export function blogPostUrl(slug) {
  return blogUrl(`/posts/${slug}`);
}

export function blogAuthorUrl(handle) {
  return blogUrl(`/authors/${handle}`);
}

export function blogCategoryUrl(path) {
  return blogUrl(`/c${path}`);
}

export function blogHubMeta(postCount) {
  const n = postCount || 0;
  return {
    title: `${BLOG_BRAND} — 기술과 일상의 기록`,
    description: clampDescription(
      n > 0
        ? `서버·검색·데이터부터 취미와 일상까지, 직접 만들고 겪은 것을 기록합니다. 글 ${n}편을 분류별로 모아 봅니다.`
        : '서버·검색·데이터부터 취미와 일상까지, 직접 만들고 겪은 것을 기록합니다.',
    ),
    canonical: blogUrl('/'),
    image: ogCardUrl(BLOG_ORIGIN, 'blog'),
  };
}

export function blogPostMeta(post) {
  return {
    title: `${post.title} | ${BLOG_BRAND}`,
    description: clampDescription(post.summary ?? ''),
    canonical: blogPostUrl(post.slug),
    // 표지가 없으면 서비스 카드가 받는다 — 글 대부분은 표지가 없고, 링크가 생기는 순간은
    // 대개 메신저 공유라 카드가 비면 그 자리가 통째로 빈다.
    image: post.coverImageUrl ?? ogCardUrl(BLOG_ORIGIN, 'blog'),
    type: 'article',
  };
}

export function blogCategoryMeta(category) {
  return {
    title: `${category.name} | ${BLOG_BRAND}`,
    description: clampDescription(
      category.description ?? `${category.name} 분류의 글 ${category.postCount ?? 0}편.`,
    ),
    canonical: blogCategoryUrl(category.path),
    // 건수는 하위 분류까지 더한 값이다. 글이 없는 목록은 검색 결과로 내보낼 내용이 없다.
    noindex: category.postCount === 0,
  };
}

export function blogAuthorMeta(author, postCount) {
  return {
    title: `${author.displayName}의 글 | ${BLOG_BRAND}`,
    description: clampDescription(author.bio || `${author.displayName}의 글 ${postCount ?? 0}편`),
    canonical: blogAuthorUrl(author.handle ?? ''),
    image: author.avatarUrl ?? null,
  };
}

/** 스튜디오·로그인처럼 색인하면 안 되는 화면 */
export function blogPrivateMeta(title) {
  return {
    title: `${title} | ${BLOG_BRAND}`,
    canonical: blogUrl('/'),
    noindex: true,
  };
}

export function blogPostingJsonLd(post) {
  // 조건부 프로퍼티는 스프레드로 넣는다 — 리터럴에 뒤늦게 대입하면 추론 타입이 닫혀
  // .ts 소비자(테스트 포함)가 해당 프로퍼티를 못 본다.
  return {
    '@context': 'https://schema.org',
    '@type': 'BlogPosting',
    headline: post.title,
    description: post.summary ?? '',
    mainEntityOfPage: { '@type': 'WebPage', '@id': blogPostUrl(post.slug) },
    url: blogPostUrl(post.slug),
    // 운영자 본인의 글만 사이트 전체를 잇는 Person `@id` 로 묶는다. 다른 저자는 자기
    // 작성자 공간이 정체성이다 — 남의 글을 본인 것으로 묶으면 저자 신호가 거짓이 된다.
    author:
      post.author?.handle === OWNER_BLOG_HANDLE
        ? personRef
        : {
            '@type': 'Person',
            name: post.author?.displayName ?? '',
            ...(post.author?.handle ? { url: blogAuthorUrl(post.author.handle) } : {}),
          },
    publisher: { '@type': 'Organization', name: BLOG_BRAND, url: BLOG_ORIGIN, founder: personRef },
    ...(post.publishedAt ? { datePublished: post.publishedAt } : {}),
    // 없으면 발행일이 곧 최신성이 된다 — 고친 글이 계속 옛 글로 읽힌다.
    // 서버 렌더(BlogMetaRenderer)와 같은 값을 심어야 한다: 하이드레이션이 그쪽을 교체한다.
    ...(post.updatedAt || post.publishedAt
      ? { dateModified: post.updatedAt ?? post.publishedAt }
      : {}),
    ...(post.categoryName ? { articleSection: post.categoryName } : {}),
    ...(post.coverImageUrl ? { image: post.coverImageUrl } : {}),
    ...(post.ratingCount > 0
      ? {
          aggregateRating: {
            '@type': 'AggregateRating',
            ratingValue: post.ratingAverage.toFixed(1),
            ratingCount: post.ratingCount,
            bestRating: 5,
            worstRating: 1,
          },
        }
      : {}),
  };
}

export function blogBreadcrumbJsonLd(crumbs) {
  if (!crumbs || crumbs.length === 0) return null;
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: crumbs.map((crumb, index) => ({
      '@type': 'ListItem',
      position: index + 1,
      name: crumb.name,
      item: blogCategoryUrl(crumb.path),
    })),
  };
}

// ─── AdSense (수익화) ────────────────────────────────────────────────────────

/**
 * 속성 랜딩 색인 스위치. `false` 면 랜딩은 200 으로 나가되 프리렌더·SPA 모두 `noindex, follow`,
 * sitemap·llms 에서 빠진다. 프리렌더·SPA·sitemap·llms 가 전부 이 상수 하나만 본다.
 * 환경 변수로 두지 않는다 — 빌드 인자를 거치면 프리렌더와 SPA 가 다른 값을 볼 수 있고,
 * 켜는 일이 커밋 한 줄로 남아야 ADR-0062 개정 수용과 짝이 맞는다(그 커밋에서 함께 켠다).
 */
export const PLACE_LANDINGS_INDEXABLE = false;

/**
 * AdSense 게시자 ID (`ca-pub-…`).
 *
 * 빈 문자열이면 광고를 아예 켜지 않는다 — index.html 의 로더가 조기 반환하고
 * ads.txt 도 찍히지 않는다. 승인 전에 스크립트만 먼저 나가면 게시자 ID 가 없는
 * 요청이 반복돼 계정 심사에 불리하고, 내용 없는 ads.txt 는 그 자체가 크롤러에게
 * "권한 있는 판매자 없음" 선언이 되어 광고 게재를 막는다.
 *
 * GA 측정 ID 와 마찬가지로 브라우저에 노출되는 공개값이라 레포에 그대로 둔다.
 * 로더가 index.html 에서 `components/ads/adsenseLoader.ts` 로 옮겨 오면서(2026-09-04)
 * 이 값과 아래 호스트 목록의 사본은 없어졌다 — 여기가 유일한 원본이다.
 * (ads.txt 와 index.html 의 소유권 메타는 여전히 같은 값을 쓰므로 고칠 때 함께 본다.)
 */
export const ADSENSE_CLIENT = 'ca-pub-4627924728297793';

/**
 * 네이버 Dynamic Map 공개 키 ID(NCP Maps Application 의 Client ID). 리퍼러 제한
 * (`https://place.1989v.com` · `https://rank.1989v.com`)이 걸린 공개값이라 번들에 그대로 들어간다.
 * 지도를 쓰는 호스트를 늘리면 콘솔의 Web 서비스 URL 에도 더한다 — 없으면 그 호스트에서 인증이 실패한다.
 * 빈 값이면 지도 없이 목록만 보인다(시장·카페는 좌표 그림).
 */
export const NAVER_MAP_KEY_ID = '52axkewhxc';

/**
 * 지도를 띄우기 전에 사람인지 확인하는 Cloudflare Turnstile 사이트 키(ADR-0120). 공개값이고 위젯에 적은 호스트에서만 동작한다.
 * 지도를 쓰는 호스트를 늘리면 위젯의 호스트 이름에도 더한다. 빈 값이면 확인 값을 보내지 않는다 — 서버에 비밀 키가 있는데
 * 여기가 비면 모두 무료 지도를 보므로, 이 값을 먼저 배포하고 비밀 키를 넣는다.
 */
export const TURNSTILE_SITE_KEY = '0x4AAAAAAHEAgfBAVR4B6JE1';

/**
 * 광고를 게재하는 호스트.
 *
 * resume 는 제외한다 — 실명·연락처가 들어간 토큰 게이트 문서라(ADR-0064) 광고
 * 네트워크에 열람 맥락을 넘기지 않는다. GA 를 같은 이유로 빼둔 것과 같은 기준이다.
 * 로더(`components/ads/adsenseLoader.ts`)와 ads.txt 가 이 목록 하나를 본다.
 */
export const ADSENSE_HOSTS = [PORTAL_ORIGIN, GAME_ORIGIN, PLACE_ORIGIN, DEAL_ORIGIN, BLOG_ORIGIN].map(
  (origin) => new URL(origin).host,
);

/**
 * ads.txt — 이 도메인의 광고 재고를 팔 권한이 있는 판매자 선언 (IAB Tech Lab).
 *
 * 파일이 없으면 대부분의 수요처가 입찰을 건너뛰어 실질 수익이 0 에 수렴한다.
 * 서브도메인은 루트 도메인의 ads.txt 를 따르지만, 여기서는 호스트별로 같은 내용을
 * 찍는다 — nginx 가 `/ads.txt` 를 $host 로 갈라 서빙하는데(robots 와 동일 구조)
 * 서브도메인 키가 없으면 SPA 폴백이 index.html 을 내보내 크롤러가 HTML 을 받는다.
 */
/**
 * 광고 단위 ID (`data-ad-slot`) — 지면마다 하나씩.
 *
 * 값은 AdSense 콘솔에서 광고 단위를 만들어야 나온다. 승인 전에는 전부 빈 문자열이고,
 * 그때 AdSlot 은 AdSense 단계를 건너뛴다(자체 광고·HOUSE 는 그대로). **자리는 코드에 이미 박혀 있고 ID 만 비어 있는**
 * 상태이므로, 승인 후 여기 네 줄을 채우면 그 순간 전부 켜진다.
 *
 * 이름은 '어디냐'로 짓는다 — 크기나 모양(가로배너/사각)으로 지으면 나중에 형태를 바꿀 때
 * 이름이 거짓이 된다. 키는 자체 광고 지면 등록부(ads `AdPlacement`)의 지면 키와 같은 kebab 이다 —
 * `AdSlot` 이 이 키 하나로 결정 요청과 AdSense 단위를 함께 찾는다.
 */
export const ADSENSE_SLOTS = {
  /** 블로그 글 본문이 끝난 지점 — 다 읽은 뒤라 읽기를 방해하지 않는다 */
  'blog-post-end': '8241492603',
  /** 게임 목록 끝. **게임 프레임 안에는 절대 두지 않는다** — 조작 방해이자 정책 위반이다 */
  'game-hub-end': '8768106211',
  /**
   * 관광지 상세 끝 — 지도와 주변 목록을 다 본 뒤.
   *
   * **비워 둔다.** 본문이 TourAPI 개요 그대로라 "추가 설명·큐레이션 없이 타인의 콘텐츠를
   * 복사한 화면"에 해당하고, 게시자 정책이 그런 화면의 광고를 금지한다. 이 페이지에
   * 고유한 서술이 얹히기 전까지는 켜지 않는다. 콘솔 ID: 7395314794
   */
  'attraction-end': '',
  /**
   * 혜택 허브 끝 — 제휴 고지가 붙은 카드와 섞이지 않게 목록 바깥에 둔다.
   *
   * **비워 둔다.** 오퍼 목록이 곧 페이지 전부라 "게시자 콘텐츠보다 유료 홍보물이 많은
   * 화면"에 해당한다. 자체 서술이 늘기 전까지는 켜지 않는다. 콘솔 ID: 3236577931
   */
  'deal-hub-end': '',
};

export function adsTxt(client = ADSENSE_CLIENT) {
  if (!client) return null;
  // DIRECT = 게시자가 직접 계약한 판매자, 끝의 값은 Google 의 인증 기관 ID (고정)
  return `google.com, ${client.replace(/^ca-/, '')}, DIRECT, f08c47fec0942fa0\n`;
}

/**
 * `/about` 의 절 — 페이지(AboutPage)와 프리렌더가 같은 상수로 그린다. 둘이 따로 글을 가지면
 * 한쪽만 고쳐져 크롤러가 읽는 초기 HTML 과 화면이 어긋난다.
 * 문단은 조각 배열이다: 문자열은 글, `{ href, label }` 은 그 자리의 링크. HTML 문자열은 담지 않는다.
 *
 * @typedef {string | { href: string, label: string }} AboutInline
 * @typedef {{ heading: string, paragraphs: AboutInline[][], items?: { href: string, label: string, desc: string }[] }} AboutSection
 * @type {AboutSection[]}
 */
export const ABOUT_SECTIONS = [
  {
    heading: '운영',
    paragraphs: [
      [
        '1989v.com 과 하위 도메인은 백엔드 개발자 권기덕이 개인으로 운영합니다. 회사나 단체의 사이트가 아니며, 설계부터 운영까지 한 사람이 맡습니다.',
      ],
      ['문의는 ', { href: '/contact', label: '연락처' }, ' 페이지에 있습니다.'],
    ],
  },
  {
    heading: '서비스',
    paragraphs: [],
    items: [
      { href: `${PLACE_ORIGIN}/`, label: '관광정보', desc: '전국 관광지·축제·숙박·여행코스와 날씨·대기질·혼잡 예측' },
      { href: `${BLOG_ORIGIN}/`, label: '블로그', desc: '개발과 운영 기록' },
      { href: '/games', label: '게임', desc: '브라우저에서 바로 하는 웹게임' },
      { href: `${DEAL_ORIGIN}/`, label: '혜택 모음', desc: '분류별 혜택 링크' },
      { href: `${RANK_ORIGIN}/`, label: '랭킹', desc: '공개 데이터로 줄 세운 순위' },
      { href: '/tech', label: '기술 사전', desc: '개발 개념과 서비스 구조' },
    ],
  },
  {
    heading: '데이터 출처',
    paragraphs: [
      ['관광정보는 한국관광공사 등의 공공데이터를 매일 받아 값을 고치지 않고 보여 줍니다.'],
      ['원천의 값이 바뀌면 다음 수집 때 함께 바뀝니다. 요금·운영 시간은 방문 전에 해당 기관에 확인해 주세요.'],
      ['원천과 라이선스 전체 목록은 ', { href: '/data-sources', label: '데이터 출처' }, '에 있습니다.'],
    ],
  },
  {
    heading: '광고와 제휴',
    paragraphs: [
      [
        '일부 페이지에 Google AdSense 광고가 실립니다. 혜택 모음의 일부 링크는 제휴 링크이며, 해당 링크에는 그 사실을 따로 표시합니다. 광고와 제휴는 관광정보의 내용과 순서에 영향을 주지 않습니다.',
      ],
      ['수집하는 정보와 쿠키는 ', { href: '/privacy', label: '개인정보처리방침' }, '에 있습니다.'],
    ],
  },
];

/** Market discovery copy is shared by the client and static HTML. */
export function marketIndexMeta(lang) {
  return lang === 'en'
    ? { title: `Korean market shops & goods | ${PLACE_BRAND_EN}`, heading: 'Find market shops & goods', description: 'Find shops and goods in Korean traditional markets, then explore each market’s alleys and shop map.' }
    : { title: `전통시장 가게·품목 찾기 | ${PLACE_BRAND_KO}`, heading: '시장 가게·품목 찾기', description: '전통시장의 가게와 품목을 검색하고 시장별 골목과 가게 지도로 찾아보세요.' };
}

/** Dedicated market map URLs keep search state out of their canonical address. */
export function marketMapPath(lang, id) {
  return `${attractionPath(lang, id)}/market`;
}

export function marketMapMeta(lang, attraction, market) {
  const id = attraction?.id ?? '';
  const en = lang === 'en';
  const name = (en ? attraction?.title : null) || market?.market?.name || attraction?.title || '';
  const stores = market?.stores?.length ?? 0;
  const countZones = (zones) => zones.reduce((total, zone) => total + 1 + countZones(zone.children ?? []), 0);
  const zones = countZones(market?.zones ?? []);
  return {
    title: name ? (en ? `${name} market map | ${PLACE_BRAND_EN}` : `${name} 가게 지도 | ${PLACE_BRAND_KO}`) : '',
    description: en ? `Explore ${stores} shops and ${zones} areas in ${name}. Find shops, goods and menus on the market map.` : `${name} 가게 ${stores}곳, 구역 ${zones}개를 지도에서 확인하고 가게·품목·메뉴를 찾아보세요.`,
    canonical: `${PLACE_ORIGIN}${marketMapPath(lang, id)}`,
    alternates: attraction?.alternateId ? attractionHreflangAlternates(attraction.lang, id, attraction.alternateId).map(link => ({ ...link, href: `${link.href}/market` })) : [],
  };
}

/** Verified catalog exception: Landslide supports bot practice and online duels (V93).
 * Shared by the interactive detail and its initial HTML; other game modes keep their contract.
 */
export function gamePlayerLabel(game, lang = 'ko') {
  if (game.slug === 'landslide') return lang === 'en' ? 'Solo practice · Online 1v1' : '혼자 연습 · 온라인 1대1';
  if (game.playerMode === 'MULTI') return lang === 'en' ? '2+ players' : '2인 이상';
  return lang === 'en' ? 'Single player' : '1인';
}

export const DEAL_CONDITIONS_NOTE = '혜택 적용 대상·최소 결제금액·기간·제외 조건은 제공처에서 확인하세요. 조건 최종 확인일은 제공되지 않습니다.';
export function dealOfferKind(offer) {
  return /모음|전체보기|목록|이벤트/.test(`${offer.title ?? ''} ${offer.summary ?? ''}`) ? '이벤트 모음' : '혜택 안내';
}
