import { useQuery } from '@tanstack/react-query';
import { useMemo, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { fetchFavorites, type FavoriteTargetType } from '../../api/wishlistApi';
import { CollectionBar, MoveToCollection } from './FavoriteCollections';
import CollectionShareBar from './CollectionShareBar';
import { track } from '../../analytics/tracker';
import { newViewId } from '../../analytics/identity';
import { useCollections, type CollectionFilter } from './useCollections';
import { buildLoginHref, isLoggedIn } from '../../auth/auth';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { useSeo } from '../../seo/useSeo';
import FavoriteButton from './FavoriteButton';
import FavoriteCardItem from './FavoriteCardItem';
import { hydrate, type FavoriteCard } from './favoriteCards';
import Footer from '../Footer';
import './FavoritesPage.css';

const HOST_TYPE: Record<string, FavoriteTargetType> = {
  game: 'GAME',
  place: 'ATTRACTION',
  blog: 'BLOG_POST',
};

const TAB_TYPES: FavoriteTargetType[] = ['GAME', 'ATTRACTION', 'BLOG_POST', 'PRODUCT'];

const TYPE_LABELS_KO: Record<FavoriteTargetType, string> = {
  GAME: '게임',
  ATTRACTION: '관광지',
  BLOG_POST: '블로그 글',
  PRODUCT: '상품',
};

/** 종류마다 조사가 달라 문장째 둔다 */
const EMPTY_KO: Record<FavoriteTargetType, string> = {
  GAME: '찜한 게임이 없습니다. 하트를 눌러 담아 보세요.',
  ATTRACTION: '찜한 관광지가 없습니다. 하트를 눌러 담아 보세요.',
  BLOG_POST: '찜한 글이 없습니다. 하트를 눌러 담아 보세요.',
  PRODUCT: '찜한 상품이 없습니다. 하트를 눌러 담아 보세요.',
};

const TYPE_LABELS_EN: Record<FavoriteTargetType, string> = {
  GAME: 'Games',
  ATTRACTION: 'Attractions',
  BLOG_POST: 'Blog posts',
  PRODUCT: 'Products',
};

function useFavoriteCards(type: FavoriteTargetType, filter: CollectionFilter, enabled: boolean) {
  const scope = filter.kind === 'one' ? filter.id : filter.kind;
  return useQuery({
    queryKey: ['favorites', 'list', type, scope],
    queryFn: async () => {
      const page = await fetchFavorites({
        type,
        size: 100,
        collectionId: filter.kind === 'one' ? filter.id : undefined,
        unclassified: filter.kind === 'unclassified',
      });
      const hydrated = await Promise.all(page.items.map((item) => hydrate(type, item.targetKey)));
      // 소속은 찜 레코드가 알고 대상 서비스는 모른다 — 하이드레이션 결과에 얹는다
      const cards = hydrated
        .map((card, i) => (card ? { ...card, collectionId: page.items[i].collectionId } : null))
        .filter((card): card is FavoriteCard => card !== null);
      return { cards, missing: page.items.length - cards.length, totalCount: page.totalCount, loadedCount: page.items.length };
    },
    enabled,
  });
}

export default function FavoritesPage() {
  useHeritageSurface();
  const { pathname } = useLocation();
  const lang = pathname.startsWith('/en') ? 'en' : 'ko';
  const subdomain = window.location.hostname.split('.')[0];
  const hostType: FavoriteTargetType | null = HOST_TYPE[subdomain] ?? null;
  const [search, setSearch] = useState('');
  const [sort, setSort] = useState('saved');
  const [tab, setTab] = useState<FavoriteTargetType>(hostType ?? 'GAME');
  const type = hostType ?? tab;
  const loggedIn = isLoggedIn();
  const labels = lang === 'en' ? TYPE_LABELS_EN : TYPE_LABELS_KO;

  // 묶음은 관광지에만 (ADR-0080 §4) — 게임·블로그 글을 여행 묶음에 넣을 이유가 없다
  const grouped = type === 'ATTRACTION';
  const [filter, setFilter] = useState<CollectionFilter>({ kind: 'all' });
  const collections = useCollections(loggedIn && grouped);
  const cards = useFavoriteCards(type, grouped ? filter : { kind: 'all' }, loggedIn);
  const visibleCards = useMemo(() => {
    const query = search.trim().toLocaleLowerCase(lang);
    const result = (cards.data?.cards ?? []).filter((card) =>
      `${card.title} ${card.meta}`.toLocaleLowerCase(lang).includes(query),
    );
    return sort === 'name'
      ? [...result].sort((a, b) => a.title.localeCompare(b.title, lang))
      : result;
  }, [cards.data, search, sort, lang]);
  const sharedCollection =
    filter.kind === 'one' ? collections.data?.find((c) => c.id === filter.id) : undefined;
  // 묶음 칩을 바꿀 때마다 새 view — 같은 view 안에서는 중복 키가 두 번째 공유를 버린다
  const filterScope = filter.kind === 'one' ? `one:${filter.id}` : filter.kind;
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const viewId = useMemo(() => newViewId(), [filterScope]);

  useSeo({
    title: lang === 'en' ? 'My favorites' : '내 찜',
    lang,
    noindex: true, // 개인 화면 — 색인 대상 아님
  });

  return (
    <div className={`favorites-page${subdomain === 'game' ? ' kh-arcade' : ''}`}>
      <header className="favorites-head kh-section-head">
        <h1 className="favorites-title">
          {lang === 'en' ? 'My favorites' : '내 찜'}
          {hostType && <span className="favorites-scope kh-mono">{labels[hostType]}</span>}
        </h1>
      </header>

      {/* 호스트가 정해지지 않은 apex/개발 환경에서만 타입 탭을 보인다 */}
      {!hostType && (
        <nav className="favorites-tabs" aria-label={lang === 'en' ? 'Favorite types' : '찜 종류'}>
          {TAB_TYPES.map((t) => (
            <button
              key={t}
              type="button"
              className={`favorites-tab${tab === t ? ' is-active' : ''}`}
              aria-pressed={tab === t}
              onClick={() => { if (tab !== t) setSearch(''); setTab(t); }}
            >
              {labels[t]}
            </button>
          ))}
        </nav>
      )}

      {loggedIn && grouped && collections.data && (
        <CollectionBar
          collections={collections.data}
          filter={filter}
          onChange={(next) => { setFilter(next); setSearch(''); }}
          lang={lang}
        />
      )}

      {loggedIn && grouped && collections.isError && (
        <div className="favorites-status" role="alert">
          <p>{lang === 'en' ? 'Could not load collections.' : '여행 묶음을 불러오지 못했습니다.'}</p>
          <button type="button" className="favorites-retry" disabled={collections.isFetching}
            onClick={() => void collections.refetch()}>
            {lang === 'en' ? 'Retry collections' : '여행 묶음 다시 불러오기'}
          </button>
        </div>
      )}

      {/* 공유는 묶음 하나를 골랐을 때만 — 「전체」·「미분류」는 공유 단위가 아니다 (ADR-0107) */}
      {loggedIn && grouped && filter.kind === 'one' && sharedCollection && (
        <CollectionShareBar
          key={sharedCollection.id}
          collection={sharedCollection}
          lang={lang}
          onShare={(channel) =>
            // 묶음 id 는 싣지 않는다 — 공유 기록은 collection_share 가 갖는다
            track(
              'CLICK',
              {
                entityType: 'PAGE',
                entityId: 'favorites',
                screenType: 'FAVORITES',
                sectionId: 'SHARE',
                payload: { kind: 'collection', channel },
              },
              viewId,
            )
          }
        />
      )}

      {!loggedIn && (
        <p className="favorites-status">
          {lang === 'en' ? 'Sign in to see what you saved. ' : '로그인하면 찜한 것을 모아볼 수 있습니다. '}
          <a className="favorites-login" href={buildLoginHref()}>
            {lang === 'en' ? 'Sign in' : '로그인'}
          </a>
        </p>
      )}

      {loggedIn && cards.isLoading && (
        <p className="favorites-status">{lang === 'en' ? 'Loading…' : '불러오는 중…'}</p>
      )}

      {loggedIn && cards.isError && (
        <div className="favorites-status" role="alert">
          <p>{lang === 'en' ? 'Could not load favorites.' : '찜 목록을 불러오지 못했습니다.'}</p>
          <button type="button" className="favorites-retry" disabled={cards.isFetching}
            onClick={() => void cards.refetch()}>
            {lang === 'en' ? 'Retry favorites' : '찜 목록 다시 불러오기'}
          </button>
        </div>
      )}

      {loggedIn && cards.data && cards.data.cards.length > 0 && (
        <section className="favorites-tools" aria-label={lang === 'en' ? 'Find saved items' : '찜한 항목 찾기'}>
          <label className="favorites-field">
            <span>{lang === 'en' ? 'Search loaded items' : '불러온 항목 검색'}</span>
            <input type="search" value={search} onChange={(event) => setSearch(event.target.value)}
              placeholder={lang === 'en' ? 'Name or description' : '이름 또는 설명'} />
          </label>
          <label className="favorites-field">
            <span>{lang === 'en' ? 'Sort' : '정렬'}</span>
            <select value={sort} onChange={(event) => setSort(event.target.value)}>
              <option value="saved">{lang === 'en' ? 'Saved order' : '저장된 순서'}</option>
              <option value="name">{lang === 'en' ? 'Name' : '이름순'}</option>
            </select>
          </label>
          {search && <button type="button" className="favorites-tab" onClick={() => setSearch('')}>
            {lang === 'en' ? 'Clear search' : '검색 지우기'}
          </button>}
          <p className="favorites-results" role="status">
            {lang === 'en'
              ? `${visibleCards.length} of ${cards.data.cards.length} loaded items · ${cards.data.totalCount} saved`
              : `불러온 ${cards.data.cards.length}개 중 ${visibleCards.length}개 표시 · 저장된 항목 ${cards.data.totalCount}개`}
          </p>
          {cards.data.totalCount > cards.data.loadedCount && <p className="favorites-results">
            {lang === 'en' ? 'Search and sort apply only to the items loaded in this list (up to 100).'
              : '검색과 정렬은 현재 목록에서 불러온 항목(최대 100개)에만 적용됩니다.'}
          </p>}
        </section>
      )}

      {loggedIn && cards.data && cards.data.cards.length > 0 && visibleCards.length === 0 && (
        <p className="favorites-status" role="status">
          {lang === 'en' ? 'No loaded items match your search.' : '불러온 항목 중 검색 결과가 없습니다.'}
        </p>
      )}

      {loggedIn && cards.data && cards.data.loadedCount === 0 && !cards.isError && (
        <p className="favorites-status">
          {lang === 'en'
            ? `No saved ${labels[type].toLowerCase()} yet — tap the heart to save one.`
            : grouped && filter.kind !== 'all'
              ? '이 묶음에 담긴 관광지가 없습니다.'
              : EMPTY_KO[type]}
        </p>
      )}

      {loggedIn && cards.data && visibleCards.length > 0 && (
        <ul className="favorites-grid">
          {visibleCards.map((card) => (
            <FavoriteCardItem key={card.targetKey} card={card}>
              {grouped && collections.data && (
                <MoveToCollection
                  type={type}
                  targetKey={card.targetKey}
                  current={card.collectionId ?? null}
                  collections={collections.data}
                  lang={lang}
                />
              )}
              <FavoriteButton type={type} targetKey={card.targetKey} compact />
            </FavoriteCardItem>
          ))}
        </ul>
      )}

      {loggedIn && cards.data && cards.data.missing > 0 && !cards.isError && (
        <p className="favorites-note kh-mono">
          {lang === 'en'
            ? `${cards.data.missing} saved item(s) could not be loaded.`
            : `${cards.data.missing}개 항목을 불러오지 못했습니다.`}
          {' '}<button type="button" className="favorites-retry" disabled={cards.isFetching}
            onClick={() => void cards.refetch()}>
            {lang === 'en' ? 'Retry missing items' : '불러오지 못한 항목 다시 시도'}
          </button>
        </p>
      )}

      <Footer />
    </div>
  );
}
