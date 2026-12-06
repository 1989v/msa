import { MemoryRouter } from 'react-router-dom';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { expect, it, vi } from 'vitest';
const gate = vi.hoisted(() => ({ ready: false }));
vi.mock('../../../hooks/useNearViewport', () => ({ useNearViewport: () => [() => {}, gate.ready] }));
vi.mock('../../../hooks/useReveal', () => ({ useReveal: () => () => {} }));
vi.mock('../../dispenser/PickSheet', () => ({ default: () => null }));
vi.mock('../../dispenser/useDispenser', () => ({ useShownItems: (items: unknown) => items }));
vi.mock('../../favorite/FavoriteButton', () => ({ default: () => null }));
vi.mock('../../../api/placeApi', () => ({ searchAttractions: vi.fn(async () => ({ attractions: [], totalElements: 0 })) }));
vi.mock('../../../api/gameApi', () => ({ listGames: vi.fn(async () => ({ content: [] })), displayTitle: vi.fn(), genreLabel: vi.fn() }));
vi.mock('../../../api/blogApi', () => ({ fetchPosts: vi.fn(async () => ({ items: [] })) }));
vi.mock('../../../api/shopApi', () => ({ fetchProducts: vi.fn(async () => ({ products: [] })) }));
import { searchAttractions } from '../../../api/placeApi';
import { listGames } from '../../../api/gameApi';
import { fetchPosts } from '../../../api/blogApi';
import { fetchProducts } from '../../../api/shopApi';
import DrawEntries from '../DrawEntries';

it('뽑기 카드 넷은 바로 보이고, 목록 요청 넷은 이 구역이 화면 가까이 올 때까지 미룬다', async () => {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const content = () => <QueryClientProvider client={client}><MemoryRouter><DrawEntries /></MemoryRouter></QueryClientProvider>;
  const view = render(content());
  for (const call of [searchAttractions, listGames, fetchPosts, fetchProducts]) expect(call).not.toHaveBeenCalled();
  for (const name of ['관광지 뽑기', '게임 뽑기', '글 뽑기', '상품 뽑기']) {
    expect(screen.getByRole('button', { name: new RegExp(name) })).toHaveAttribute('aria-haspopup', 'dialog');
  }
  gate.ready = true;
  view.rerender(content());
  await waitFor(() => { for (const call of [searchAttractions, listGames, fetchPosts, fetchProducts]) expect(call).toHaveBeenCalledOnce(); });

  // 목록이 비어 있으면 장치 대신 빈 상태가 선다
  fireEvent.click(screen.getByRole('button', { name: /관광지 뽑기/ }));
  expect(await screen.findByText('지금은 뽑을 항목이 없습니다.')).toBeTruthy();
  expect(screen.queryByRole('button', { name: '주사위 굴리기' })).toBeNull();
});
