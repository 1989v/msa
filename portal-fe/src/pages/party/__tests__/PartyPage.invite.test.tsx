import { StrictMode } from 'react';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import PartyPage from '../PartyPage';
import { EMPTY_STATE } from '../partyRelay';
import { usePartyRoom } from '../usePartyRoom';
const api = vi.hoisted(() => ({ host: vi.fn(), join: vi.fn(), shareRoster: vi.fn(), claimName: vi.fn(), startRound: vi.fn(), leave: vi.fn() }));
vi.mock('../usePartyRoom', () => ({ usePartyRoom: vi.fn() }));
vi.mock('../../../api/gameApi', () => ({ getGameLang: () => 'ko', listGames: vi.fn().mockResolvedValue({ content: [] }), displayTitle: () => '' }));
vi.mock('../../../auth/auth', () => ({ isLoggedIn: () => false }));
function page(path: string, invitationRoot = false) { return render(<MemoryRouter initialEntries={[path]}><Routes>
  <Route path="/" element={<PartyPage invitationRoot={invitationRoot} />} />
  <Route path="/party/:room" element={<PartyPage />} /><Route path="/en/party/:room" element={<PartyPage />} />
  <Route path="/party" element={<PartyPage />} />
</Routes></MemoryRouter>); }
beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, connected: false, roster: { names: [], taken: {} }, occupied: [], cfg: null } });
});
describe('invitation page never silently becomes a host', () => {
  it.each(['/?r=', '/?r=ABC234&r=ABC234', '/party/INVALID', '/en/party/ABC123'])('blocks %s and allows corrected fresh join', async (path) => {
    page(path, true); expect(api.host).not.toHaveBeenCalled(); expect(api.join).not.toHaveBeenCalled();
    expect(screen.getByRole('alert')).toHaveTextContent('초대 코드 형식');
    fireEvent.change(screen.getByLabelText('방 코드 또는 초대 링크'), { target: { value: 'abc-234' } });
    fireEvent.click(screen.getByRole('button', { name: '입장하기' }));
    await waitFor(() => expect(api.join).toHaveBeenCalledWith('ABC234'));
    expect(api.host).not.toHaveBeenCalled();
  });
  it.each(['/party/ABC234', '/en/party/ABC234', '/?r=ABC234'])('joins %s, supports same-code retry after unknown/closed room', async (path) => {
    const room = { ...EMPTY_STATE, error: '그 방이 없습니다. 코드를 다시 확인하거나 새 방을 여세요.', connected: true, roster: { names: [], taken: {} }, occupied: [], cfg: null };
    vi.mocked(usePartyRoom).mockReturnValue({ ...api, room });
    await act(async () => { page(path, true); }); expect(api.join).toHaveBeenCalledTimes(1); expect(api.host).not.toHaveBeenCalled();
    expect(screen.getByText(/그 방이 없습니다/)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('방 코드 또는 초대 링크'), { target: { value: 'ABC234' } });
    fireEvent.click(screen.getByRole('button', { name: '입장하기' }));
    expect(api.join).toHaveBeenCalledTimes(2);
  });
  it('copies only after click and never reports failed clipboard as success', async () => {
    const copy = vi.fn().mockRejectedValue(new Error('denied'));
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: copy } });
    vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, room: 'ABC234', connected: true, roster: { names: [], taken: {} }, occupied: [], cfg: null } });
    page('/party'); expect(copy).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
    await screen.findByText(/복사가 막혀/); expect(screen.queryByText('복사됨')).toBeNull();
    expect(copy).toHaveBeenCalledWith(`${window.location.origin}/?r=ABC234`);
  });
});


it('StrictMode socket cleanup opens a fresh join on the second setup', async () => {
  await act(async () => { render(<StrictMode><MemoryRouter initialEntries={['/party/ABC234']}><Routes>
    <Route path="/party/:room" element={<PartyPage />} />
  </Routes></MemoryRouter></StrictMode>); });
  expect(api.join).toHaveBeenCalledTimes(2);
  expect(api.leave).toHaveBeenCalledTimes(1);
  expect(api.host).not.toHaveBeenCalled();
});
it('invalid invitations never consume a stale previous room start', async () => {
  localStorage.removeItem('kgd.party.v1');
  vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, room: 'ABC234', connected: true, roster: { names: [], taken: {} }, occupied: [], cfg: { game: 'marble-race', names: ['A', 'B'], mode: 'last' } } });
  await act(async () => { page('/?r=', true); });
  expect(screen.getByRole('alert')).toHaveTextContent('초대 코드 형식');
  expect(localStorage.getItem('kgd.party.v1')).toBeNull();
  expect(api.join).not.toHaveBeenCalled(); expect(api.host).not.toHaveBeenCalled();
});

it('clears prior public draw signals on a private room and never puts its code or names in metadata', async () => {
  document.head.innerHTML = '<link rel="canonical" href="https://game.1989v.com/draw"><link data-seo-multi rel="alternate" hreflang="en" href="https://game.1989v.com/en/draw"><meta name="description" content="Public draw"><script data-seo-multi type="application/ld+json">{"name":"Public draw"}</script>';
  await act(async () => { page('/party/ABC234'); });
  expect(document.querySelector('meta[name="robots"]')).toHaveAttribute('content', 'noindex, follow');
  expect(document.querySelector('link[rel="canonical"]')).toBeNull();
  expect(document.querySelector('link[hreflang]')).toBeNull();
  expect(document.querySelector('meta[name="description"]')).toBeNull();
  expect(document.querySelector('script[type="application/ld+json"]')).toBeNull();
  expect(document.title).toBe('친구와 함께하기 | 1989v 게임');
  expect(document.head.textContent).not.toContain('ABC234');
});

it('selects a usable invitation URL after clipboard denial', async () => {
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: vi.fn().mockRejectedValue(new Error('denied')) } });
  vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, room: 'ABC234', connected: true, roster: { names: [], taken: {} }, occupied: [], cfg: null } });
  page('/party');
  fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
  const fallback = await screen.findByLabelText('초대 링크 직접 복사');
  expect(fallback).toHaveValue(`${window.location.origin}/?r=ABC234`);
  expect(fallback).toHaveFocus();
  expect(fallback).toHaveAttribute('readonly');
});
it('rejoins a disconnected guest only on explicit retry', async () => {
  vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, lost: true, room: 'ABC234', connected: false, roster: { names: ['민수'], taken: {} }, occupied: [], cfg: null } });
  await act(async () => { page('/party/ABC234'); });
  expect(api.join).toHaveBeenCalledTimes(1);
  expect(screen.getByRole('button', { name: '민수' })).toBeDisabled();
  fireEvent.click(screen.getByRole('button', { name: '다시 입장하기' }));
  expect(api.join).toHaveBeenCalledTimes(2);
  expect(api.host).not.toHaveBeenCalled();
});
it('creates a replacement host room only on explicit action', async () => {
  vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, lost: true, connected: false, roster: { names: [], taken: {} }, occupied: [], cfg: null } });
  await act(async () => { page('/party'); });
  expect(api.host).toHaveBeenCalledTimes(1);
  fireEvent.click(screen.getByRole('button', { name: '새 방 만들기' }));
  expect(api.host).toHaveBeenCalledTimes(2);
  expect(api.host).toHaveBeenLastCalledWith(16);
});
it('keeps distinct participant names and exposes count controls', async () => {
  await act(async () => { page('/party'); });
  fireEvent.change(screen.getByRole('textbox', { name: '이름 (줄바꿈 또는 쉼표)' }), { target: { value: '민수, 민수, 영희' } });
  expect(screen.getByText(/참가자 2\/12명/)).toBeInTheDocument();
  expect(screen.getAllByRole('checkbox', { name: '민수' })).toHaveLength(1);
  expect(screen.getByRole('button', { name: '뽑을 인원 늘리기' })).toBeDisabled();
  expect(screen.getByRole('button', { name: /인원 뽑기/ })).toHaveAttribute('aria-pressed', 'true');
});
it('links invitation validation to its input and clears it when edited', async () => {
  await act(async () => { page('/party/ABC234'); });
  const input = screen.getByLabelText('방 코드 또는 초대 링크');
  fireEvent.click(screen.getByRole('button', { name: '입장하기' }));
  expect(input).toHaveAttribute('aria-invalid', 'true');
  expect(input).toHaveAccessibleDescription('6자리 방 코드를 입력하거나 초대 링크를 붙여 넣으세요.');
  fireEvent.change(input, { target: { value: 'ABC234' } });
  expect(input).toHaveAttribute('aria-invalid', 'false');
});

it.each([
  { lost: true, connected: false, error: null },
  { lost: false, connected: false, error: '연결하지 못했습니다.' },
])('hides stale invitations and connecting text after connection failure: %o', async (state) => {
  vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, ...state, room: 'ABC234', roster: { names: [], taken: {} }, occupied: [], cfg: null } });
  await act(async () => { page('/party/ABC234'); });
  expect(screen.queryByRole('region', { name: '초대' })).toBeNull();
  expect(screen.queryByRole('img', { name: '초대 링크 QR' })).toBeNull();
  expect(screen.queryByText('초대 방에 연결 중…')).toBeNull();
  expect(screen.getByRole('button', { name: '다시 입장하기' })).toBeInTheDocument();
});
it('keeps a healthy room invitation when an in-room action fails', async () => {
  vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, room: 'ABC234', connected: true, error: '이미 선택한 이름입니다.', roster: { names: [], taken: {} }, occupied: [], cfg: null } });
  await act(async () => { page('/party/ABC234'); });
  expect(screen.getByRole('button', { name: '링크 복사' })).toBeInTheDocument();
  expect(screen.queryByRole('button', { name: '다시 입장하기' })).toBeNull();
});
it('clears clipboard fallback and denial after a successful retry', async () => {
  const copy = vi.fn().mockRejectedValueOnce(new Error('denied')).mockResolvedValue(undefined);
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: copy } });
  vi.mocked(usePartyRoom).mockReturnValue({ ...api, room: { ...EMPTY_STATE, room: 'ABC234', connected: true, roster: { names: [], taken: {} }, occupied: [], cfg: null } });
  page('/party');
  fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
  await screen.findByLabelText('초대 링크 직접 복사');
  fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
  await screen.findByText('초대 링크를 복사했습니다.');
  expect(screen.queryByLabelText('초대 링크 직접 복사')).toBeNull();
  expect(screen.queryByText(/복사가 막혀/)).toBeNull();
});
