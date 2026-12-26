import type React from 'react';
import { render, screen, waitFor, within } from '@testing-library/react';
import { beforeEach, expect, it, vi } from 'vitest';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import RankPage from '../RankPage';
import * as api from '../../../api/rankingApi';
vi.mock('../../../api/rankingApi', () => ({ fetchGasAreas: vi.fn(), fetchRankingBoards: vi.fn(), fetchCafeBrands: vi.fn() }));
vi.mock('../../../components/ThemeToggle', () => ({ default: () => <span>테마</span> }));
vi.mock('../../../components/shell/AppInstallMenu', () => ({ default: () => null }));
vi.mock('../../../components/Footer', () => ({ default: ({ children }: { children?: React.ReactNode }) => <footer>{children}</footer> }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
function LocationProbe() {
  const location = useLocation();
  return <output data-testid="location">{location.pathname}{location.search}|{JSON.stringify(location.state)}</output>;
}
function setup(path = '/', client = new QueryClient({ defaultOptions: { queries: { retry: false } } })) {
  render(<QueryClientProvider client={client}><MemoryRouter initialEntries={[path]}><RankPage /><LocationProbe /></MemoryRouter></QueryClientProvider>);
}
beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(api.fetchGasAreas).mockResolvedValue([]);
  vi.mocked(api.fetchRankingBoards).mockResolvedValue([]);
  vi.mocked(api.fetchCafeBrands).mockResolvedValue(['a', 'b', 'c'].map(brandSlug => ({ brandSlug, brandName: brandSlug, count: 1, checkedAt: '2026-10-24', sourceUrls: [] })));
});
it('shows the cafe comparison as a card with a drink image instead of an empty-service notice', async () => {
  setup();
  const card = await screen.findByRole('link', { name: /카페 성분 비교/ });
  expect(card.getAttribute('href')).toBe('/cafe');
  expect(card.querySelector('img')?.getAttribute('src')).toBe('/cafe/drinks/cafe-latte.webp');
  expect(await screen.findByText('카페 3곳')).toBeTruthy();
  expect(screen.queryByText(/준비 중/)).toBeNull();
  expect(screen.queryByRole('combobox', { name: '지역' })).toBeNull();
  expect(screen.queryByText(/오피넷/)).toBeNull();
});

it('discovers today events from the rank home on mobile', async () => {
  setup();
  expect(await screen.findByRole('link', { name: /오늘 뭐하지/ })).toHaveAttribute('href', '/events');
});

const board: api.RankingBoardSummary = {
  slug: 'seoul-gas', title: '서울 휘발유', subtitle: null, scopeKey: '11', scopeName: '서울',
  unit: '원/L', sourceLabel: '오피넷', capturedAt: null, entryCount: 7, topName: '서울주유소', topScore: 1600,
};
it('restores a URL region and carries it into board navigation', async () => {
  vi.mocked(api.fetchGasAreas).mockResolvedValue([{ code: '11', name: '서울' }]);
  vi.mocked(api.fetchRankingBoards).mockResolvedValue([board]);
  const user = userEvent.setup();
  setup('/?scope=11');
  expect(await screen.findByRole('combobox', { name: '지역' })).toHaveValue('11');
  expect(await screen.findByText('서울 · 랭킹 1개')).toBeTruthy();
  expect(api.fetchRankingBoards).toHaveBeenCalledWith('11');
  expect(api.fetchRankingBoards).not.toHaveBeenCalledWith(undefined);
  const results = screen.getByRole('region', { name: '지역별 주유소 랭킹' });
  expect(within(results).queryByRole('link', { name: /카페 성분 비교/ })).toBeNull();
  await user.click(screen.getByRole('link', { name: /서울 휘발유/ }));
  expect(screen.getByTestId('location')).toHaveTextContent('/boards/seoul-gas|{"rankScope":"11"}');
});
it('clears only the region query and restores focus when activated with Enter', async () => {
  vi.mocked(api.fetchGasAreas).mockResolvedValue([{ code: '11', name: '서울' }]);
  const user = userEvent.setup();
  setup('/?view=cards');
  const select = await screen.findByRole('combobox', { name: '지역' });
  await user.selectOptions(select, '11');
  await waitFor(() => expect(api.fetchRankingBoards).toHaveBeenLastCalledWith('11'));
  expect(screen.getByTestId('location')).toHaveTextContent('?view=cards&scope=11');
  screen.getByRole('button', { name: '전체 지역 보기' }).focus();
  await user.keyboard('{Enter}');
  expect(select).toHaveFocus();
  expect(select).toHaveValue('');
  expect(screen.getByTestId('location')).toHaveTextContent('/?view=cards|');
  expect(screen.queryByRole('button', { name: '전체 지역 보기' })).toBeNull();
});
it('never sends unknown scopes to the API and reports the empty fallback', async () => {
  vi.mocked(api.fetchGasAreas).mockResolvedValue([{ code: '11', name: '서울' }]);
  setup('/?scope=unknown');
  expect(await screen.findByText(/선택한 지역을 찾을 수 없어/)).toBeTruthy();
  await waitFor(() => expect(api.fetchRankingBoards).toHaveBeenCalledWith(undefined));
  expect(api.fetchRankingBoards).not.toHaveBeenCalledWith('unknown');
  expect(await screen.findByText('전체 지역 · 랭킹 0개')).toBeTruthy();
  expect(screen.getByText('아직 집계된 주유소 랭킹이 없습니다.')).toBeTruthy();
});
it('keeps services available after ranking failure and retries', async () => {
  vi.mocked(api.fetchRankingBoards).mockRejectedValueOnce(new Error('offline')).mockResolvedValueOnce([board]);
  const user = userEvent.setup();
  setup();
  expect(await screen.findByRole('alert')).toHaveTextContent('주유소 랭킹을 불러오지 못했습니다.');
  expect(screen.getByRole('link', { name: /오늘 뭐하지/ })).toHaveAttribute('href', '/events');
  await user.click(screen.getByRole('button', { name: '다시 불러오기' }));
  expect(await screen.findByRole('link', { name: /서울 휘발유/ })).toBeTruthy();
});

function cachedGlobalBoards() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  client.setQueryData(['ranking', 'boards', ''], [{
    ...board, slug: 'all-gas', title: '전체 휘발유', scopeKey: '', scopeName: '전체', capturedAt: '2026-12-26T00:00:00Z',
  }]);
  return client;
}

function expectGlobalBoardsHidden() {
  expect(screen.queryByRole('link', { name: /전체 휘발유/ })).toBeNull();
  expect(screen.queryByText('전체 지역 · 랭킹 1개')).toBeNull();
  expect(screen.queryByText(/기준$/)).toBeNull();
  expect(screen.queryByText(/오피넷/)).toBeNull();
  expect(screen.queryByText('주유소 랭킹을 불러오지 못했습니다.')).toBeNull();
  expect(screen.queryByRole('button', { name: '다시 불러오기' })).toBeNull();
}

it('hides cached global results while a URL region is still being resolved', async () => {
  vi.mocked(api.fetchGasAreas).mockReturnValue(new Promise(() => {}));
  setup('/?scope=11', cachedGlobalBoards());
  expect(screen.getByText('주유소 랭킹을 불러오는 중…')).toBeTruthy();
  expect(document.getElementById('rank-gas-results')).toHaveAttribute('aria-busy', 'true');
  expectGlobalBoardsHidden();
  expect(api.fetchRankingBoards).not.toHaveBeenCalled();
});

it('keeps cached global results hidden after region failure and while retrying to a valid region', async () => {
  let resolveAreas!: (areas: Awaited<ReturnType<typeof api.fetchGasAreas>>) => void;
  vi.mocked(api.fetchGasAreas)
    .mockRejectedValueOnce(new Error('offline'))
    .mockImplementationOnce(() => new Promise((resolve) => { resolveAreas = resolve; }));
  vi.mocked(api.fetchRankingBoards).mockResolvedValue([board]);
  const user = userEvent.setup();
  setup('/?scope=11', cachedGlobalBoards());
  expect(await screen.findByRole('alert')).toHaveTextContent('지역 목록을 불러오지 못했습니다.');
  expectGlobalBoardsHidden();
  expect(screen.queryByText('주유소 랭킹을 불러오는 중…')).toBeNull();
  expect(document.getElementById('rank-gas-results')).toHaveAttribute('aria-busy', 'false');
  expect(api.fetchRankingBoards).not.toHaveBeenCalled();

  await user.click(screen.getByRole('button', { name: '지역 다시 불러오기' }));
  expect(screen.getByText('주유소 랭킹을 불러오는 중…')).toBeTruthy();
  expect(document.getElementById('rank-gas-results')).toHaveAttribute('aria-busy', 'true');
  expectGlobalBoardsHidden();
  resolveAreas([{ code: '11', name: '서울' }]);

  expect(await screen.findByText('서울 · 랭킹 1개')).toBeTruthy();
  expect(screen.getByRole('combobox', { name: '지역' })).toHaveValue('11');
  expect(screen.getByRole('link', { name: /서울 휘발유/ })).toBeTruthy();
  expect(api.fetchRankingBoards).toHaveBeenCalledTimes(1);
  expect(api.fetchRankingBoards).toHaveBeenCalledWith('11');
  expect(screen.queryByRole('link', { name: /전체 휘발유/ })).toBeNull();
});

it('hides a cached global query error until the URL region can be resolved', async () => {
  const client = cachedGlobalBoards();
  client.getQueryCache().find({ queryKey: ['ranking', 'boards', ''], exact: true })!.setState({
    status: 'error', error: new Error('cached global failure'),
  });
  vi.mocked(api.fetchGasAreas).mockRejectedValue(new Error('offline'));
  setup('/?scope=11', client);
  expect(await screen.findByRole('alert')).toHaveTextContent('지역 목록을 불러오지 못했습니다.');
  expectGlobalBoardsHidden();
  expect(api.fetchRankingBoards).not.toHaveBeenCalled();
});

it('shows cached global boards only after an unknown URL region is successfully resolved', async () => {
  let resolveAreas!: (areas: Awaited<ReturnType<typeof api.fetchGasAreas>>) => void;
  vi.mocked(api.fetchGasAreas).mockImplementation(() => new Promise((resolve) => { resolveAreas = resolve; }));
  setup('/?scope=unknown', cachedGlobalBoards());
  expectGlobalBoardsHidden();
  resolveAreas([{ code: '11', name: '서울' }]);
  expect(await screen.findByText(/선택한 지역을 찾을 수 없어/)).toBeTruthy();
  expect(screen.getByRole('link', { name: /전체 휘발유/ })).toBeTruthy();
  expect(screen.getByText('전체 지역 · 랭킹 1개')).toBeTruthy();
  expect(screen.getByText(/기준$/)).toBeTruthy();
  expect(screen.getByText(/오피넷/)).toBeTruthy();
  expect(api.fetchRankingBoards).not.toHaveBeenCalledWith('unknown');
});
