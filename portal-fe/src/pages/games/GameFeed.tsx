import { useEffect, useRef, useState } from 'react';
import { useInfiniteQuery } from '@tanstack/react-query';
import { LayoutGrid } from 'lucide-react';
import { GENRE_LABELS, genreLabel, listGames, type GameGenre, type GameLang, type GameSummary } from '../../api/gameApi';
import GameTile, { TileStats } from './GameTile';

/**
 * 게임 홈 아래의 전체 목록 — 인기순으로 시작해 내려갈수록 이어서 불러온다.
 * 위의 작은 칩으로 정렬과 장르를 바꾼다. 칩은 이 목록의 화면 상태이고 주소를 바꾸지 않는다
 * (정렬 · 장르 · 태그를 주소로 들고 다니는 화면은 「게임 찾기」다).
 */

type FeedSort = 'popular' | 'new' | 'top';

const TEXT = {
  ko: {
    title: '전체 게임',
    count: (n: number) => `${n}종`,
    sortGroup: '정렬',
    genreGroup: '장르',
    sorts: { popular: '인기', new: '신작', top: '평점' } satisfies Record<FeedSort, string>,
    all: '전체',
    popularNote: '인기순은 최근 3개월의 플레이와 찜, 평점으로 매깁니다.',
    loading: '불러오는 중…',
    error: '게임 목록을 불러오지 못했습니다.',
    retry: '다시 불러오기',
    more: '게임 더 보기',
    empty: '이 장르에는 아직 게임이 없습니다.',
  },
  en: {
    title: 'All games',
    count: (n: number) => `${n}`,
    sortGroup: 'Sort',
    genreGroup: 'Genre',
    sorts: { popular: 'Popular', new: 'New', top: 'Top rated' } satisfies Record<FeedSort, string>,
    all: 'All',
    popularNote: 'Popular ranks games by plays over the last 3 months, favorites and ratings.',
    loading: 'Loading…',
    error: 'Could not load the game list.',
    retry: 'Try again',
    more: 'More games',
    empty: 'No games in this genre yet.',
  },
} as const;

const SORTS: FeedSort[] = ['popular', 'new', 'top'];
const GENRES = Object.keys(GENRE_LABELS) as GameGenre[];
/** 한 번에 받는 수 — 좁은 화면 세 칸 여섯 줄, 넓은 화면 여섯 칸 세 줄 */
const PAGE_SIZE = 18;
const STALE = 5 * 60_000;

export default function GameFeed({ lang }: { lang: GameLang }) {
  const T = TEXT[lang];
  const [sort, setSort] = useState<FeedSort>('popular');
  const [genre, setGenre] = useState<GameGenre | null>(null);
  const feed = useInfiniteQuery({
    queryKey: ['games', 'feed', sort, genre],
    queryFn: ({ pageParam }) => listGames({ sort, genre: genre ?? undefined, page: pageParam, size: PAGE_SIZE }),
    initialPageParam: 0,
    getNextPageParam: (last) => (last.number + 1 < last.totalPages ? last.number + 1 : undefined),
    staleTime: STALE,
  });
  // 받는 사이에 순위가 바뀌면 같은 게임이 두 쪽에 걸릴 수 있다 — 먼저 온 것만 둔다
  const games = [...new Map((feed.data?.pages ?? []).flatMap((page) => page.content).map((game) => [game.id, game])).values()];
  const total = feed.data?.pages[0]?.totalElements;
  const { hasNextPage, isFetchingNextPage, fetchNextPage } = feed;

  // 「더 보기」 버튼이 화면 가까이 오면 다음 쪽을 미리 받는다. 버튼은 그대로 눌러도 된다(키보드 · 관찰자를 못 쓰는 브라우저)
  const more = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    const button = more.current;
    if (!button || !hasNextPage || typeof IntersectionObserver === 'undefined') return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting) && !isFetchingNextPage) void fetchNextPage();
      },
      { rootMargin: '600px 0px' },
    );
    observer.observe(button);
    return () => observer.disconnect();
  }, [hasNextPage, isFetchingNextPage, fetchNextPage, games.length]);

  return (
    <section className="gh-section gh-feed" aria-labelledby="gh-feed-title" aria-busy={feed.isPending}>
      <div className="gh-head">
        <h2 id="gh-feed-title">
          <LayoutGrid className="gh-head-icon" size={22} aria-hidden="true" />
          {T.title}
          {total !== undefined && <span className="gh-feed-count">{T.count(total)}</span>}
        </h2>
      </div>
      <div className="gh-chips" role="group" aria-label={T.sortGroup}>
        {SORTS.map((key) => (
          <button key={key} type="button" className="gh-chip" aria-pressed={sort === key} onClick={() => setSort(key)}>
            {T.sorts[key]}
          </button>
        ))}
      </div>
      <div className="gh-chips gh-chips--scroll" role="group" aria-label={T.genreGroup}>
        <button type="button" className="gh-chip" aria-pressed={genre === null} onClick={() => setGenre(null)}>
          {T.all}
        </button>
        {GENRES.map((key) => (
          <button key={key} type="button" className="gh-chip" aria-pressed={genre === key} onClick={() => setGenre(key)}>
            {genreLabel(key, lang)}
          </button>
        ))}
      </div>
      {sort === 'popular' && <p className="gh-feed-note">{T.popularNote}</p>}

      {feed.isPending && <p className="games-status">{T.loading}</p>}
      {feed.isError && games.length === 0 && (
        <div role="alert">
          <p className="games-status">{T.error}</p>
          <button type="button" className="games-sort-btn" onClick={() => void feed.refetch()}>
            {T.retry}
          </button>
        </div>
      )}
      {!feed.isPending && !feed.isError && games.length === 0 && <p className="games-status">{T.empty}</p>}

      <ul className="gh-tiles gh-tiles--feed">
        {games.map((game: GameSummary) => (
          <li key={game.id}>
            <GameTile game={game} lang={lang} corner={genreLabel(game.genre, lang)} meta={<TileStats game={game} lang={lang} />} />
          </li>
        ))}
      </ul>
      {/* 다음 쪽을 받다가 실패하면 받은 것은 그대로 두고 버튼으로 다시 받게 한다 */}
      {feed.isFetchNextPageError && <p role="alert" className="games-status">{T.error}</p>}
      {hasNextPage && (
        <button ref={more} type="button" className="gh-feed-more" disabled={isFetchingNextPage} onClick={() => void fetchNextPage()}>
          {isFetchingNextPage ? T.loading : T.more}
        </button>
      )}
    </section>
  );
}
