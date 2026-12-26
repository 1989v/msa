import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
vi.mock('../../../api/gameApi', async (original) => ({ ...(await original<typeof import('../../../api/gameApi')>()), listGames: vi.fn() }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface() {}, useHeritageTheme: () => ['light', () => {}] }));
vi.mock('../../../components/GNB', () => ({ default: () => null }));
vi.mock('../../../components/Footer', () => ({ default: () => null }));
vi.mock('../../../components/favorite/FavoriteButton', () => ({ default: () => null }));
vi.mock('../../../components/ads/AdSlot', () => ({ default: () => null }));
vi.mock('../HouseBanner', () => ({ default: () => null }));
import { listGames, type GameSummary } from '../../../api/gameApi';
import { gameHubHeroText } from '../../../seo/copy.mjs';
import GameHomePage from '../GameHomePage';
import { recordRecentPlay } from '../recentPlays';

const game = (i: number, over: Partial<GameSummary> = {}) =>
  ({ id: i, slug: `g${i}`, title: `게임 ${i}`, titleEn: `Game ${i}`, thumbnailUrl: '', genre: 'PUZZLE', tags: [], status: 'PUBLISHED', playCount: 0, ratingAvg: 9, ratingCount: 2, ...over }) as GameSummary;
const page = (content: GameSummary[], total = content.length) => ({ content, totalElements: total, totalPages: 1, number: 0, size: content.length });
const popular = Array.from({ length: 12 }, (_, i) => game(i));
const fresh = Array.from({ length: 6 }, (_, i) => game(100 + i, { title: `신작 ${i}` }));
/** 아래 전체 목록이 받는 쪽 — 18장씩 세 쪽(40종), 이름에 정렬과 장르를 적어 무엇으로 받았는지 보이게 한다 */
const FEED_SIZE = 18;
const feedPage = (no: number, sort?: string, genre?: string) => ({
  content: Array.from({ length: no < 2 ? FEED_SIZE : 4 }, (_, i) => game(1000 + no * FEED_SIZE + i, { title: `${sort}${genre ? `-${genre}` : ''} ${no * FEED_SIZE + i}` })),
  totalElements: 40, totalPages: 3, number: no, size: FEED_SIZE,
});

function Where() {
  const { pathname, search, state } = useLocation();
  return <p data-testid="where" data-return-to={state?.gameReturnTo}>{pathname + search}</p>;
}

function mount(path = '/') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/" element={<GameHomePage />} />
          <Route path="/en" element={<GameHomePage />} />
          <Route path="*" element={<Where />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

beforeEach(() => {
  localStorage.clear();
  vi.clearAllMocks();
  vi.mocked(listGames).mockImplementation((params) =>
    Promise.resolve(
      params?.size === FEED_SIZE ? feedPage(params.page ?? 0, params.sort, params.genre) : params?.sort === 'new' ? page(fresh) : page(popular, 85),
    ),
  );
});

it('첫 화면에 제목과 인기 여섯, 장르 열 칸, 신작이 서고 목록은 줄마다 한 번씩만 부른다', async () => {
  const view = mount();
  expect(view.container.querySelectorAll('h1')).toHaveLength(1);
  expect(view.container.querySelector('h1')?.textContent?.replace(/\s+/g, ' ').trim()).toBe(gameHubHeroText('ko'));

  // 인기순으로 받은 것 가운데 앞의 여섯
  const top = within(await screen.findByRole('region', { name: '인기 게임 TOP 6' }));
  await waitFor(() => expect(top.getAllByRole('link', { name: /^게임 \d/ })).toHaveLength(6));
  expect(top.getAllByRole('link', { name: /^게임 \d/ }).map((a) => a.getAttribute('href'))).toEqual(popular.slice(0, 6).map((g) => `/games/${g.slug}`));
  expect(top.getByRole('link', { name: '전체보기' })).toHaveAttribute('href', '/games?sort=trending');

  // 장르 아홉과 「더보기」 — 장르는 장르 화면으로, 더보기는 전체 목록으로
  const genres = within(screen.getByRole('region', { name: '장르별 게임' }));
  expect(genres.getByRole('link', { name: '퍼즐' })).toHaveAttribute('href', '/games/genre/puzzle');
  expect(genres.getByRole('link', { name: '순서 정하기' })).toHaveAttribute('href', '/games/genre/decider');
  expect(genres.getByRole('link', { name: '더보기' })).toHaveAttribute('href', '/games');
  expect(genres.getAllByRole('listitem')).toHaveLength(10);

  // 신작 — 새로 나온 순으로 따로 받고, 전체보기는 신작순 목록으로 간다
  const news = within(await screen.findByRole('region', { name: /신작 게임/ }));
  expect(news.getByRole('link', { name: '전체보기' })).toHaveAttribute('href', '/games?sort=new');
  expect(news.getByRole('link', { name: /신작 0/ })).toHaveAttribute('href', '/games/g100');

  expect(screen.getByRole('link', { name: /랜덤 게임/ })).toHaveAttribute('href', '/games/genre/decider');
  // 인기 여섯과 캡슐은 한 번, 신작 한 번, 아래 전체 목록의 첫 쪽 한 번
  await waitFor(() =>
    expect(vi.mocked(listGames).mock.calls.map(([params]) => `${params?.sort}:${params?.size}`).sort()).toEqual(['new:6', 'popular:18', 'trending:100']),
  );
  // 받은 건수가 소개 문구에 들어간다
  await waitFor(() => expect(document.querySelector('meta[name="description"]')?.getAttribute('content')).toContain('85종'));
});

it('이 기기에서 플레이한 게임이 있을 때만 최근 플레이 줄이 선다', async () => {
  const first = mount();
  await screen.findByRole('region', { name: '인기 게임 TOP 6' });
  expect(screen.queryByRole('region', { name: '최근 플레이한 게임' })).toBeNull();
  first.unmount();

  recordRecentPlay({ slug: 'old', title: '먼저 한 게임', titleEn: null, thumbnailUrl: '' }, 1000);
  recordRecentPlay({ slug: 'new', title: '방금 한 게임', titleEn: null, thumbnailUrl: '' }, 2000);
  mount();
  const recent = within(await screen.findByRole('region', { name: '최근 플레이한 게임' }));
  // 방금 한 것이 먼저 온다
  expect(recent.getAllByRole('link', { name: /한 게임/ }).map((a) => a.getAttribute('href'))).toEqual(['/games/new', '/games/old']);
  expect(recent.getByRole('link', { name: '플레이 기록' })).toHaveAttribute('href', '/history');
  const section = screen.getByRole('region', { name: '최근 플레이한 게임' });
  const top = screen.getByRole('region', { name: '인기 게임 TOP 6' });
  expect(section.compareDocumentPosition(top) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(screen.getByRole('search').compareDocumentPosition(section) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
});

it('뽑기 버튼은 「게임 뽑기」이고, 받은 게임에서 하나를 골라 그 게임 화면으로 보낸다', async () => {
  mount();
  const cta = await screen.findByRole('button', { name: '게임 뽑기' });
  // 뽑기는 인기 줄 아래에 낮은 띠로 선다 — 첫 화면을 차지하지 않는다
  const top = screen.getByRole('region', { name: '인기 게임 TOP 6' });
  const panel = cta.closest('.draw-panel')!;
  expect(panel.classList.contains('draw-panel--compact')).toBe(true);
  expect(top.compareDocumentPosition(panel) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  fireEvent.click(cta);
  const go = await screen.findByRole('button', { name: /플레이/ }, { timeout: 4000 });
  const picked = document.querySelector('.gh-draw .draw-result-title')?.textContent;
  expect(popular.map((g) => g.title)).toContain(picked);
  fireEvent.click(go);
  const slug = popular.find((g) => g.title === picked)!.slug;
  expect(screen.getByTestId('where').textContent).toBe(`/games/${slug}`);
  expect(screen.getByTestId('where')).toHaveAttribute('data-return-to', '/');
});

afterEach(() => {
  vi.useRealTimers();
});

it('오늘의 게임은 받은 게임 가운데 날짜로 정해진 하나로 가고, 날이 바뀌면 다른 게임이 된다', async () => {
  vi.useFakeTimers({ toFake: ['Date'] });
  vi.setSystemTime(new Date('2026-12-10T03:00:00Z'));
  const first = mount();
  const today = await screen.findByRole('link', { name: /오늘의 게임/ });
  expect(today).toHaveAttribute('href', '/games/g9');
  expect(today).toHaveTextContent('게임 9 · 퍼즐');
  first.unmount();

  vi.setSystemTime(new Date('2026-12-11T03:00:00Z'));
  mount();
  expect(await screen.findByRole('link', { name: /오늘의 게임/ })).toHaveAttribute('href', '/games/g8');
});

it('검색은 통합 검색의 게임 결과로 보내고, 빈 값이면 보내지 않는다', async () => {
  mount();
  const input = screen.getByRole('searchbox', { name: '게임 검색' });
  fireEvent.submit(input.closest('form')!);
  expect(screen.queryByTestId('where')).toBeNull();
  fireEvent.change(input, { target: { value: ' 퍼즐 ' } });
  fireEvent.submit(input.closest('form')!);
  expect(screen.getByTestId('where').textContent).toBe('/search?q=%ED%8D%BC%EC%A6%90&type=game');
});

it('예전 주소의 정렬 · 태그는 목록 화면으로 넘긴다', () => {
  mount('/?sort=new&tag=quick');
  expect(screen.getByTestId('where').textContent).toBe('/games?sort=new&tag=quick');
});

it('영문 홈은 영문 제목과 영문 주소를 쓴다', async () => {
  const view = mount('/en');
  expect(view.container.querySelector('h1')?.textContent?.replace(/\s+/g, ' ').trim()).toBe(gameHubHeroText('en'));
  const top = within(await screen.findByRole('region', { name: 'Top 6 games' }));
  await waitFor(() => expect(top.getAllByRole('link', { name: /^Game \d/ })).toHaveLength(6));
  expect(top.getByRole('link', { name: 'View all' })).toHaveAttribute('href', '/en/games?sort=trending');
});

it('아래 전체 목록은 인기순으로 시작해 이어서 받고, 칩으로 정렬과 장르를 바꾼다', async () => {
  mount();
  const feed = within(await screen.findByRole('region', { name: /전체 게임/ }));
  // 인기순 첫 쪽 18장, 기준을 한 줄로 밝힌다
  await waitFor(() => expect(feed.getAllByRole('link', { name: /^popular \d/ })).toHaveLength(18));
  expect(feed.getByRole('button', { name: '인기' })).toHaveAttribute('aria-pressed', 'true');
  expect(feed.getByText('인기순은 최근 3개월의 플레이와 찜, 평점으로 매깁니다.')).toBeTruthy();
  expect(feed.getByText('40종')).toBeTruthy();

  // 더 받으면 뒤에 붙는다 — 마지막 쪽까지 받으면 버튼이 사라진다
  fireEvent.click(feed.getByRole('button', { name: '게임 더 보기' }));
  await waitFor(() => expect(feed.getAllByRole('link', { name: /^popular \d/ })).toHaveLength(36));
  fireEvent.click(feed.getByRole('button', { name: '게임 더 보기' }));
  await waitFor(() => expect(feed.getAllByRole('link', { name: /^popular \d/ })).toHaveLength(40));
  expect(feed.queryByRole('button', { name: '게임 더 보기' })).toBeNull();

  // 정렬을 바꾸면 첫 쪽부터 다시 받는다. 인기순 설명은 인기순에서만 보인다
  fireEvent.click(feed.getByRole('button', { name: '신작' }));
  await waitFor(() => expect(feed.getAllByRole('link', { name: /^new \d/ })).toHaveLength(18));
  expect(feed.queryByText(/최근 3개월/)).toBeNull();
  expect(feed.queryByRole('link', { name: /^popular \d/ })).toBeNull();

  // 장르를 고르면 그 장르만 받는다 — 주소는 그대로다
  fireEvent.click(feed.getByRole('button', { name: '퍼즐' }));
  await waitFor(() => expect(feed.getAllByRole('link', { name: /^new-PUZZLE \d/ })).toHaveLength(18));
  expect(vi.mocked(listGames).mock.calls.some(([params]) => params?.sort === 'new' && params.genre === 'PUZZLE' && params.page === 0)).toBe(true);
  expect(screen.queryByTestId('where')).toBeNull();
});

it('영문 홈에서도 최근 게임 제목과 플레이 기록 주소를 영문으로 보여 준다', () => {
  recordRecentPlay({ slug: 'returning', title: '다시 할 게임', titleEn: 'Play again', thumbnailUrl: '' });
  mount('/en');
  const recent = within(screen.getByRole('region', { name: 'Recently played' }));
  expect(recent.getByRole('link', { name: /Play again/ })).toHaveAttribute('href', '/en/games/returning');
  expect(recent.getByRole('link', { name: 'Play history' })).toHaveAttribute('href', '/en/history');
});

it('오늘의 게임에서 돌아올 주소에 홈 위치를 남긴다', async () => {
  mount('/en#recent');
  fireEvent.click(await screen.findByRole('link', { name: /Game of the day/ }));
  expect(screen.getByTestId('where')).toHaveAttribute('data-return-to', '/en#recent');
});
