import { useMemo, useRef, type FormEvent } from 'react';
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { CalendarDays, ChevronRight, Clock3, Flame, Gamepad2, Search, Sparkles } from 'lucide-react';
import {
  displayTitle,
  genreLabel,
  listGames,
  setGameLang,
  type GameGenre,
  type GameLang,
  type GameSummary,
} from '../../api/gameApi';
import {
  collectionPageJsonLd,
  gameHubHero,
  gamePath,
  gameUrl,
  genreSlug,
  hreflangAlternates,
  hubMeta,
  itemListJsonLd,
} from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { unifiedSearchHref } from '../../shell/serviceHref';
import DrawPanel from '../../components/draw/DrawPanel';
import { gameCard } from '../../components/draw/drawCards';
import FavoriteButton from '../../components/favorite/FavoriteButton';
import Footer from '../../components/Footer';
import AdSlot from '../../components/ads/AdSlot';
import GameFeed from './GameFeed';
import GameGNB from './GameGNB';
import GameHubGuide from './GameHubGuide';
import GameTile, { TileStats } from './GameTile';
import HouseBanner from './HouseBanner';
import { readRecentPlays } from './recentPlays';
import { gameReturnState } from './gameReturn';
import { todaysGame } from './todaysGame';
import controllerArt from '../../assets/art/game/controller.webp';
import trophyArt from '../../assets/art/game/trophy.webp';
import sceneArt from '../../assets/art/game/scene.webp';
import actionIcon from '../../assets/art/game/genre-action.webp';
import puzzleIcon from '../../assets/art/game/genre-puzzle.webp';
import strategyIcon from '../../assets/art/game/genre-strategy.webp';
import rpgIcon from '../../assets/art/game/genre-rpg.webp';
import arcadeIcon from '../../assets/art/game/genre-arcade.webp';
import casualIcon from '../../assets/art/game/genre-casual.webp';
import versusIcon from '../../assets/art/game/genre-versus.webp';
import defenseIcon from '../../assets/art/game/genre-defense.webp';
import deciderIcon from '../../assets/art/game/genre-decider.webp';
import moreIcon from '../../assets/art/game/genre-more.webp';
import './Games.css';
import './GameHome.css';

/**
 * 게임 홈 — 들어오자마자 고르거나 뽑을 수 있게 짧게 짠 첫 화면.
 * 위에서부터 소개와 검색, 이 기기에서 최근에 한 게임(기록이 있을 때), 인기 여섯, 캡슐 뽑기(낮은 띠), 오늘의 게임(한 줄), 장르, 신작, 그리고
 * 내려갈수록 이어지는 전체 목록(GameFeed) 순이다. 주소에 남는 정렬 · 태그 필터는 목록 화면(/games)이 맡는다.
 */

const TEXT = {
  ko: {
    search: '게임 검색',
    drawLabel: '게임 뽑기',
    drawHeadline: '오늘은 무슨 게임을 해볼까?',
    drawCaption: '전체 게임',
    count: (n: number) => `${n}종`,
    play: '플레이',
    again: '다른 게임 뽑기',
    today: '오늘의 게임',
    random: '랜덤 게임',
    randomDesc: '순서 정하기 · 추첨 · 내기',
    top: '인기 게임 TOP 6',
    genres: '장르별 게임',
    fresh: '신작 게임',
    recent: '최근 플레이한 게임',
    history: '플레이 기록',
    more: '전체보기',
    moreGenres: '더보기',
    loading: '불러오는 중…',
    error: '게임 목록을 불러오지 못했습니다.',
    retry: '다시 불러오기',
    banner: '지금 많이 플레이하는 게임',
    bannerDesc: '다른 사용자들이 즐기는 인기 게임 모음',
    closing: ['언제든, 가볍게, 재미있게', '지금 바로 플레이하세요!'],
  },
  en: {
    search: 'Search games',
    drawLabel: 'Pick a game',
    drawHeadline: 'What shall we play today?',
    drawCaption: 'All games',
    count: (n: number) => `${n}`,
    play: 'Play',
    again: 'Pick another',
    today: 'Game of the day',
    random: 'Decision games',
    randomDesc: 'Decide an order, draw a name, settle a bet',
    top: 'Top 6 games',
    genres: 'Games by genre',
    fresh: 'New games',
    recent: 'Recently played',
    history: 'Play history',
    more: 'View all',
    moreGenres: 'More',
    loading: 'Loading…',
    error: 'Could not load the game list.',
    retry: 'Try again',
    banner: 'Most played right now',
    bannerDesc: 'Games other players are enjoying',
    closing: ['Anytime, light and fun', 'Play right now!'],
  },
} as const;

/** 장르 칸 — 시안의 순서를 따르고, 우리 장르에 없는 칸 자리에는 「순서 정하기」가 선다 */
const GENRE_TILES: ReadonlyArray<{ genre: GameGenre; icon: string }> = [
  { genre: 'ACTION', icon: actionIcon },
  { genre: 'PUZZLE', icon: puzzleIcon },
  { genre: 'STRATEGY', icon: strategyIcon },
  { genre: 'RPG', icon: rpgIcon },
  { genre: 'ARCADE', icon: arcadeIcon },
  { genre: 'CASUAL', icon: casualIcon },
  { genre: 'VERSUS', icon: versusIcon },
  { genre: 'DEFENSE', icon: defenseIcon },
  { genre: 'DECIDER', icon: deciderIcon },
];

const STALE = 5 * 60_000;
const TOP_COUNT = 6;
const FRESH_COUNT = 6;
const RECENT_COUNT = 6;
/** 뽑기에 담는 수 — 인기순으로 받은 한 장이 「인기 여섯」과 캡슐 기계를 함께 채운다 */
const POOL_SIZE = 100;

export default function GameHomePage() {
  useHeritageSurface();
  const location = useLocation();
  const { pathname, search } = location;
  const navigate = useNavigate();
  const lang: GameLang = pathname === '/en' || pathname.startsWith('/en/') ? 'en' : 'ko';
  const T = TEXT[lang];
  const hero = gameHubHero(lang);
  const searchInput = useRef<HTMLInputElement>(null);

  const popular = useQuery({
    queryKey: ['games', 'home', 'trending'],
    queryFn: () => listGames({ sort: 'trending', size: POOL_SIZE }),
    staleTime: STALE,
  });
  const fresh = useQuery({
    queryKey: ['games', 'home', 'new'],
    queryFn: () => listGames({ sort: 'new', size: FRESH_COUNT }),
    staleTime: STALE,
  });
  const pool = popular.data?.content ?? null;
  const top = pool?.slice(0, TOP_COUNT) ?? [];
  const freshGames = fresh.data?.content ?? [];
  const recent = useMemo(() => readRecentPlays().slice(0, RECENT_COUNT), []);
  const today = useMemo(() => (pool ? todaysGame(pool) : null), [pool]);

  const count = popular.data?.totalElements;
  const meta = hubMeta(lang, count);
  const canonical = gameUrl(lang);
  useSeo({
    // 같은 주소의 초기 메타는 유지하고, 건수를 알게 되면 그 값으로 바꾼다
    title: count === undefined && document.querySelector<HTMLLinkElement>('link[rel="canonical"]')?.href === canonical ? '' : meta.title,
    description: meta.description,
    canonical,
    lang,
    alternates: hreflangAlternates(''),
    jsonLd: [collectionPageJsonLd(lang, meta, canonical), ...(pool && pool.length > 0 ? [itemListJsonLd(lang, pool.slice(0, 30))] : [])],
  });

  // 예전에는 이 주소에서 정렬 · 태그를 걸었다 — 그 주소로 들어오면 목록 화면으로 넘긴다
  const params = new URLSearchParams(search);
  if (params.has('tag') || params.has('sort')) {
    return <Navigate to={`${gamePath(lang, '/games')}${search}`} replace />;
  }

  // 통합 검색의 게임 결과로 보낸다 — 빈 값이면 보내지 않고 입력란을 가리킨다
  const submitSearch = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const q = searchInput.current?.value.trim() ?? '';
    if (q === '') {
      searchInput.current?.focus();
      return;
    }
    const href = unifiedSearchHref(q, 'game');
    if (/^https?:/.test(href)) window.location.assign(href);
    else void navigate(href);
  };

  const switchLang = (next: GameLang) => {
    // iframe 게임(public/games/lib/i18n.js)이 같은 localStorage 키를 읽는다
    setGameLang(next);
    void navigate(gamePath(next));
  };

  const browse = gamePath(lang, '/games');

  return (
    <>
      <GameGNB lang={lang} />
      <div className="game-home">
        <header className="gh-hero">
          <div className="gh-lang" role="group" aria-label="Language">
            {(['ko', 'en'] as GameLang[]).map((key) => (
              <button key={key} type="button" className="gh-lang-btn" aria-pressed={lang === key} onClick={() => switchLang(key)}>
                {key === 'ko' ? '한' : 'EN'}
              </button>
            ))}
          </div>
          <h1 className="gh-hero-title">
            <span className="gh-hero-eyebrow">{hero.eyebrow}</span>{' '}
            <span className="gh-hero-main">
              {hero.lines[0]}{' '}
              <br />
              {hero.lines[1]} <em>{hero.accent}</em>
            </span>
          </h1>
          <p className="gh-hero-lead">{hero.lead}</p>
          <img className="gh-hero-art" src={controllerArt} alt="" width={450} height={438} decoding="async" />
          <form className="gh-search" role="search" onSubmit={submitSearch}>
            <Search size={20} aria-hidden="true" />
            <input
              ref={searchInput}
              type="search"
              name="q"
              placeholder={hero.searchPlaceholder}
              aria-label={T.search}
              autoComplete="off"
              enterKeyHint="search"
            />
          </form>
        </header>

        {recent.length > 0 && (
          <section className="gh-section gh-panel" aria-labelledby="gh-recent-title">
            <div className="gh-head">
              <h2 id="gh-recent-title">
                <Clock3 className="gh-head-icon" size={22} aria-hidden="true" />
                {T.recent}
              </h2>
              <Link className="gh-more" to={gamePath(lang, '/history')}>
                {T.history}
                <ChevronRight size={16} aria-hidden="true" />
              </Link>
            </div>
            <ul className="gh-tiles gh-tiles--recent">
              {recent.map((play) => (
                <li key={play.slug}>
                  <GameTile game={play} lang={lang} overlay />
                </li>
              ))}
            </ul>
          </section>
        )}

        <section className="gh-section" aria-labelledby="gh-top-title" aria-busy={popular.isPending}>
          <div className="gh-head">
            <h2 id="gh-top-title">
              <Flame className="gh-head-icon gh-head-icon--hot" size={22} aria-hidden="true" />
              {T.top}
            </h2>
            <Link className="gh-more" to={`${browse}?sort=trending`}>
              {T.more}
              <ChevronRight size={16} aria-hidden="true" />
            </Link>
          </div>
          {popular.isPending && <p className="games-status">{T.loading}</p>}
          {popular.isError && (
            <div role="alert">
              <p className="games-status">{T.error}</p>
              <button type="button" className="games-sort-btn" onClick={() => void popular.refetch()}>
                {T.retry}
              </button>
            </div>
          )}
          <ul className="gh-tiles gh-tiles--top">
            {top.map((game) => (
              <li key={game.slug}>
                <GameTile game={game} lang={lang} corner={genreLabel(game.genre, lang)} meta={<TileStats game={game} lang={lang} />} />
              </li>
            ))}
          </ul>
        </section>

        {/* 캡슐 뽑기 — 인기 줄 아래에 낮은 띠로 둔다. 첫 화면은 소개와 인기 게임에 내준다 */}
        <div className="gh-draw">
          <DrawPanel<GameSummary>
            compact
            device="capsule"
            lang={lang}
            label={T.drawLabel}
            headline={T.drawHeadline}
            cta={T.drawLabel}
            items={pool}
            error={popular.isError}
            describe={(g) => gameCard(g, lang)}
            group={(g) => g.genre}
            caption={[T.drawCaption, T.count(pool?.length ?? 0)]}
            goLabel={T.play}
            againLabel={T.again}
            aside={(g) => <FavoriteButton type="GAME" targetKey={g.slug} lang={lang} />}
            onGo={(g) => void navigate(gamePath(lang, `/games/${g.slug}`), { state: gameReturnState(location) })}
          />
        </div>

        {/* 날짜로 정해지는 한 줄 — 사람이 채우지 않아도 날마다 바뀐다 */}
        {today && (
          <Link className="gh-today" to={gamePath(lang, `/games/${today.slug}`)} state={gameReturnState(location)}>
            <CalendarDays size={20} aria-hidden="true" />
            <strong>{T.today}</strong>
            <span>
              {displayTitle(today, lang)} · {genreLabel(today.genre, lang)}
            </span>
            <ChevronRight size={18} aria-hidden="true" />
          </Link>
        )}

        <Link className="gh-random" to={gamePath(lang, `/games/genre/${genreSlug('DECIDER')}`)}>
          <img src={deciderIcon} alt="" width={120} height={120} decoding="async" />
          <strong>{T.random}</strong>
          <span>{T.randomDesc}</span>
          <ChevronRight size={18} aria-hidden="true" />
        </Link>

        <HouseBanner placementKey="game-list-banner" contextKey="" />

        <section className="gh-section gh-panel" aria-labelledby="gh-genre-title">
          <div className="gh-head">
            <h2 id="gh-genre-title">
              <Gamepad2 className="gh-head-icon" size={22} aria-hidden="true" />
              {T.genres}
            </h2>
            <Link className="gh-more" to={browse}>
              {T.more}
              <ChevronRight size={16} aria-hidden="true" />
            </Link>
          </div>
          {/* 장르는 링크 — 크롤러가 장르 화면을 따라갈 수 있어야 한다 */}
          <ul className="gh-genres">
            {GENRE_TILES.map(({ genre, icon }) => (
              <li key={genre}>
                <Link className="gh-genre" to={gamePath(lang, `/games/genre/${genreSlug(genre)}`)}>
                  <img src={icon} alt="" width={156} height={150} loading="lazy" decoding="async" />
                  <span>{genreLabel(genre, lang)}</span>
                </Link>
              </li>
            ))}
            <li>
              <Link className="gh-genre" to={browse}>
                <img src={moreIcon} alt="" width={156} height={150} loading="lazy" decoding="async" />
                <span>{T.moreGenres}</span>
              </Link>
            </li>
          </ul>
        </section>

        {freshGames.length > 0 && (
          <section className="gh-section gh-panel" aria-labelledby="gh-fresh-title">
            <div className="gh-head">
              <h2 id="gh-fresh-title">
                <Sparkles className="gh-head-icon" size={22} aria-hidden="true" />
                {T.fresh}
                <span className="gh-new" aria-hidden="true">NEW</span>
              </h2>
              <Link className="gh-more" to={`${browse}?sort=new`}>
                {T.more}
                <ChevronRight size={16} aria-hidden="true" />
              </Link>
            </div>
            <ul className="gh-tiles gh-tiles--fresh">
              {freshGames.map((game) => (
                <li key={game.slug}>
                  <GameTile game={game} lang={lang} badge="NEW" corner={genreLabel(game.genre, lang)} meta={<TileStats game={game} lang={lang} />} cta={T.play} />
                </li>
              ))}
            </ul>
          </section>
        )}



        <Link className="gh-banner" to={browse}>
          <img src={trophyArt} alt="" width={300} height={234} loading="lazy" decoding="async" />
          <span className="gh-banner-text">
            <strong>{T.banner}</strong>
            <span>{T.bannerDesc}</span>
          </span>
          <span className="gh-banner-go" aria-hidden="true">
            <ChevronRight size={20} />
          </span>
        </Link>

        <GameFeed lang={lang} />

        <GameHubGuide lang={lang} />

        {/* 목록 끝. 게임 프레임(iframe) 안에는 두지 않는다 — 조작 방해이자 정책 위반 (ADR-0076) */}
        <AdSlot placement="game-hub-end" contextKey="" shape="horizontal" minHeight={90} />

        <div className="gh-closing">
          <p className="gh-closing-brand">
            1989v <span>GAME</span>
          </p>
          <p className="gh-closing-line">
            {T.closing[0]}
            <br />
            {T.closing[1]}
          </p>
          <img src={sceneArt} alt="" width={1524} height={516} loading="lazy" decoding="async" />
        </div>

        <Footer lang={lang} />
      </div>
    </>
  );
}
