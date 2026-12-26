import { act, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import PartyPage from '../PartyPage';
import { EMPTY_STATE } from '../partyRelay';
import { usePartyRoom } from '../usePartyRoom';
import { openVote, castBallot, type VoteView } from '../../../api/partyApi';

const api = vi.hoisted(() => ({ host: vi.fn(), join: vi.fn(), leave: vi.fn(), shareRoster: vi.fn(), claimName: vi.fn(), startRound: vi.fn() }));
vi.mock('../usePartyRoom', () => ({ usePartyRoom: vi.fn() }));
vi.mock('../../../api/gameApi', () => ({ getGameLang: () => 'ko', listGames: vi.fn().mockResolvedValue({ content: ['alpha', 'beta'].map(slug => ({ slug, title: slug, tags: ['roster-ready', 'interactive-party'] })) }), displayTitle: (g: { title: string }) => g.title }));
vi.mock('../../../api/partyApi', () => ({ openVote: vi.fn(), castBallot: vi.fn() }));
vi.mock('../../../auth/auth', () => ({ isLoggedIn: () => false }));
const openedVote: VoteView = { open: true, candidates: ['alpha', 'beta'], tally: {}, submitted: 0, winner: null };
const closedVote: VoteView = { ...openedVote, open: false, winner: 'alpha' };
function deferred<T>() {
  let resolve!: (value: T) => void;
  let reject!: (error: Error) => void;
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
const healthyRoom = () => ({ ...EMPTY_STATE, room: 'ABC234', seat: 0, token: 'token-a', connected: true, roster: { names: [], taken: {} }, occupied: [0], cfg: null });
let room = healthyRoom();
function tree(path = '/party') {
  return <MemoryRouter initialEntries={[path]}><Routes>
    <Route path="/party" element={<PartyPage />} />
    <Route path="/party/:room" element={<PartyPage />} />
    <Route path="/games/:game" element={<p>Game started</p>} />
  </Routes></MemoryRouter>;
}
async function setupVote() {
  fireEvent.change(screen.getByRole('textbox', { name: '이름 (줄바꿈 또는 쉼표)' }), { target: { value: 'A,B' } });
  fireEvent.click(screen.getByRole('button', { name: '게임 고르기' }));
  fireEvent.click(screen.getByRole('button', { name: '참여형 함께 조작하는 게임' }));
  fireEvent.click(screen.getByRole('button', { name: '투표로 정하기' }));
  await act(async () => {});
}
beforeEach(() => {
  vi.clearAllMocks();
  room = healthyRoom();
  vi.mocked(usePartyRoom).mockImplementation(() => ({ ...api, room }));
  vi.mocked(openVote).mockResolvedValue(openedVote);
  vi.mocked(castBallot).mockResolvedValue(openedVote);
});

describe('room-scoped vote responses', () => {
  it.each(['open', 'ballot'] as const)('ignores late %s success after disconnect and replacement room', async (kind) => {
    const pending = deferred<VoteView>();
    if (kind === 'open') vi.mocked(openVote).mockReturnValue(pending.promise);
    else vi.mocked(castBallot).mockReturnValue(pending.promise);
    const view = render(tree());
    await act(async () => {});
    await setupVote();
    if (kind === 'ballot') fireEvent.click(screen.getByRole('button', { name: 'alpha' }));
    room = { ...room, lost: true, connected: false };
    view.rerender(tree());
    fireEvent.click(screen.getByRole('button', { name: '새 방 만들기' }));
    room = { ...healthyRoom(), room: 'BCD345', token: 'token-b' };
    view.rerender(tree());
    await act(async () => { pending.resolve(closedVote); });
    expect(api.startRound).not.toHaveBeenCalled();
    expect(screen.queryByText('게임 투표')).toBeNull();
    expect(screen.getByRole('button', { name: '게임 고르기' })).toBeInTheDocument();
  });
  it.each(['open', 'ballot'] as const)('ignores late %s failure and releases pending state on disconnect', async (kind) => {
    const pending = deferred<VoteView>();
    if (kind === 'open') vi.mocked(openVote).mockReturnValueOnce(pending.promise);
    else vi.mocked(castBallot).mockReturnValueOnce(pending.promise);
    const view = render(tree());
    await act(async () => {});
    await setupVote();
    if (kind === 'ballot') {
      fireEvent.click(screen.getByRole('button', { name: 'alpha' }));
      expect(screen.getByRole('button', { name: 'beta' })).toBeDisabled();
    } else expect(screen.getByRole('button', { name: '투표로 정하기' })).toBeDisabled();
    room = { ...room, connected: false, lost: true };
    view.rerender(tree());
    await act(async () => { pending.reject(new Error('stale')); });
    expect(screen.queryByText(/투표를 열지 못|투표하지 못/)).toBeNull();
    room = { ...healthyRoom(), token: 'fresh-token' };
    view.rerender(tree());
    await setupVote();
    expect(screen.getByRole('button', { name: 'alpha' })).toBeEnabled();
  });
  it('starts the current room once after a valid final ballot', async () => {
    const pending = deferred<VoteView>();
    vi.mocked(castBallot).mockReturnValue(pending.promise);
    render(tree());
    await act(async () => {});
    await setupVote();
    fireEvent.click(screen.getByRole('button', { name: 'alpha' }));
    fireEvent.click(screen.getByRole('button', { name: 'beta' }));
    expect(castBallot).toHaveBeenCalledTimes(1);
    await act(async () => { pending.resolve(closedVote); });
    expect(api.startRound).toHaveBeenCalledTimes(1);
    expect(api.startRound).toHaveBeenCalledWith(expect.objectContaining({ game: 'alpha', room: 'ABC234' }));
    expect(screen.getByText('Game started')).toBeInTheDocument();
  });
});

describe('room-scoped clipboard results', () => {
  it.each(['success', 'failure'] as const)('ignores late %s after changing the invitation route', async (result) => {
    const pending = deferred<void>();
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: vi.fn().mockReturnValue(pending.promise) } });
    render(tree('/party/ABC234'));
    await act(async () => {});
    fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
    fireEvent.change(screen.getByLabelText('방 코드 또는 초대 링크'), { target: { value: 'BCD345' } });
    fireEvent.click(screen.getByRole('button', { name: '입장하기' }));
    await act(async () => { if (result === 'success') pending.resolve(); else pending.reject(new Error('denied')); });
    expect(api.join).toHaveBeenLastCalledWith('BCD345');
    expect(screen.queryByText('초대 링크를 복사했습니다.')).toBeNull();
    expect(screen.queryByLabelText('초대 링크 직접 복사')).toBeNull();
  });
  it('clears existing copy denial when only the route changes', async () => {
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: vi.fn().mockRejectedValue(new Error('denied')) } });
    render(tree('/party/ABC234'));
    await act(async () => {});
    fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
    await screen.findByLabelText('초대 링크 직접 복사');
    fireEvent.change(screen.getByLabelText('방 코드 또는 초대 링크'), { target: { value: 'BCD345' } });
    fireEvent.click(screen.getByRole('button', { name: '입장하기' }));
    expect(screen.queryByLabelText('초대 링크 직접 복사')).toBeNull();
  });
  it('keeps the latest copy result when earlier same-link request fails last', async () => {
    const first = deferred<void>();
    const second = deferred<void>();
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: vi.fn().mockReturnValueOnce(first.promise).mockReturnValueOnce(second.promise) } });
    render(tree());
    await act(async () => {});
    fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
    fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
    await act(async () => { second.resolve(); });
    await act(async () => { first.reject(new Error('older denial')); });
    expect(screen.getByText('초대 링크를 복사했습니다.')).toBeInTheDocument();
    expect(screen.queryByLabelText('초대 링크 직접 복사')).toBeNull();
  });
});

it('releases pending state after a valid current ballot without starting an open vote', async () => {
  const pending = deferred<VoteView>();
  vi.mocked(castBallot).mockReturnValue(pending.promise);
  render(tree());
  await act(async () => {});
  await setupVote();
  fireEvent.click(screen.getByRole('button', { name: 'alpha' }));
  await act(async () => { pending.resolve(openedVote); });
  expect(screen.getByRole('button', { name: 'alpha' })).toBeEnabled();
  expect(api.startRound).not.toHaveBeenCalled();
});
it.each(['success', 'failure'] as const)('ignores pending vote %s after unmount', async (result) => {
  const pending = deferred<VoteView>();
  vi.mocked(openVote).mockReturnValue(pending.promise);
  const view = render(tree());
  await act(async () => {});
  await setupVote();
  view.unmount();
  await act(async () => { if (result === 'success') pending.resolve(closedVote); else pending.reject(new Error('late')); });
  expect(api.startRound).not.toHaveBeenCalled();
});
