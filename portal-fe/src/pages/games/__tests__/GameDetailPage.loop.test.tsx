import { fireEvent, render, screen as uiScreen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

/**
 * 게임 상세가 **상세를 한 번만 가져오는지** 본다.
 *
 * 2026-08-25 운영 회귀: `handlePlay` 의 의존성에 `game` 에서 파생된 값이 들어가면서
 * 정체성이 매 렌더 바뀌었다. `handlePlay` 는 상세 로드 effect 의 의존성이라
 * **상세 fetch → setState → 리렌더 → effect 재실행 → 상세 fetch** 로 무한 루프가 됐다.
 * 증상은 "화면이 깜빡이고 상단이 '불러오는 중'에서 멈춰 진입 불가".
 *
 * 코드에 주석으로 경고돼 있었는데도 깨졌다 — 주석은 실행되지 않는다. 그래서 테스트로 옮긴다.
 */

vi.mock('../../../api/gameApi', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../../../api/gameApi')>();
  return {
    ...actual,
    fetchGameDetail: vi.fn(),
    fetchSimilarGames: vi.fn(),
    fetchLeaderboard: vi.fn(),
    fetchSuggestions: vi.fn(async () => ({ content: [], totalElements: 0, number: 0, last: true })),
    fetchReleaseNotes: vi.fn(async () => []),
    fetchFavoriteCount: vi.fn(async () => 0),
    startGameSession: vi.fn(),
    endGameSession: vi.fn(async () => undefined),
    rateGame: vi.fn(),
  };
});
vi.mock('../../../game-profile/profileStore', () => ({ useGameProfile: () => ({ profile: null, revision: 0 }), openGameProfile: vi.fn() }));
vi.mock('../../../api/searchApi', () => ({ fetchGraphData: vi.fn(() => Promise.resolve({ nodes: [], links: [] })) }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => undefined }));
// 모듈을 통째로 대체하므로 **이 모듈이 내보내는 것을 다 채워야 한다.**
// 상세 화면에 GNB 가 붙으면서 ThemeToggle → useHeritageTheme 경로가 생겼고,
// 빠진 export 하나가 렌더를 던져 테스트가 exit 1 이 됐다 (2026-08-29).
vi.mock('../../../hooks/useHeritageSurface', () => ({
  useHeritageSurface: () => undefined,
  useHeritageTheme: () => ['light', () => undefined],
}));
vi.mock('../../../auth/auth', () => ({ isLoggedIn: () => false }));
// AuthButton 은 이 테스트의 관심사가 아니고, 던지면 트리가 죽어 루프가 재현되기 전에 렌더가 끊긴다
vi.mock('../../../components/AuthButton', () => ({ default: () => null }));
vi.mock('../../../components/favorite/FavoriteButton', () => ({ default: () => null }));

import {
  fetchGameDetail,
  fetchSimilarGames,
  fetchLeaderboard,
  startGameSession,
} from '../../../api/gameApi';
import GameDetailPage from '../GameDetailPage';
import { readRecentPlays } from '../recentPlays';

const DETAIL = {
  id: 1,
  slug: 'neon-drifter',
  title: '네온 드리프터',
  titleEn: null,
  description: '설명',
  descriptionEn: null,
  thumbnailUrl: '/t.png',
  coverUrl: null,
  engineType: 'CANVAS_TS',
  loadType: 'IFRAME',
  entryUrl: '/games/neon-drifter/index.html',
  /** 이 값이 회귀의 방아쇠였다 — 파생값을 콜백 의존성에 넣으면 루프가 된다 */
  orientation: 'LANDSCAPE',
  supportsMobile: true,
  developerName: 'kgd',
  sdkIntegrated: true,
  status: 'PUBLISHED',
  genre: 'ACTION',
  tags: [],
  scoreBoards: [],
  releasedAt: null,
  contentUpdatedAt: null,
  playCount: 0,
  ratingAvg: 0,
  ratingCount: 0,
};

function renderPage(slug = 'neon-drifter') {
  return render(
    <MemoryRouter initialEntries={[`/games/${slug}`]}>
      <Routes>
        <Route path="/games/:slug" element={<GameDetailPage />} />
      </Routes>
    </MemoryRouter>,
  );
}

describe('게임 상세 — 상세 조회 루프 방지', () => {
  beforeEach(() => {
    vi.mocked(fetchGameDetail).mockResolvedValue(DETAIL as never);
    vi.mocked(fetchSimilarGames).mockResolvedValue([] as never);
    vi.mocked(fetchLeaderboard).mockResolvedValue([] as never);
  });
  afterEach(() => vi.clearAllMocks());

  it('상세를 slug 당 한 번만 가져온다 — 렌더가 반복돼도 다시 부르지 않는다', async () => {
    renderPage();
    await waitFor(() => expect(vi.mocked(fetchGameDetail)).toHaveBeenCalled());
    // 리렌더가 여러 번 일어날 시간을 준다 — 루프가 있으면 호출 수가 계속 는다
    await new Promise((r) => setTimeout(r, 300));
    expect(vi.mocked(fetchGameDetail)).toHaveBeenCalledTimes(1);
  });

  it('가로 전용 게임(orientation=LANDSCAPE)이어도 마찬가지다 — 이 값이 회귀의 방아쇠였다', async () => {
    renderPage();
    await waitFor(() => expect(vi.mocked(fetchGameDetail)).toHaveBeenCalled());
    await new Promise((r) => setTimeout(r, 300));
    expect(vi.mocked(fetchGameDetail)).toHaveBeenCalledTimes(1);
    expect(vi.mocked(fetchSimilarGames)).toHaveBeenCalledTimes(1);
  });
});

 it('BOTH manual landscape click keeps gesture, reports lock rejection and unlocks on fullscreen exit', async()=>{vi.mocked(fetchGameDetail).mockResolvedValue({...DETAIL,orientation:'BOTH'} as never);vi.mocked(fetchSimilarGames).mockResolvedValue([] as never);vi.mocked(fetchLeaderboard).mockResolvedValue([] as never);const lock=vi.fn().mockRejectedValue(Error('denied')),unlock=vi.fn(),request=vi.fn().mockResolvedValue(undefined);vi.stubGlobal('matchMedia',(query:string)=>({matches:query.includes('pointer: coarse'),addEventListener(){},removeEventListener(){}}));vi.stubGlobal('innerWidth',390);vi.stubGlobal('innerHeight',844);const prior=Object.getOwnPropertyDescriptor(globalThis.screen,'orientation');Object.defineProperty(globalThis.screen,'orientation',{configurable:true,value:{lock,unlock}});const previous=HTMLElement.prototype.requestFullscreen;HTMLElement.prototype.requestFullscreen=request;try{const view=renderPage();await waitFor(()=>expect(uiScreen.getByText(/플레이$/)).toBeTruthy());fireEvent.click(uiScreen.getByText(/플레이$/));const button=await uiScreen.findByLabelText('전체화면 가로 전환');fireEvent.click(button);expect(request).toHaveBeenCalledTimes(1);await waitFor(()=>expect(lock).toHaveBeenCalledWith('landscape'));await waitFor(()=>expect(uiScreen.getByText(/방향 잠금이 거부/)).toBeTruthy());document.dispatchEvent(new Event('fullscreenchange'));expect(unlock).toHaveBeenCalled();view.unmount();expect(fetchGameDetail).toHaveBeenCalledTimes(1);}finally{HTMLElement.prototype.requestFullscreen=previous;if(prior)Object.defineProperty(globalThis.screen,'orientation',prior);else Reflect.deleteProperty(globalThis.screen,'orientation');vi.unstubAllGlobals();}});

it('reads introduction before personal records and ratings, preserving tabs and Play', async () => {
  vi.mocked(fetchGameDetail).mockResolvedValue({ ...DETAIL, ratingCount: 2, ratingAvg: 8 } as never);
  vi.mocked(fetchSimilarGames).mockResolvedValue([] as never);
  vi.mocked(fetchLeaderboard).mockResolvedValue([] as never);
  const view = renderPage();
  await uiScreen.findByText('설명');
  const intro = view.container.querySelector('.game-about-body')!;
  for (const selector of ['.game-detail-mine', '.game-rating-summary']) {
    expect(intro.compareDocumentPosition(view.container.querySelector(selector)!) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  }
  fireEvent.click(uiScreen.getByRole('tab', { name: '랭킹' }));
  expect(view.container.querySelector('.game-pane-rank')?.classList.contains('is-on')).toBe(true);
  fireEvent.click(uiScreen.getByRole('tab', { name: '소개' }));
  expect(view.container.querySelector('.game-pane-about')?.classList.contains('is-on')).toBe(true);
  expect(uiScreen.getByText(/플레이$/)).toBeTruthy();
});


it('only marble-race fills the desktop visible viewport while playing and restores scrolling on close', async () => {
  vi.clearAllMocks();
  vi.stubGlobal('matchMedia', () => ({ matches: false, addEventListener() {}, removeEventListener() {} }));
  vi.stubGlobal('innerWidth', 1440); vi.stubGlobal('innerHeight', 1100);
  const viewport = new EventTarget(); Object.assign(viewport, { height: 1040 });
  vi.stubGlobal('visualViewport', viewport);
  vi.mocked(fetchGameDetail).mockResolvedValue({ ...DETAIL, slug: 'marble-race', orientation: 'PORTRAIT', entryUrl: '/games/marble-race/index.html' } as never);
  vi.mocked(fetchSimilarGames).mockResolvedValue([] as never); vi.mocked(fetchLeaderboard).mockResolvedValue([] as never);
  const before = document.body.style.overflow;
  const view = renderPage('marble-race');
  try {
    fireEvent.click(await uiScreen.findByText(/플레이$/));
    const stage = view.container.querySelector<HTMLElement>('.game-stage')!;
    expect(stage).toHaveClass('is-immersive', 'is-marble-race'); expect(stage.style.height).toBe('1040px');
    expect(document.body.style.overflow).toBe('hidden');
    expect(view.container.querySelector('iframe')!.style.height).toBe('');
    fireEvent.click(uiScreen.getByLabelText('게임 닫기'));
    expect(stage).not.toHaveClass('is-immersive'); expect(document.body.style.overflow).toBe(before);
    expect(fetchGameDetail).toHaveBeenCalledTimes(1);
    view.unmount();
    vi.mocked(fetchGameDetail).mockResolvedValue({ ...DETAIL, orientation: 'PORTRAIT' } as never);
    const other = renderPage();
    fireEvent.click(await uiScreen.findByText(/플레이$/));
    expect(other.container.querySelector('.game-stage')).not.toHaveClass('is-immersive', 'is-marble-race');
    other.unmount();
  } finally { view.unmount(); vi.unstubAllGlobals(); }
});

it('external edition click leaves the web session idle; web Play keeps entry URL and hides editions', async () => {
  vi.clearAllMocks();
  localStorage.removeItem('game_recent');
  vi.mocked(fetchGameDetail).mockResolvedValue({ ...DETAIL, orientation: 'BOTH', platformLinks: [{ platform: 'ROBLOX', url: 'https://www.roblox.com/games/123', releaseStatus: 'BETA' }] } as never);
  vi.mocked(fetchSimilarGames).mockResolvedValue([]);
  vi.mocked(fetchLeaderboard).mockResolvedValue([]);
  vi.mocked(startGameSession).mockResolvedValue({ sessionKey: 'session', gameSlug: DETAIL.slug, startedAt: '' });
  const view = renderPage();
  const anchor = await uiScreen.findByRole('link', { name: /로블록스 버전/ });
  fireEvent.click(anchor);
  expect(startGameSession).not.toHaveBeenCalled();
  expect(view.container.querySelector('iframe')).toBeNull();
  // 화면을 열어 본 것만으로는 최근 플레이에 오르지 않는다 — 플레이를 눌러야 오른다
  expect(readRecentPlays()).toEqual([]);
  fireEvent.click(uiScreen.getByRole('button', { name: /플레이$/ }));
  await waitFor(() => expect(startGameSession).toHaveBeenCalledTimes(1));
  expect(readRecentPlays().map((play) => [play.slug, play.title])).toEqual([[DETAIL.slug, DETAIL.title]]);
  expect(uiScreen.queryByRole('link', { name: /로블록스 버전/ })).toBeNull();
  expect(view.container.querySelector('iframe')).toHaveAttribute('src', DETAIL.entryUrl);
  expect(fetchGameDetail).toHaveBeenCalledTimes(1);
});


describe('Sheath Watch viewport launch', () => {
  it.each(['denied', 'unsupported'])('keeps the larger stage and close control when fullscreen is %s', async (mode) => {
    vi.mocked(fetchGameDetail).mockResolvedValue({ ...DETAIL, slug: 'sheath-watch', orientation: 'BOTH', startFullscreen: true, entryUrl: '/games/sheath-watch/index.html' } as never);
    vi.mocked(fetchSimilarGames).mockResolvedValue([] as never);
    vi.mocked(fetchLeaderboard).mockResolvedValue([] as never);
    vi.mocked(startGameSession).mockResolvedValue({ sessionKey: 'sheath-test' } as never);
    vi.stubGlobal('matchMedia', () => ({ matches: false, addEventListener() {}, removeEventListener() {} }));
    const previous = HTMLElement.prototype.requestFullscreen;
    const request = vi.fn().mockRejectedValue(Error('denied'));
    Object.defineProperty(HTMLElement.prototype, 'requestFullscreen', { configurable: true, writable: true, value: mode === 'denied' ? request : undefined });
    try {
      const view = render(<MemoryRouter initialEntries={['/games/sheath-watch']}><Routes><Route path="/games/:slug" element={<GameDetailPage />} /></Routes></MemoryRouter>);
      fireEvent.click(await uiScreen.findByText(/플레이$/));
      const close = await uiScreen.findByLabelText('게임 닫기');
      expect(close.closest('.game-stage')?.classList.contains('is-immersive')).toBe(true);
      await uiScreen.findByText(mode === 'denied' ? /전체화면 요청이 거부/ : /전체화면을 지원하지/);
      if (mode === 'denied') expect(request).toHaveBeenCalledTimes(1);
      expect(document.body.style.overflow).toBe('hidden');
      fireEvent.click(close);
      await waitFor(() => expect(uiScreen.queryByLabelText('게임 닫기')).toBeNull());
      expect(document.body.style.overflow).not.toBe('hidden');
      view.unmount();
    } finally {
      Object.defineProperty(HTMLElement.prototype, 'requestFullscreen', { configurable: true, writable: true, value: previous });
      vi.unstubAllGlobals();
      vi.clearAllMocks();
    }
  });
});

describe('return to discovery', () => {
  it.each(['loading', 'loaded', 'failed', 'missing'])('preserves catalog filters while %s', async (phase) => {
    vi.clearAllMocks();
    vi.mocked(fetchSimilarGames).mockResolvedValue([]);
    vi.mocked(fetchLeaderboard).mockResolvedValue([]);
    if (phase === 'loading') vi.mocked(fetchGameDetail).mockReturnValue(new Promise(() => {}));
    else if (phase === 'failed') vi.mocked(fetchGameDetail).mockRejectedValue(new Error('offline'));
    else if (phase === 'missing') vi.mocked(fetchGameDetail).mockRejectedValue({ isAxiosError: true, response: { status: 404 } });
    else vi.mocked(fetchGameDetail).mockResolvedValue(DETAIL as never);
    render(<MemoryRouter initialEntries={[{ pathname: '/games/neon-drifter', state: { gameReturnTo: '/games/genre/action?q=neon&sort=NEW' } }]}>
      <Routes><Route path="/games/:slug" element={<GameDetailPage />} /></Routes>
    </MemoryRouter>);
    if (phase === 'loaded') await uiScreen.findByText('설명');
    if (phase === 'failed') await uiScreen.findByText(/게임을 불러오지 못했습니다/);
    if (phase === 'missing') await uiScreen.findByText('게임을 찾을 수 없습니다.');
    expect(uiScreen.getByRole('link', { name: '← 게임 목록으로' })).toHaveAttribute('href', '/games/genre/action?q=neon&sort=NEW');
  });
});

it('unlocks a fullscreen stage mounted after the first effect on unmount', async () => {
  vi.clearAllMocks();
  vi.mocked(fetchGameDetail).mockResolvedValue(DETAIL as never);
  vi.mocked(fetchSimilarGames).mockResolvedValue([]);
  vi.mocked(fetchLeaderboard).mockResolvedValue([]);
  const unlock = vi.fn();
  const orientation = Object.getOwnPropertyDescriptor(globalThis.screen, 'orientation');
  const fullscreen = Object.getOwnPropertyDescriptor(document, 'fullscreenElement');
  Object.defineProperty(globalThis.screen, 'orientation', { configurable: true, value: { unlock } });
  const view = renderPage();
  try {
    await uiScreen.findByRole('button', { name: /플레이$/ });
    const stage = view.container.querySelector('.game-stage');
    expect(stage).not.toBeNull();
    Object.defineProperty(document, 'fullscreenElement', { configurable: true, value: stage });
    view.unmount();
    expect(unlock).toHaveBeenCalledTimes(1);
  } finally {
    view.unmount();
    if (orientation) Object.defineProperty(globalThis.screen, 'orientation', orientation);
    else Reflect.deleteProperty(globalThis.screen, 'orientation');
    if (fullscreen) Object.defineProperty(document, 'fullscreenElement', fullscreen);
    else Reflect.deleteProperty(document, 'fullscreenElement');
  }
});
