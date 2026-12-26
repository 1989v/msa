import { unifiedSearchHref } from '../../shell/serviceHref';
import { gameReturnState } from './gameReturn';
import GameDiscoveryLinks from './GameDiscoveryLinks';
import GameHubGuide from './GameHubGuide';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import {
  fetchGameCollections,
  fetchGameTags,
  listGames,
  genreLabel,
  setGameLang,
  GENRE_LABELS,
  type GameCollection,
  type GameGenre,
  type GameLang,
  type GameSummary,
  type GameSortKey,
  type GameTag,
} from '../../api/gameApi';
import {
  breadcrumbJsonLd,
  collectionPageJsonLd,
  gamePath,
  gameUrl,
  genreFromSlug,
  genreMeta,
  genreSlug,
  hreflangAlternates,
  hubMeta,
  gameHubIntro,
  itemListJsonLd,
} from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import GameTile, { TileStats } from './GameTile';
import { catalogCache, readCatalogCache, type ListResult } from './catalogState';
import DrawPanel from '../../components/draw/DrawPanel';
import { gameCard } from '../../components/draw/drawCards';
import FavoriteButton from '../../components/favorite/FavoriteButton';
import HouseBanner from './HouseBanner';
import LeaderboardRail from './LeaderboardRail';
import './Games.css';
import './GameHome.css';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import GameGNB from './GameGNB';
import Footer from '../../components/Footer';
import AdSlot from '../../components/ads/AdSlot';

const UI = {
  ko: {
    sortTrending: '이번 주', sortPopular: '인기', sortNew: '신작', sortTop: '평점',
    all: '전체', allGames: '전체 게임',
    loading: '불러오는 중…', error: '게임 목록을 불러오지 못했습니다.', empty: '조건에 맞는 게임이 없습니다.',
    filterLabel: '게임 필터', genreLabel: '장르 카테고리', allLabel: '전체 게임',
  },
  en: {
    sortTrending: 'Trending', sortPopular: 'Popular', sortNew: 'New', sortTop: 'Top Rated',
    all: 'All', allGames: 'All Games',
    loading: 'Loading…', error: 'Could not load the game list.', empty: 'No games match the filter.',
    filterLabel: 'Game filters', genreLabel: 'Genre categories', allLabel: 'All games',
  },
} as const;

/** 카테고리 섹션 노출 순서 — 명확한 분류 축 (task: 카테고리 명확화) */
const GENRE_ORDER: GameGenre[] = [
  'DECIDER', 'DEFENSE', 'ACTION', 'STRATEGY', 'RPG', 'ARCADE', 'PUZZLE', 'VERSUS', 'CASUAL',
];

const EMPTY_GAMES: GameSummary[] = [];

const GENRES = Object.keys(GENRE_LABELS) as GameGenre[];

/**
 * 「랜덤으로 돌리기」의 대상 장르. 목록을 코드에 적지 않고 **장르로 질의**하므로,
 * 앞으로 이 장르로 게임이 추가되면 여기를 고치지 않아도 뽑기 대상에 함께 들어간다.
 */
const PARTY_GENRE: GameGenre = 'DECIDER';

/** 장르를 걸지 않은 전체 목록의 경로. 게임 호스트의 루트는 게임 홈(GameHomePage)이 쓴다 */
const HUB_SUB = '/games';

/**
 * 행 간 중복 제거는 백엔드(GameQueryService)가 한다 — 노출 순서가 아니라
 * MANUAL → NEW → TAG_BASED → TRENDING 우선순위로 배정해, '지금 인기'가 신작을 먼저
 * 집어가 '새로 나온 게임'에 남은 옛 게임이 실리는 문제를 피한다(TRENDING 은 다음 인기
 * 게임으로 뒤를 채울 수 있는 유일한 행이라 맨 나중). 빈 행도 서버가 이미 뺀다 —
 * 여기 필터는 구버전 응답에 대한 방어일 뿐이다.
 */
function visibleCollections(collections: GameCollection[]): GameCollection[] {
  return collections.filter((col) => col.games.length > 0);
}

function CatalogTile({ game, lang }: { game: GameSummary; lang: GameLang }) {
  return <div className="games-catalog-item">
    <GameTile game={game} lang={lang} badge={game.status === 'BETA' ? 'BETA' : undefined} corner={genreLabel(game.genre, lang)}
      meta={<TileStats game={game} lang={lang}>{game.availablePlatforms?.includes('ROBLOX') && <span className="game-platform-badge">Roblox ↗</span>}</TileStats>} />
    <span className="games-catalog-favorite"><FavoriteButton type="GAME" targetKey={game.slug} lang={lang} compact /></span>
  </div>;
}

export default function GamesPage() {
  useHeritageSurface();
  const location = useLocation();
  const { pathname } = location;
  const [searchParams, setSearchParams] = useSearchParams();
  const { genre: genreParam } = useParams();
  const navigate = useNavigate();
  const [collections, setCollections] = useState<GameCollection[]>([]);
  const [tags, setTags] = useState<GameTag[]>([]);
  const [catalogCounts, setCatalogCounts] = useState<Record<string, number>>({});
  const activeTag = searchParams.get('tag') || null;
  const sort: GameSortKey = searchParams.get('sort') === 'new' ? 'new' : searchParams.get('sort') === 'top' ? 'top' : searchParams.get('sort') === 'popular' ? 'popular' : 'trending';
  const explicitSort = searchParams.has('sort');
  const requestKey = JSON.stringify([pathname, activeTag, sort]);
  const [listResult, setListResult] = useState<ListResult | null>(() => readCatalogCache(requestKey)?.result ?? null);
  const [retry, setRetry] = useState(0);
  const searchInput = useRef<HTMLInputElement>(null);
  const [moreState, setMoreState] = useState<{ key: string; loading: boolean; error: boolean } | null>(null);
  const currentKey = useRef(requestKey);
  const requestEpoch = useRef(0);
  const latestResult = useRef(listResult);
  const fetchedAt = useRef(0);
  useLayoutEffect(() => { currentKey.current = requestKey; latestResult.current = listResult; }, [requestKey, listResult]);
  function setFilter(name: string, value: string | null) {
    setSearchParams((previous) => {
      const next = new URLSearchParams(previous);
      if (value) next.set(name, value); else next.delete(name);
      return next;
    });
  }
  const [partyPool, setPartyPool] = useState<GameSummary[]>([]);
  // 뽑기 — 지금 걸린 장르·태그·정렬 목록에서 하나. 목록이 곧 후보다 (48개까지 한 번에 받는다)

  // Filters live in the URL for back navigation; canonical remains the unfiltered landing page.
  const lang: GameLang = pathname === '/en' || pathname.startsWith('/en/') ? 'en' : 'ko';
  const genre = genreFromSlug(genreParam) as GameGenre | null;

  const loading = listResult?.key !== requestKey;
  const error = !loading && listResult?.error;
  const games = !loading ? listResult?.content ?? EMPTY_GAMES : EMPTY_GAMES;

  const L = UI[lang];
  const hasFilters = Boolean(genre || activeTag || explicitSort);
  function clearFilters() {
    const next = new URLSearchParams(searchParams);
    next.delete('tag');
    next.delete('sort');
    navigate(`${gamePath(lang, HUB_SUB)}${next.size ? `?${next}` : ''}`);
  }

  const SORTS: { key: GameSortKey; label: string }[] = [
    { key: 'trending', label: L.sortTrending },
    { key: 'popular', label: L.sortPopular },
    { key: 'new', label: L.sortNew },
    { key: 'top', label: L.sortTop },
  ];

  useEffect(() => {
    Promise.allSettled([
      fetchGameCollections(),
      fetchGameTags(),
      listGames({ genre: PARTY_GENRE, size: 48 }),
    ]).then(([c, t, p]) => {
      if (c.status === 'fulfilled') setCollections(visibleCollections(c.value));
      if (t.status === 'fulfilled') setTags(t.value);
      /* 장르로 한 번 더 거른다 — 서버는 **모르는 장르를 무시하고 전체 목록을 준다**
         (`Genre.parse()` 가 null 이면 필터 없음). 백엔드가 아직 이 장르를 모르는 동안
         거르지 않으면 뽑기 대상이 전 게임이 되어, 인계를 읽지도 못하는 게임이 참가자
         없이 켜진다. 거르면 그 구간에는 버튼이 안 보일 뿐이다 — 그게 맞는 퇴화다 */
      if (p.status === 'fulfilled') {
        setPartyPool(p.value.content.filter((g) => g.genre === PARTY_GENRE));
      }
    });
  }, []);

  useEffect(() => {
    let current = true;
    requestEpoch.current += 1;
    const cached = readCatalogCache(requestKey);
    fetchedAt.current = cached?.fetchedAt ?? 0;
    const request = cached
      ? Promise.resolve(cached.result)
      : listGames({ tag: activeTag ?? undefined, genre: genre ?? undefined, sort, size: 48 })
        .then((page) => ({ ...page, key: requestKey, error: false }));
    request.then((result) => {
      if (!current) return;
      fetchedAt.current = cached?.fetchedAt ?? Date.now();
      setListResult(result);
      setMoreState(null);
      if (cached) requestAnimationFrame(() => { if (current) window.scrollTo(0, cached.scroll); });
    }).catch(() => {
      if (current) {
        setListResult({ key: requestKey, content: [], number: 0, totalPages: 0, totalElements: 0, error: true });
        setMoreState(null);
      }
    });
    let scroll = cached?.scroll ?? 0;
    const rememberScroll = () => { scroll = window.scrollY; };
    window.addEventListener('scroll', rememberScroll, { passive: true });
    return () => {
      current = false;
      window.removeEventListener('scroll', rememberScroll);
      const result = latestResult.current;
      if (result?.key === requestKey && !result.error) {
        catalogCache.delete(requestKey);
        catalogCache.set(requestKey, { result, scroll, fetchedAt: fetchedAt.current });
        if (catalogCache.size > 20) catalogCache.delete(catalogCache.keys().next().value!);
      }
    };
  }, [activeTag, genre, sort, requestKey, retry]);

  async function loadMore() {
    if (!listResult || (moreState?.key === requestKey && moreState.loading) || loading) return;
    const key = requestKey;
    const epoch = requestEpoch.current;
    setMoreState({ key, loading: true, error: false });
    try {
      const page = await listGames({ tag: activeTag ?? undefined, genre: genre ?? undefined, sort, size: 48, page: listResult.number + 1 });
      if (currentKey.current !== key || requestEpoch.current !== epoch) return;
      setListResult((previous) => previous?.key === key ? {
        ...page, key, error: false,
        content: [...new Map([...previous.content, ...page.content].map((game) => [game.id, game])).values()],
      } : previous);
      setMoreState({ key, loading: false, error: false });
    } catch {
      if (currentKey.current === key && requestEpoch.current === epoch) setMoreState({ key, loading: false, error: true });
    }
  }

  // 태그·정렬은 카탈로그 수를 바꾸지 않는다. 페이지 길이가 아닌 전체 건수를 따로 읽는다.
  useEffect(() => {
    let current = true;
    const scope = genre ?? 'all';
    listGames({ genre: genre ?? undefined, size: 1 })
      .then((page) => {
        if (current && Number.isInteger(page.totalElements) && page.totalElements >= 0) {
          setCatalogCounts((counts) => ({ ...counts, [scope]: page.totalElements }));
        }
      })
      .catch(() => { /* 실패 시 마지막 확인 값 또는 초기 HTML을 유지한다. */ });
    return () => { current = false; };
  }, [genre]);

  // 필터가 걸리면 큐레이션 행 대신 그리드만 노출
  const showCollections = useMemo(
    () => !activeTag && !genre && !explicitSort,
    [activeTag, genre, explicitSort],
  );

  // 무필터 기본 화면은 장르 섹션으로 그룹핑해 카테고리를 명확히 보여준다
  const genreSections = useMemo(() => {
    if (activeTag || genre || explicitSort) return null;
    const byGenre = new Map<GameGenre, GameSummary[]>();
    games.forEach((g) => {
      const list = byGenre.get(g.genre) ?? [];
      list.push(g);
      byGenre.set(g.genre, list);
    });
    return GENRE_ORDER.filter((key) => byGenre.has(key)).map((key) => ({
      key,
      games: byGenre.get(key)!,
    }));
  }, [activeTag, genre, explicitSort, games]);

  const seoSub = genre ? `/games/genre/${genreSlug(genre)}` : '';
  // 광고 문맥 — 배너와 목록 끝 지면이 같은 값이라 결정 한 번으로 묶인다
  const adContext = genre ? `game:${genreSlug(genre)}` : '';
  const catalogCount = catalogCounts[genre ?? 'all'];
  const meta = genre ? genreMeta(lang, genre, [], catalogCount ?? null) : hubMeta(lang, catalogCount);
  const canonical = gameUrl(lang, seoSub);
  useSeo({
    // 같은 주소의 초기 메타는 유지하고, SPA 전환에서는 건수 없는 새 주소 메타를 쓴다.
    title: catalogCount === undefined && document.querySelector<HTMLLinkElement>('link[rel="canonical"]')?.href === canonical
      ? '' : meta.title,
    description: meta.description,
    canonical,
    lang,
    alternates: hreflangAlternates(seoSub),
    jsonLd: [
      collectionPageJsonLd(lang, meta, canonical),
      ...(!loading && !error && games.length > 0 ? [itemListJsonLd(lang, games.slice(0, 30))] : []),
      ...(genre
        ? [
            breadcrumbJsonLd(lang, [
              { name: lang === 'en' ? 'Games' : '게임', url: gameUrl(lang) },
              { name: meta.heading, url: canonical },
            ]),
          ]
        : []),
    ],
  });

  function switchLang(next: GameLang) {
    // iframe 게임(public/games/lib/i18n.js)이 같은 localStorage 키를 읽는다
    setGameLang(next);
    const sub = genre
      ? `/games/genre/${genreSlug(genre)}`
      : pathname.endsWith('/games')
        ? '/games'
        : '';
    navigate(`${gamePath(next, sub)}${searchParams.size ? `?${searchParams}` : ''}`);
  }

  return (
    <>
      {/* 머리띠는 컨테이너 **밖**에 둔다 — 안에 넣으면 max-width 에 갇혀 전폭이 아니게 된다.
          메뉴는 비운다: 게임 안의 이동은 아래 툴바가 맡고, 게임 호스트에서는 같은 경로가
          다른 화면을 가리키므로 링크를 섞으면 어긋난다. */}
      <GameGNB lang={lang} />
      <div className="game-home games-catalog kh-arcade">
      {/* 내 찜 진입 — 상세 페이지 topbar 와 같은 자리 (ADR-0074) */}
      <div className="games-topbar">
        <Link className="games-favorites-link" to={lang === 'en' ? '/en/favorites' : '/favorites'} viewTransition>
          {lang === 'en' ? 'My favorites' : '내 찜'}
        </Link>
      </div>
      <header className="games-header">
        <h1 className="games-title">
          {meta.heading}
          <span className="games-lang-toggle gh-lang" role="group" aria-label="Language">
            {(['ko', 'en'] as GameLang[]).map((key) => (
              <button
                key={key}
                aria-pressed={lang === key}
                className={`games-lang-btn gh-lang-btn ${lang === key ? 'active' : ''}`}
                onClick={() => switchLang(key)}
              >
                {key === 'ko' ? '한' : 'EN'}
              </button>
            ))}
          </span>
        </h1>
        <p className="games-subtitle">{gameHubIntro(lang)}</p>
      </header>

      {/* 내기용 게임 진입 — 목록 맨 위. 전에는 「순서 정하기」 장르 안에서만 버튼이 보여서,
          그 장르에 이미 들어간 사람만 이 기능을 알 수 있었다. 얇은 한 줄로 두는 이유는
          이 위에 이미 제목·부제·기록 레일·광고가 쌓여 첫 게임 카드가 밀리기 때문이다. */}
      <Link className="games-party-entry" to={gamePath(lang, '/party')}>
        <span className="games-party-entry-title">
          {lang === 'en' ? 'Settle a bet' : '내기용 게임'}
        </span>
        <span className="games-party-entry-desc">
          {lang === 'en'
            ? 'Invite friends by link, pick a game, one round decides.'
            : '방을 만들고 링크로 친구를 초대하세요.'}
        </span>
        <span aria-hidden="true">→</span>
      </Link>

      {/* 기록이 있는 게임이 하나도 없으면 스스로 아무것도 그리지 않는다 */}
      <LeaderboardRail lang={lang} />

      <HouseBanner placementKey="game-list-banner" contextKey={adContext} />

      <form className="games-catalog-search" role="search" onSubmit={(event) => {
        event.preventDefault();
        const query = searchInput.current?.value.trim() ?? '';
        if (!query) { searchInput.current?.focus(); return; }
        const href = unifiedSearchHref(query, 'game');
        if (/^https?:/.test(href)) window.location.assign(href);
        else navigate(href);
      }}>
        <label htmlFor="catalog-game-search">{lang === 'en' ? 'Search games' : '게임 검색'}</label>
        <div>
          <input id="catalog-game-search" ref={searchInput} type="search" placeholder={lang === 'en' ? 'Game name or keyword' : '게임 이름이나 검색어'} />
          <button className="games-sort-btn" type="submit">{lang === 'en' ? 'Search' : '검색'}</button>
        </div>
      </form>

      <div className="games-toolbar" role="toolbar" aria-label={L.filterLabel}>
        <div className="games-sorts gh-chips">
          {SORTS.map((s) => (
            <button
              key={s.key}
              className={`gh-chip games-sort-btn ${sort === s.key ? 'active' : ''}`}
              aria-pressed={sort === s.key}
              onClick={() => setFilter('sort', s.key)}
            >
              {s.label}
            </button>
          ))}
        </div>
        {/* 장르는 링크 — 크롤러가 장르 랜딩 페이지를 따라갈 수 있어야 한다 (버튼은 못 따라감) */}
        <nav className="games-genres gh-chips gh-chips--scroll" aria-label={L.genreLabel}>
          <Link
            className={`gh-chip game-genre-btn ${genre === null ? 'active' : ''}`}
            to={`${gamePath(lang, HUB_SUB)}${searchParams.size ? `?${searchParams}` : ''}`}
          >
            {L.all}
          </Link>
          {GENRES.map((key) => (
            <Link
              key={key}
              className={`gh-chip game-genre-btn ${genre === key ? 'active' : ''}`}
              to={`${genre === key ? gamePath(lang, HUB_SUB) : gamePath(lang, `/games/genre/${genreSlug(key)}`)}${searchParams.size ? `?${searchParams}` : ''}`}
            >
              {genreLabel(key, lang)}
            </Link>
          ))}
        </nav>
        <div className="games-tags gh-chips gh-chips--scroll">
          <button
            className={`gh-chip game-tag-filter ${activeTag === null ? 'active' : ''}`}
            aria-pressed={activeTag === null}
            onClick={() => setFilter('tag', null)}
          >
            {L.all}
          </button>
          {tags.map((tag) => (
            <button
              key={tag.slug}
              className={`gh-chip game-tag-filter ${activeTag === tag.slug ? 'active' : ''}`}
              aria-pressed={activeTag === tag.slug}
              onClick={() => setFilter('tag', activeTag === tag.slug ? null : tag.slug)}
            >
              {tag.name}
            </button>
          ))}
        </div>
      </div>

      {hasFilters && <div className="games-active-filters" role="group" aria-label={lang === 'en' ? 'Active filters' : '선택한 조건'}>
        <span>{lang === 'en' ? 'Active filters' : '선택한 조건'}</span>
        {genre && <Link className="gh-chip" to={`${gamePath(lang, HUB_SUB)}${searchParams.size ? `?${searchParams}` : ''}`} aria-label={`${genreLabel(genre, lang)} ${lang === 'en' ? '— remove genre' : '장르 해제'}`}>{genreLabel(genre, lang)} <span aria-hidden="true">×</span></Link>}
        {activeTag && <button className="gh-chip" onClick={() => setFilter('tag', null)} aria-label={`${activeTag} ${lang === 'en' ? '— remove tag' : '태그 해제'}`}>#{activeTag} <span aria-hidden="true">×</span></button>}
        {explicitSort && <button className="gh-chip" onClick={() => setFilter('sort', null)} aria-label={lang === 'en' ? 'Reset sort' : '정렬 해제'}>{lang === 'en' ? 'Sort: ' : '정렬: '}{SORTS.find((item) => item.key === sort)?.label} <span aria-hidden="true">×</span></button>}
        <button className="games-sort-btn" onClick={clearFilters}>{lang === 'en' ? 'Clear all filters' : '조건 모두 해제'}</button>
      </div>}

      {showCollections &&
        collections.map((collection) => (
          <section key={collection.slug} className="games-collection" aria-label={collection.title}>
            <h2 className="games-collection-title">{collection.title}</h2>
            <div className="gh-tiles gh-tiles--catalog gh-tiles--feed">
              {collection.games.map((game) => (
                <CatalogTile key={game.slug} game={game} lang={lang} />
              ))}
            </div>
          </section>
        ))}

      {/* 캡슐 기계 — 추천 줄 아래, 전체 목록 위. 지금 보이는 목록(정렬 · 장르 · 태그가 걸린 그대로)에서 하나를 뽑는다.
          첫 화면은 제목과 추천 줄에 내주고 낮은 띠로 둔다 */}
      {games.length > 0 && (
        <div className="games-draw">
          <DrawPanel<GameSummary>
            compact
            device="capsule"
            lang={lang}
            label={lang === 'en' ? 'Pick one from this list' : '이 목록에서 게임 뽑기'}
            headline={lang === 'en' ? 'Turn the handle to get a game' : '캡슐을 뽑아 게임을 골라 보세요'}
            items={games}
            describe={(g) => gameCard(g, lang)}
            group={(g) => g.genre}
            caption={[activeTag ? `#${activeTag}` : genre ? genreLabel(genre, lang) : L.allGames, `${games.length}${lang === 'en' ? '' : '종'}`]}
            goLabel={lang === 'en' ? 'Play' : '플레이'}
            againLabel={lang === 'en' ? 'Pick another' : '다른 게임 뽑기'}
            aside={(g) => <FavoriteButton type="GAME" targetKey={g.slug} lang={lang} />}
            onGo={(g) => navigate(gamePath(lang, `/games/${g.slug}`), { state: gameReturnState(location) })}
          />
        </div>
      )}

      <section className="games-all" aria-label={L.allLabel} aria-busy={loading}>
        {loading && <p className="games-status">{L.loading}</p>}
        {error && <div role="alert"><p className="games-status">{L.error}</p><button className="games-sort-btn" onClick={() => { catalogCache.delete(requestKey); setListResult(null); setRetry((value) => value + 1); }}>{lang === 'en' ? 'Try again' : '다시 불러오기'}</button></div>}
        {!loading && !error && games.length === 0 && <div className="games-empty"><p className="games-status">{L.empty}</p>{hasFilters && <button className="games-sort-btn" onClick={clearFilters}>{lang === 'en' ? 'Show all games' : '전체 게임 보기'}</button>}</div>}

        {genreSections
          ? genreSections.map((section) => (
              <div key={section.key} className="games-genre-section">
                <h2 className="games-collection-title">
                  <Link to={gamePath(lang, `/games/genre/${genreSlug(section.key)}`)}>
                    {genreLabel(section.key, lang)}
                  </Link>
                  <span className="games-genre-count">{section.games.length}</span>
                  {section.key === PARTY_GENRE && partyPool.length > 0 && (
                    <button className="games-party-btn" onClick={() => navigate(gamePath(lang, '/draw'))}>
                      🎲 {lang === 'en' ? 'Random Race' : '랜덤레이스'}
                    </button>
                  )}
                </h2>
                <div className="gh-tiles gh-tiles--catalog gh-tiles--feed">
                  {section.games.map((game) => (
                    <CatalogTile key={game.slug} game={game} lang={lang} />
                  ))}
                </div>
              </div>
            ))
          : (
            <>
              <h2 className="games-collection-title">
                {activeTag ? `#${activeTag}` : genre ? genreLabel(genre, lang) : SORTS.find(item => item.key === sort)?.label}
                {genre === PARTY_GENRE && partyPool.length > 0 && (
                  <button className="games-party-btn" onClick={() => navigate(gamePath(lang, '/draw'))}>
                    🎲 {lang === 'en' ? 'Random Race' : '랜덤레이스'}
                  </button>
                )}
              </h2>
              <div className="gh-tiles gh-tiles--catalog gh-tiles--feed">
                {games.map((game) => (
                  <CatalogTile key={game.slug} game={game} lang={lang} />
                ))}
              </div>
            </>
          )}
        {!loading && !error && listResult && <p role="status" className="games-status">{games.length} / {listResult.totalElements}{lang === 'en' ? ' games' : '개'}</p>}
        {moreState?.key === requestKey && moreState.error && <p role="alert">{L.error}</p>}
        {!loading && !error && listResult && listResult.number + 1 < listResult.totalPages && (
          <button className="games-sort-btn" onClick={loadMore} disabled={moreState?.key === requestKey && moreState.loading}>
            {moreState?.key === requestKey && moreState.loading ? L.loading : lang === 'en' ? 'Load more' : '더 보기'}
          </button>
        )}
      </section>

      {genre && <GameDiscoveryLinks lang={lang} />}

      {/* 목록 끝 소개 — 게임 홈과 같은 글이다 */}
      {!genre && <GameHubGuide lang={lang} />}

      {/* 목록 끝. 게임 프레임(iframe) 안에는 두지 않는다 — 조작 방해이자 정책 위반 (ADR-0076) */}
      <AdSlot placement="game-hub-end" contextKey={adContext} shape="horizontal" minHeight={90} />

      <Footer lang={lang} />
      </div>
    </>
  );
}
