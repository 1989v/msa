import { act, fireEvent, render, screen as ui, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../../../api/gameApi', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../../../api/gameApi')>()),
  fetchGameDetail: vi.fn(),
  fetchSimilarGames: vi.fn(async () => []),
  fetchLeaderboard: vi.fn(async () => []),
  fetchSuggestions: vi.fn(async () => ({ content: [], totalElements: 0, number: 0, last: true })),
  fetchReleaseNotes: vi.fn(async () => []),
  fetchFavoriteCount: vi.fn(async () => 0),
  startGameSession: vi.fn(async () => ({ sessionKey: 's' })),
  endGameSession: vi.fn(async () => undefined),
}));
vi.mock('../../../game-profile/profileStore', () => ({ useGameProfile: () => ({ profile: null, revision: 0 }), openGameProfile: vi.fn() }));
vi.mock('../../../api/searchApi', () => ({ fetchGraphData: vi.fn(async () => ({ nodes: [], links: [] })) }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => undefined }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => undefined, useHeritageTheme: () => ['light', () => undefined] }));
vi.mock('../../../auth/auth', () => ({ isLoggedIn: () => false }));
vi.mock('../../../components/AuthButton', () => ({ default: () => null }));
vi.mock('../../../components/favorite/FavoriteButton', () => ({ default: () => null }));

import { fetchGameDetail } from '../../../api/gameApi';
import GameDetailPage from '../GameDetailPage';

const DETAIL = {
  id: 1, slug: 'neon-drifter', title: '네온 드리프터', titleEn: null, description: '설명', descriptionEn: null, thumbnailUrl: '/t.png', coverUrl: null,
  engineType: 'CANVAS_TS', loadType: 'IFRAME', entryUrl: '/games/neon-drifter/index.html', orientation: 'LANDSCAPE', supportsMobile: true, developerName: 'kgd',
  sdkIntegrated: true, status: 'PUBLISHED', genre: 'ACTION', tags: [], scoreBoards: [], releasedAt: null, contentUpdatedAt: null, playCount: 0, ratingAvg: 0, ratingCount: 0,
};

/** 상자는 게임 위에 얹혀 그 자리의 터치를 막는다. 그래서 플레이 중에 남아 있는지를 본다. */
describe('휴대폰에서 플레이할 때의 도움말 상자', () => {
  const orientation = Object.getOwnPropertyDescriptor(globalThis.screen, 'orientation');
  const request = Object.getOwnPropertyDescriptor(HTMLElement.prototype, 'requestFullscreen');
  const phone = (lock: () => Promise<void>) => {
    Object.defineProperty(globalThis.screen, 'orientation', { configurable: true, value: { lock, unlock: vi.fn() } });
    Object.defineProperty(HTMLElement.prototype, 'requestFullscreen', { configurable: true, writable: true, value: async () => undefined });
  };
  const play = async () => {
    const view = render(<MemoryRouter initialEntries={['/games/neon-drifter']}><Routes><Route path="/games/:slug" element={<GameDetailPage />} /></Routes></MemoryRouter>);
    const button = await ui.findByText(/플레이$/);
    return { box: () => view.container.querySelector('.game-browser-help'), start: () => fireEvent.click(button) };
  };
  beforeEach(() => {
    vi.mocked(fetchGameDetail).mockResolvedValue(DETAIL as never);
    vi.stubGlobal('matchMedia', (query: string) => ({ matches: query.includes('pointer: coarse'), addEventListener() {}, removeEventListener() {} }));
    vi.stubGlobal('innerWidth', 844); vi.stubGlobal('innerHeight', 390);
  });
  afterEach(() => {
    vi.useRealTimers(); vi.unstubAllGlobals(); vi.restoreAllMocks();
    if (orientation) Object.defineProperty(globalThis.screen, 'orientation', orientation); else Reflect.deleteProperty(globalThis.screen, 'orientation');
    if (request) Object.defineProperty(HTMLElement.prototype, 'requestFullscreen', request); else Reflect.deleteProperty(HTMLElement.prototype, 'requestFullscreen');
  });

  it('가로로 고정되면 상자를 띄우지 않는다', async () => {
    const lock = vi.fn(async () => undefined); phone(lock);
    const { box, start } = await play(); start();
    await waitFor(() => expect(lock).toHaveBeenCalledWith('landscape'));
    await act(async () => { await new Promise((done) => setTimeout(done, 50)); });
    expect(ui.getByLabelText('게임 닫기')).toBeTruthy();
    expect(box()).toBeNull();
  });

  it.each([['방향 고정이 거부되면', true, /방향 잠금이 거부/], ['전체화면이 없는 아이폰이면', false, /전체화면을 지원하지/]])('%s 안내를 보여 주고 몇 초 뒤 치운다', async (_name, full, message) => {
    phone(async () => { throw new Error('denied'); });
    if (!full) Object.defineProperty(HTMLElement.prototype, 'requestFullscreen', { configurable: true, writable: true, value: undefined });
    const { box, start } = await play();
    vi.useFakeTimers();
    start();
    await act(async () => { await vi.advanceTimersByTimeAsync(100); });
    expect(box()?.textContent).toMatch(message);
    await act(async () => { await vi.advanceTimersByTimeAsync(10_000); });
    expect(box()).toBeNull();
  });

  it('카카오톡 안내는 플레이 전에만 있고 플레이 중에는 남지 않는다', async () => {
    vi.spyOn(navigator, 'userAgent', 'get').mockReturnValue('Mozilla/5.0 (Linux; Android 14) KAKAOTALK 11.0');
    phone(async () => undefined);
    const { box, start } = await play();
    expect(box()?.textContent).toContain('카카오톡에서 크게 보는 방법');
    start();
    await act(async () => { await new Promise((done) => setTimeout(done, 50)); });
    expect(box()).toBeNull();
    fireEvent.click(ui.getByLabelText('게임 닫기'));
    expect(box()?.textContent).toContain('카카오톡에서 크게 보는 방법');
  });
});
