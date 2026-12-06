import { MemoryRouter } from 'react-router-dom';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { expect, it, vi } from 'vitest';
vi.mock('../../../hooks/useReveal', () => ({ useReveal: () => () => {} }));
vi.mock('../../dispenser/useDispenser', async (original) => ({
  ...(await original<typeof import('../../dispenser/useDispenser')>()),
  useShownItems: (items: unknown) => items,
}));
vi.mock('../../favorite/FavoriteButton', () => ({ default: () => null }));
vi.mock('../../../api/placeApi', async (original) => ({
  ...(await original<typeof import('../../../api/placeApi')>()),
  fetchAdministrativeRegions: vi.fn(async () => []),
  searchAttractions: vi.fn(async () => ({ attractions: [], totalElements: 0 })),
}));
vi.mock('../../../api/gameApi', () => ({ listGames: vi.fn(async () => ({ content: [] })), displayTitle: vi.fn(), genreLabel: vi.fn() }));
vi.mock('../../../api/blogApi', () => ({ fetchPosts: vi.fn(async () => ({ items: [] })) }));
vi.mock('../../../api/shopApi', () => ({ fetchProducts: vi.fn(async () => ({ products: [] })) }));
import { fetchAdministrativeRegions, searchAttractions } from '../../../api/placeApi';
import { listGames } from '../../../api/gameApi';
import { fetchPosts } from '../../../api/blogApi';
import { fetchProducts } from '../../../api/shopApi';
import DrawSections from '../DrawSections';

it('단추 셋이 한 줄에 서고, 누른 것만 아래에 펼쳐지며 목록도 그때 부른다. 상품 뽑기는 두지 않는다', async () => {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(<QueryClientProvider client={client}><MemoryRouter><DrawSections /></MemoryRouter></QueryClientProvider>);
  const panel = document.getElementById('draw-panel')!;
  const all = [fetchAdministrativeRegions, searchAttractions, listGames, fetchPosts, fetchProducts];

  // 처음에는 단추만 — 펼친 것도, 요청도 없다. 시트를 여는 단추가 아니다
  const names = ['관광지 뽑기', '게임 뽑기', '글 뽑기'];
  for (const name of names) {
    const button = screen.getByRole('button', { name });
    expect(button).toHaveAttribute('aria-expanded', 'false');
    expect(button).not.toHaveAttribute('aria-haspopup');
  }
  // 메인에서는 상품을 뽑지 않는다 — 단추도 없다
  expect(screen.getAllByRole('button')).toHaveLength(names.length);
  expect(screen.queryByRole('button', { name: /상품/ })).toBeNull();
  expect(panel.hidden).toBe(true);
  for (const call of all) expect(call).not.toHaveBeenCalled();

  // 게임을 누르면 게임 목록만 부르고 그 장치가 아래에 선다
  fireEvent.click(screen.getByRole('button', { name: '게임 뽑기' }));
  expect(screen.getByRole('button', { name: '게임 뽑기' })).toHaveAttribute('aria-expanded', 'true');
  expect(panel.hidden).toBe(false);
  await waitFor(() => expect(listGames).toHaveBeenCalledOnce());
  for (const call of [fetchAdministrativeRegions, searchAttractions, fetchPosts, fetchProducts]) expect(call).not.toHaveBeenCalled();
  // 목록이 비어 있으면 장치 대신 빈 상태가 선다
  expect(await screen.findByText('지금은 뽑을 항목이 없습니다.')).toBeTruthy();
  expect(screen.getByRole('link', { name: /게임 전체 보기/ })).toHaveAttribute('href', 'https://game.1989v.com/');

  // 다른 것을 누르면 그것으로 바뀐다 — 관광지는 시도 목록만 받고, 관광지는 지역이 걸린 뒤에야 부른다
  fireEvent.click(screen.getByRole('button', { name: '관광지 뽑기' }));
  expect(screen.getByRole('button', { name: '게임 뽑기' })).toHaveAttribute('aria-expanded', 'false');
  await waitFor(() => expect(fetchAdministrativeRegions).toHaveBeenCalledOnce());
  expect(searchAttractions).not.toHaveBeenCalled();

  // 같은 단추를 다시 누르면 접힌다
  fireEvent.click(screen.getByRole('button', { name: '관광지 뽑기' }));
  expect(screen.getByRole('button', { name: '관광지 뽑기' })).toHaveAttribute('aria-expanded', 'false');
  expect(panel.hidden).toBe(true);
  expect(fetchPosts).not.toHaveBeenCalled();
  // 어느 단추를 눌러도 상품 목록은 부르지 않는다
  expect(fetchProducts).not.toHaveBeenCalled();
});
