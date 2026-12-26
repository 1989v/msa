import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import GameHistoryPage from './GameHistoryPage';
const identity = vi.hoisted(() => ({ owner: null as string | null }));
vi.mock('../../auth/auth', () => ({ getUserId: () => identity.owner }));
vi.mock('../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
vi.mock('../../seo/useSeo', () => ({ useSeo: () => {} }));
vi.mock('../../components/Footer', () => ({ default: () => null }));
vi.mock('./GameGNB', () => ({ default: () => null }));
vi.mock('./LeaderboardRail', () => ({ default: () => null }));
const plays = [
  { slug: 'first', title: '첫 게임', titleEn: 'First Game', thumbnailUrl: '', playedAt: 100 },
  { slug: 'second', title: '두 번째 게임', titleEn: 'Second Game', thumbnailUrl: '', playedAt: 200 },
];
function mount(path = '/games/history') {
  return render(<MemoryRouter initialEntries={[path]}><GameHistoryPage /></MemoryRouter>);
}
beforeEach(() => { localStorage.clear(); identity.owner = null; });
afterEach(() => { cleanup(); vi.restoreAllMocks(); });
describe('history finder', () => {
  it('shows shared device scope, recent order and localized replay links', () => {
    localStorage.setItem('game_recent', JSON.stringify(plays)); mount('/en/games/history');
    expect(screen.getByText(/shared by everyone/)).toBeInTheDocument();
    const links = screen.getAllByRole('link');
    expect(links[0]).toHaveAttribute('href', '/en/games/second');
    expect(links[0]).toHaveTextContent('Play again');
    expect(links[1]).toHaveAttribute('href', '/en/games/first');
  });
  it('filters both titles and clears no matches', () => {
    localStorage.setItem('game_recent', JSON.stringify(plays)); mount();
    const query = screen.getByRole('searchbox');
    fireEvent.change(query, { target: { value: ' FIRST ' } });
    expect(screen.getAllByRole('link')).toHaveLength(1);
    expect(screen.getByRole('link')).toHaveAttribute('href', '/games/first');
    fireEvent.change(query, { target: { value: '두 번째' } });
    expect(screen.getByRole('link')).toHaveAttribute('href', '/games/second');
    fireEvent.change(query, { target: { value: 'missing' } });
    expect(screen.getByRole('status')).toHaveTextContent('검색한 게임이 기록에 없습니다.');
    fireEvent.click(screen.getByRole('button', { name: '검색어 지우기' }));
    expect(query).toHaveValue(''); expect(screen.getAllByRole('link')).toHaveLength(2);
  });
  it('offers localized browsing for empty history', () => {
    mount('/en/games/history');
    expect(screen.getByRole('link', { name: 'Browse games' })).toHaveAttribute('href', '/en/games');
    expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
  });
  it('separates storage failure and retries', () => {
    const read = vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => { throw new Error('blocked'); });
    mount(); expect(screen.getByRole('alert')).toHaveTextContent('플레이 기록을 불러오지 못했습니다.');
    expect(screen.queryByRole('link')).not.toBeInTheDocument(); read.mockRestore();
    localStorage.setItem('game_recent', JSON.stringify(plays));
    fireEvent.click(screen.getByRole('button', { name: '다시 불러오기' }));
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(screen.getAllByRole('link')).toHaveLength(2);
  });
  it('detects malformed history', () => {
    localStorage.setItem('game_recent', '{'); mount(); expect(screen.getByRole('alert')).toBeInTheDocument();
  });
  it('resets filter and stale list on account change and logout', () => {
    localStorage.setItem('game_recent', JSON.stringify(plays)); mount();
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'missing' } });
    localStorage.setItem('game_recent', JSON.stringify([plays[1]]));
    act(() => { identity.owner = 'member-b'; window.dispatchEvent(new Event('portal-auth-changed')); });
    expect(screen.getByRole('searchbox')).toHaveValue('');
    expect(screen.getAllByRole('link')).toHaveLength(1);
    expect(screen.getByRole('link')).toHaveAttribute('href', '/games/second');
    localStorage.removeItem('game_recent');
    act(() => { identity.owner = null; window.dispatchEvent(new StorageEvent('storage', { key: 'portal_auth_revision' })); });
    expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
    expect(screen.getByRole('link', { name: '게임 찾기' })).toBeInTheDocument();
  });
});
