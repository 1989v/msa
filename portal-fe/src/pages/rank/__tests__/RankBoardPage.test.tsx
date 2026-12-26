import { fireEvent, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import RankBoardPage from '../RankBoardPage';
import { fetchRankingBoard, type RankingBoardDetail } from '../../../api/rankingApi';
import { useCafeDesktop } from '../useCafeDesktop';
vi.mock('../../../api/rankingApi', () => ({ fetchRankingBoard: vi.fn() }));
vi.mock('../useCafeDesktop', () => ({ useCafeDesktop: vi.fn(() => false) }));
vi.mock('../RankWebNav', () => ({ default: () => null }));
vi.mock('../../../components/ThemeToggle', () => ({ default: () => null }));
vi.mock('../../../components/shell/AppInstallMenu', () => ({ default: () => null }));
vi.mock('../../../components/Footer', () => ({ default: () => null }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => {} }));
const board: RankingBoardDetail = {
  slug: 'gas', title: '휘발유 가격 랭킹', subtitle: null, scopeKey: 'SEOUL', scopeName: '서울', unit: '원/L', sourceLabel: '오피넷', capturedAt: null,
  entries: [
    { rank: 2, subjectKey: 'a', subjectName: '강남 주유소', score: 1600, movement: { type: 'UP', places: 2 }, payload: { roadAddress: '서울 강남구 도로 1' } },
    { rank: 7, subjectKey: 'b', subjectName: '서울 CENTRAL 주유소', score: 1700, movement: { type: 'SAME', places: null }, payload: { roadAddress: '서울 종로구 도로 5' } },
  ],
};
function setup(state?: unknown) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(<QueryClientProvider client={client}><MemoryRouter initialEntries={[{ pathname: '/rank/gas', state }]}><Routes><Route path="/rank/:slug" element={<RankBoardPage />} /></Routes></MemoryRouter></QueryClientProvider>);
}
beforeEach(() => { vi.mocked(fetchRankingBoard).mockReset().mockResolvedValue(board); vi.mocked(useCafeDesktop).mockReturnValue(false); });
it('filters names and addresses, retains original order and restores focus on clear', async () => {
  const user = userEvent.setup(); setup();
  const input = await screen.findByRole('searchbox', { name: '이름·주소 검색' });
  await user.type(input, ' central ');
  expect(screen.getByRole('status')).toHaveTextContent('전체 2곳 중 1곳');
  const rows = within(screen.getByRole('list', { name: '랭킹 결과' })).getAllByRole('listitem');
  expect(rows).toHaveLength(1); expect(rows[0]).toHaveAttribute('value', '7');
  await user.clear(input); await user.type(input, '종로구');
  expect(screen.getByText('서울 CENTRAL 주유소')).toBeVisible();
  expect(screen.queryByText('강남 주유소')).not.toBeInTheDocument();
  await user.click(screen.getByRole('button', { name: '검색 지우기' }));
  expect(input).toHaveFocus(); expect(input).toHaveValue('');
  expect(within(screen.getByRole('list', { name: '랭킹 결과' })).getAllByRole('listitem').map(row => row.getAttribute('value'))).toEqual(['2', '7']);
});
it('announces zero matches and clears with Escape', async () => {
  const user = userEvent.setup(); setup(); const input = await screen.findByRole('searchbox');
  await user.type(input, '없는이름'); expect(screen.getByText(/검색 결과가 없습니다/)).toBeVisible();
  expect(screen.getByRole('status')).toHaveTextContent('전체 2곳 중 0곳');
  await user.keyboard('{Escape}'); expect(input).toHaveFocus(); expect(input).toHaveValue('');
  expect(screen.getByRole('status')).toHaveTextContent('전체 2곳 중 2곳');
});
it.each([false, true])('returns to encoded scope on desktop=%s', async desktop => {
  vi.mocked(useCafeDesktop).mockReturnValue(desktop); setup({ rankScope: '서울 & 경기' }); await screen.findByRole('searchbox');
  expect(screen.getByRole('link', { name: desktop ? '← 랭킹 목록' : '← 랭킹' })).toHaveAttribute('href', `/?${new URLSearchParams({ scope: '서울 & 경기' })}`);
});
it('falls back to root and identifies external directions', async () => {
  setup({ rankScope: { invalid: true } }); await screen.findByRole('searchbox');
  expect(screen.getByRole('link', { name: '← 랭킹' })).toHaveAttribute('href', '/');
  expect(screen.getByRole('link', { name: '강남 주유소 길찾기 (새 탭)' })).toHaveAttribute('target', '_blank');
});
it('retries failed requests', async () => {
  vi.mocked(fetchRankingBoard).mockRejectedValueOnce(new Error('failed')).mockResolvedValue(board);
  const user = userEvent.setup(); setup(); expect(await screen.findByRole('alert')).toHaveTextContent('랭킹을 불러오지 못했습니다.');
  await user.click(screen.getByRole('button', { name: '다시 불러오기' })); expect(await screen.findByRole('searchbox')).toBeVisible();
  expect(fetchRankingBoard).toHaveBeenCalledTimes(2);
});
it('distinguishes empty boards from empty search results', async () => {
  vi.mocked(fetchRankingBoard).mockResolvedValue({ ...board, entries: [] }); setup();
  expect(await screen.findByText('아직 집계된 순위가 없습니다.')).toBeVisible(); expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
});

it('keeps the query when Escape is pressed during Korean composition', async () => {
  const user = userEvent.setup(); setup(); const input = await screen.findByRole('searchbox');
  await user.type(input, '강남');
  fireEvent.keyDown(input, { key: 'Escape', isComposing: true });
  expect(input).toHaveValue('강남');
  expect(screen.getByRole('status')).toHaveTextContent('전체 2곳 중 1곳');
  fireEvent.keyDown(input, { key: 'Escape', isComposing: false });
  expect(input).toHaveValue('');
});
