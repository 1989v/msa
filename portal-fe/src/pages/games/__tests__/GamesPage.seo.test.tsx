import { StrictMode } from 'react';
import { gameSelectionGuide } from '../../../seo/gameGuide.mjs';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useNavigate } from 'react-router-dom';
import { beforeEach, expect, it, vi } from 'vitest';
vi.mock('../../../api/gameApi', async (original) => ({ ...await original<typeof import('../../../api/gameApi')>(), listGames: vi.fn(), fetchGameTags: vi.fn(async () => [{ slug: 'quick', name: 'Quick' }]), fetchGameCollections: vi.fn(async () => []) }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface() {}, useHeritageTheme: () => ['light', () => {}] }));
vi.mock('../../../components/GNB', () => ({ default: () => null }));
vi.mock('../../../components/Footer', () => ({ default: () => null }));
vi.mock('../../../components/favorite/FavoriteButton', () => ({ default: ({ targetKey }: { targetKey: string }) => <button data-favorite={targetKey}>Favorite</button> }));
vi.mock('../LeaderboardRail', () => ({ default: () => null }));
vi.mock('../HouseBanner', () => ({ default: () => null }));
vi.mock('../../../components/ads/AdSlot', () => ({ default: () => null }));
import { listGames, type GameSummary } from '../../../api/gameApi';
import GamesPage from '../GamesPage';
import { catalogCache } from '../catalogState';
import { gameHubIntro, gameUrl, hubMeta } from '../../../seo/copy.mjs';
const games = Array.from({ length: 48 }, (_, i) => ({ id: i, slug: `g${i}`, title: `Game ${i}`, titleEn: null, thumbnailUrl: '', ratingCount: 0, genre: 'ACTION', tags: [] })) as unknown as GameSummary[];
const page = (total: number, content = games) => ({ content, totalElements: total, totalPages: 2, number: 0, size: content.length });
function deferred() { let resolve!: (value: ReturnType<typeof page>) => void; let reject!: (value: Error) => void; const promise = new Promise<ReturnType<typeof page>>((yes, no) => { resolve = yes; reject = no; }); return { promise, resolve, reject }; }
function mount(path = '/') { return render(<MemoryRouter initialEntries={[path]}><Routes><Route path="/" element={<GamesPage />} /><Route path="/games" element={<GamesPage />} /><Route path="/en" element={<GamesPage />} /><Route path="/en/games" element={<GamesPage />} /><Route path="/en/games/genre/:genre" element={<GamesPage />} /><Route path="/games/genre/:genre" element={<GamesPage />} /></Routes></MemoryRouter>); }
function description() { return document.querySelector('meta[name="description"]')?.getAttribute('content'); }
beforeEach(() => { catalogCache.clear(); vi.spyOn(window, 'scrollTo').mockImplementation(() => {}); vi.clearAllMocks(); document.title = 'Initial'; document.head.querySelectorAll('meta,link,script').forEach((el) => el.remove()); const meta = document.createElement('meta'); meta.name = 'description'; meta.content = hubMeta('ko', 82).description; document.head.append(meta); const canonical = document.createElement('link'); canonical.rel = 'canonical'; canonical.href = gameUrl('ko'); document.head.append(canonical); });
it('keeps initial metadata while count loads or fails', async () => { const count = deferred(); vi.mocked(listGames).mockImplementation((params) => params?.size === 1 ? count.promise : Promise.resolve(page(82))); mount(); await screen.findByText('Game 47'); expect(description()).toContain('82종'); await act(async () => count.reject(Error('offline'))); expect(document.title).toBe('Initial'); expect(description()).toContain('82종'); });
it('uses 82 total for 48 cards during tag loading/failure and sort races', async () => { const tag = deferred(), slow = deferred(), fast = deferred(); vi.mocked(listGames).mockImplementation((params) => { if (params?.size === 1) return Promise.resolve(page(82, [])); if (params?.tag) return tag.promise; if (params?.sort === 'new') return slow.promise; if (params?.sort === 'top') return fast.promise; return Promise.resolve(page(82)); }); mount(); await screen.findByText('Game 47'); expect(description()).toContain('82종'); fireEvent.click(screen.getByText('Quick')); expect(description()).toContain('82종'); await act(async () => tag.reject(Error('offline'))); expect(await screen.findByText('게임 목록을 불러오지 못했습니다.')).toBeTruthy(); expect(description()).toContain('82종'); fireEvent.click(screen.getByText('Quick')); fireEvent.click(screen.getByText('신작')); fireEvent.click(screen.getByText('평점')); await act(async () => fast.resolve(page(82, [{ ...games[0], title: 'Latest' }]))); await screen.findByText('Latest'); await act(async () => slow.resolve(page(4, [{ ...games[0], title: 'Stale' }]))); expect(screen.queryByText('Stale')).toBeNull(); expect(description()).toContain('82종'); });
it('uses genre total and shared English guide', async () => { vi.mocked(listGames).mockImplementation((params) => Promise.resolve(page(params?.genre === 'ACTION' ? 60 : 82))); const view = mount('/games/genre/action'); await waitFor(() => expect(description()).toContain('60종')); expect(screen.queryByText('웹게임 고르고 시작하기')).toBeNull(); fireEvent.click(screen.getByRole('link', { name: '전체' })); await screen.findByText('웹게임 고르고 시작하기'); await waitFor(() => expect(description()).toContain('82종')); view.unmount(); mount('/en'); expect(screen.getByText('Choose a game and start playing')).toBeTruthy(); await waitFor(() => expect(description()).toContain('82 free')); });

it('moves to count-free metadata when a new scope fails and ignores stale counts', async () => {
 const action = deferred(), puzzle = deferred();
 vi.mocked(listGames).mockImplementation((params) => {
  if (params?.size === 1 && params.genre === 'ACTION') return action.promise;
  if (params?.size === 1 && params.genre === 'PUZZLE') return puzzle.promise;
  return Promise.resolve(page(82));
 });
 mount(); await screen.findByText('Game 47');
 fireEvent.click(screen.getAllByRole('link', { name: '액션' }).find((link) => link.classList.contains('game-genre-btn'))!);
 expect(description()).not.toMatch(/82종|0종/);
 fireEvent.click(screen.getAllByRole('link', { name: '퍼즐' }).find((link) => link.classList.contains('game-genre-btn'))!);
 await act(async () => { puzzle.reject(Error('offline')); action.resolve(page(60)); });
 expect(description()).toContain('퍼즐'); expect(description()).not.toMatch(/82종|60종|0종/);
 expect(document.querySelector('link[rel="canonical"]')?.getAttribute('href')).toContain('/genre/puzzle');
});

it.each(['ko', 'en'])('shows shared selection copy and local detail links: %s', async (lang) => {
 vi.mocked(listGames).mockResolvedValue(page(82));
 const view = mount(lang === 'en' ? '/en' : '/');
 await screen.findByText('Game 47');
 const guide = gameSelectionGuide(lang);
 expect(screen.getByText(guide.heading)).toBeTruthy();
 for (const group of guide.groups) expect(screen.getByRole('heading', { name: group.heading })).toBeTruthy();
 expect(view.container.querySelector('.games-subtitle')?.textContent).toBe(gameHubIntro(lang));
 expect(view.container.querySelectorAll('h1')).toHaveLength(1);
 expect(view.container.querySelector('h1')?.firstChild?.textContent).toBe(hubMeta(lang, 82).heading);
 await waitFor(() => expect(description()).toBe(hubMeta(lang, 82).description));
 for (const pick of guide.picks) {
  expect(screen.getByRole('link', { name: pick.title }).getAttribute('href')).toBe(pick.href);
  expect(screen.getByText(pick.reason)).toBeTruthy();
 }
 expect(description()).toContain(lang === 'en' ? '82 free' : '82종');
 expect(document.querySelector('link[rel="canonical"]')?.getAttribute('href')).toBe(gameUrl(lang));
 view.unmount();
});

it('loads every page without duplicates and retries failures without losing cards', async () => {
 let failedOnce = false;
 vi.mocked(listGames).mockImplementation((params) => {
  if (params?.page === 1) {
   if (!failedOnce) { failedOnce = true; return Promise.reject(Error('offline')); }
   return Promise.resolve({ ...page(82, [...games.slice(47), ...Array.from({ length: 34 }, (_, i) => ({ ...games[0], id: i + 48, slug: `g${i + 48}`, title: `Game ${i + 48}` }))]), number: 1 });
  }
  return Promise.resolve(page(82));
 });
 mount(); await screen.findByText('Game 47');
 fireEvent.click(screen.getByRole('button', { name: '더 보기' }));
 await screen.findByRole('alert'); expect(screen.getByText('Game 47')).toBeTruthy();
 fireEvent.click(screen.getByRole('button', { name: '더 보기' }));
 await screen.findByText('Game 81');
 expect(screen.getAllByText('Game 47')).toHaveLength(1);
 expect(screen.getByRole('status').textContent).toBe('82 / 82개');
 expect(screen.queryByRole('button', { name: '더 보기' })).toBeNull();
});
it('ignores a pending next page after filters change', async () => {
 const next = deferred();
 vi.mocked(listGames).mockImplementation((params) => params?.page === 1 ? next.promise : Promise.resolve(page(82)));
 mount(); await screen.findByText('Game 47');
 fireEvent.click(screen.getByRole('button', { name: '더 보기' }));
 fireEvent.click(screen.getByText('Quick'));
 await waitFor(() => expect(screen.getByText('Quick')).toHaveAttribute('aria-pressed', 'true'));
 await act(async () => next.resolve({ ...page(82, [{ ...games[0], title: 'Stale next page' }]), number: 1 }));
 expect(screen.queryByText('Stale next page')).toBeNull();
 expect(vi.mocked(listGames).mock.calls.some(([params]) => params?.tag === 'quick' && !params.page)).toBe(true);
});
it('restores loaded pages, URL filters and scroll from the catalog cache', async () => {
 vi.mocked(listGames).mockResolvedValue(page(82));
 const key = JSON.stringify(['/games', 'quick', 'new']);
 catalogCache.set(key, { result: { ...page(82, [{ ...games[0], title: 'Restored page' }]), key, number: 1, error: false }, scroll: 640, fetchedAt: Date.now() });
 mount('/games?tag=quick&sort=new');
 await screen.findByText('Restored page');
 expect(await screen.findByText('Quick')).toHaveAttribute('aria-pressed', 'true');
 expect(screen.getByText('신작')).toHaveAttribute('aria-pressed', 'true');
 await waitFor(() => expect(window.scrollTo).toHaveBeenCalledWith(0, 640));
 expect(screen.queryByRole('button', { name: '더 보기' })).toBeNull();
});

it('can load more after leaving a pending request and returning to the same filter', async () => {
 const next = deferred();
 vi.mocked(listGames).mockImplementation((params) => params?.page === 1 ? next.promise : Promise.resolve(page(82)));
 function HistoryBack() { const navigate = useNavigate(); return <button onClick={() => navigate(-1)}>Back</button>; }
 render(<MemoryRouter><HistoryBack /><GamesPage /></MemoryRouter>);
 await screen.findByText('Game 47');
 fireEvent.click(screen.getByRole('button', { name: '더 보기' }));
 fireEvent.click(screen.getByText('Quick'));
 await waitFor(() => expect(screen.getByText('Quick')).toHaveAttribute('aria-pressed', 'true'));
 await act(async () => next.resolve({ ...page(82), number: 1 }));
 fireEvent.click(screen.getByRole('button', { name: 'Back' }));
 await waitFor(() => expect(screen.getByText('Quick')).toHaveAttribute('aria-pressed', 'false'));
 expect(await screen.findByRole('button', { name: '더 보기' })).not.toBeDisabled();
});

it('keeps restored multi-page results after an initial failure and successful retry', async () => {
 let failFirst = true;
 vi.mocked(listGames).mockImplementation((params) => {
  if (params?.genre === 'DECIDER' || params?.size === 1 || params?.tag) return Promise.resolve(page(82));
  if (failFirst) { failFirst = false; return Promise.reject(Error('offline')); }
  return Promise.resolve(params?.page === 1 ? { ...page(82, [{ ...games[0], id: 100, slug: 'second-page', title: 'Second page' }]), number: 1 } : page(82));
 });
 function HistoryBack() { const navigate = useNavigate(); return <button onClick={() => navigate(-1)}>Back</button>; }
 render(<MemoryRouter><HistoryBack /><GamesPage /></MemoryRouter>);
 fireEvent.click(await screen.findByRole('button', { name: '다시 불러오기' }));
 await screen.findByText('Game 47');
 fireEvent.click(screen.getByRole('button', { name: '더 보기' }));
 await screen.findByText('Second page');
 fireEvent.click(screen.getByText('Quick'));
 await waitFor(() => expect(screen.getByText('Quick')).toHaveAttribute('aria-pressed', 'true'));
 fireEvent.click(screen.getByRole('button', { name: 'Back' }));
 await waitFor(() => expect(screen.getByText('Quick')).toHaveAttribute('aria-pressed', 'false'));
 expect(await screen.findByText('Second page')).toBeInTheDocument();
 expect(screen.queryByRole('button', { name: '더 보기' })).toBeNull();
});

it('rejects a stale next-page response after leaving and returning to the same key', async () => {
 const next = deferred();
 let nextCalls = 0;
 vi.mocked(listGames).mockImplementation((params) => {
  if (params?.page === 1) return ++nextCalls === 1 ? next.promise : Promise.resolve({ ...page(82, [{ ...games[0], id: 100, slug: 'fresh-page', title: 'Fresh page' }]), number: 1 });
  return Promise.resolve(page(82));
 });
 function HistoryBack() { const navigate = useNavigate(); return <button onClick={() => navigate(-1)}>Back</button>; }
 render(<MemoryRouter><HistoryBack /><GamesPage /></MemoryRouter>);
 await screen.findByText('Game 47');
 fireEvent.click(screen.getByRole('button', { name: '더 보기' }));
 fireEvent.click(screen.getByText('Quick'));
 await waitFor(() => expect(screen.getByText('Quick')).toHaveAttribute('aria-pressed', 'true'));
 fireEvent.click(screen.getByRole('button', { name: 'Back' }));
 await waitFor(() => expect(screen.getByText('Quick')).toHaveAttribute('aria-pressed', 'false'));
 fireEvent.click(await screen.findByRole('button', { name: '더 보기' }));
 await screen.findByText('Fresh page');
 await act(async () => next.resolve({ ...page(82, [{ ...games[0], title: 'Obsolete page' }]), number: 1 }));
 expect(screen.queryByText('Obsolete page')).toBeNull();
 expect(screen.getByText('Fresh page')).toBeInTheDocument();
 expect(screen.queryByRole('button', { name: '더 보기' })).toBeNull();
});

it.each(['trending', 'new', 'top', 'popular'])('keeps %s in API order and renders homepage tiles with separate favorites', async (sort) => {
 vi.mocked(listGames).mockResolvedValue(page(82));
 const view = mount(`/games?sort=${sort}`);
 await screen.findByText('Game 47');
 expect(view.container.querySelector('.game-home.games-catalog')).toBeTruthy();
 expect(view.container.querySelectorAll('.gh-tiles--catalog .gh-tile')).toHaveLength(48);
 expect(view.container.querySelector('.game-card')).toBeNull();
 expect(view.container.querySelector('.games-genre-section')).toBeNull();
 expect([...view.container.querySelectorAll('.gh-tile')].map(tile => tile.getAttribute('href'))).toEqual(games.map(game => `/games/${game.slug}`));
 expect(view.container.querySelectorAll('.games-catalog-item > .games-catalog-favorite [data-favorite]')).toHaveLength(48);
 expect(view.container.querySelector('.gh-tile button')).toBeNull();
 expect(vi.mocked(listGames).mock.calls.some(([params]) => params?.sort === sort && !params.tag)).toBe(true);
});

it('keeps sort and tag deep-links through genre and language navigation', async () => {
 vi.mocked(listGames).mockResolvedValue(page(82));
 const view = mount('/games?sort=new&tag=quick');
 await screen.findByText('Game 47');
 const action = screen.getAllByRole('link', { name: '액션' }).find(link => link.classList.contains('game-genre-btn'))!;
 expect(action.getAttribute('href')).toBe('/games/genre/action?sort=new&tag=quick');
 fireEvent.click(action);
 await screen.findByText('Game 47');
 fireEvent.click(screen.getByRole('button', { name: 'EN' }));
 await waitFor(() => expect(view.container.querySelector('.gh-tile')?.getAttribute('href')).toBe('/en/games/g0'));
 expect(screen.getByRole('button', { name: 'New' })).toHaveAttribute('aria-pressed', 'true');
 expect(screen.getByRole('button', { name: 'Quick' })).toHaveAttribute('aria-pressed', 'true');
 expect(view.container.querySelector('.game-genre-btn.active')?.getAttribute('href')).toBe('/en/games?sort=new&tag=quick');
});

it('expires old global catalog data instead of hiding a newly published title', async () => {
 const key = JSON.stringify(['/games', null, 'new']);
 catalogCache.set(key, { result: { ...page(82, [{ ...games[0], title: 'Outdated' }]), key, error:false }, scroll:640, fetchedAt:Date.now()-6*60_000 });
 vi.mocked(listGames).mockResolvedValue(page(83, [{ ...games[0], title:'Fresh release' }]));
 mount('/games?sort=new');
 await screen.findByText('Fresh release');
 expect(screen.queryByText('Outdated')).toBeNull();
 expect(vi.mocked(listGames).mock.calls.some(([params])=>params?.sort==='new' && params.size===48)).toBe(true);
});
it('keeps beta and Roblox information on the shared tile, with a separate favorite button', async () => {
 vi.mocked(listGames).mockResolvedValue(page(1, [{ ...games[0], status:'BETA', availablePlatforms:['ROBLOX'] }]));
 const view=mount('/games?sort=trending'); await screen.findByText('Game 0');
 expect(view.container.querySelector('.gh-tile-badge')?.textContent).toBe('BETA');
 expect(view.container.querySelector('.game-platform-badge')?.textContent).toContain('Roblox');
 expect(view.container.querySelector('.gh-tile button')).toBeNull();
 expect(view.container.querySelector('.games-catalog-favorite button')).toBeTruthy();
});

it('removes individual filters while retaining other URL conditions', async () => {
 vi.mocked(listGames).mockResolvedValue(page(82));
 mount('/games/genre/action?sort=new&tag=quick');
 await screen.findByText('Game 47');
 fireEvent.click(screen.getByRole('button', { name: 'quick 태그 해제' }));
 await waitFor(() => expect(listGames).toHaveBeenCalledWith({ genre: 'ACTION', tag: undefined, sort: 'new', size: 48 }));
 fireEvent.click(screen.getByRole('link', { name: '액션 장르 해제' }));
 await waitFor(() => expect(listGames).toHaveBeenCalledWith({ genre: undefined, tag: undefined, sort: 'new', size: 48 }));
 fireEvent.click(screen.getByRole('button', { name: '정렬 해제' }));
 await waitFor(() => expect(screen.queryByRole('group', { name: '선택한 조건' })).toBeNull());
});
it.each(['ko', 'en'])('recovers from an empty filtered list in %s', async (lang) => {
 vi.mocked(listGames).mockImplementation((params) => Promise.resolve(page(params?.tag ? 0 : 82, params?.tag ? [] : games)));
 mount(`${lang === 'en' ? '/en' : ''}/games/genre/action?sort=new&tag=quick`);
 fireEvent.click(await screen.findByRole('button', { name: lang === 'en' ? 'Show all games' : '전체 게임 보기' }));
 await screen.findByText('Game 47');
 expect(screen.queryByRole('group', { name: lang === 'en' ? 'Active filters' : '선택한 조건' })).toBeNull();
 expect(listGames).toHaveBeenCalledWith({ genre: undefined, tag: undefined, sort: 'trending', size: 48 });
});
it('focuses an empty game search input', async () => {
 vi.mocked(listGames).mockResolvedValue(page(82));
 mount('/games');
 await screen.findByText('Game 47');
 const input = screen.getByRole('searchbox', { name: '게임 검색' });
 fireEvent.click(screen.getByRole('button', { name: '검색' }));
 expect(document.activeElement).toBe(input);
});

it('preserves cache age through StrictMode cleanup before cached promises resolve', async () => {
 const key = JSON.stringify(['/games', null, 'trending']);
 const fetchedAt = Date.now() - 60_000;
 catalogCache.set(key, { result: { ...page(82), key, error: false }, scroll: 320, fetchedAt });
 vi.mocked(listGames).mockResolvedValue(page(82));
 const view = render(<StrictMode><MemoryRouter initialEntries={['/games']}><GamesPage /></MemoryRouter></StrictMode>);
 expect(catalogCache.get(key)?.fetchedAt).toBe(fetchedAt);
 await screen.findByText('Game 47');
 view.unmount();
 expect(catalogCache.get(key)?.fetchedAt).toBe(fetchedAt);
});
