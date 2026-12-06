import { MemoryRouter } from 'react-router-dom';
import { render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { expect, it, vi } from 'vitest';
const gate = vi.hoisted(() => ({ ready: false }));
vi.mock('../../../hooks/useNearViewport', () => ({ useNearViewport: () => [() => {}, gate.ready] }));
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

it('서비스마다 섹션이 서고(상품은 없다), 목록 요청은 그 구역이 화면 가까이 올 때까지 미룬다', async () => {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const content = () => <QueryClientProvider client={client}><MemoryRouter><DrawSections /></MemoryRouter></QueryClientProvider>;
  const view = render(content());

  // 섹션 셋의 제목은 목록을 받기 전에도 보인다. 누르면 시트가 열리던 카드는 없다
  expect(screen.getAllByRole('heading', { level: 2 }).map((h) => h.textContent)).toEqual(
    expect.arrayContaining(['관광지 뽑기', '게임 뽑기', '글 뽑기']),
  );
  expect(screen.queryByText('상품 뽑기')).toBeNull();
  expect(document.querySelector('[aria-haspopup="dialog"]')).toBeNull();
  expect(screen.getByRole('link', { name: /관광 지도에서 직접 찾기/ })).toHaveAttribute('href', 'https://place.1989v.com');
  for (const call of [fetchAdministrativeRegions, listGames, fetchPosts]) expect(call).not.toHaveBeenCalled();

  gate.ready = true;
  view.rerender(content());
  await waitFor(() => { for (const call of [fetchAdministrativeRegions, listGames, fetchPosts]) expect(call).toHaveBeenCalledOnce(); });
  // 메인은 상품 목록을 부르지 않고, 관광지는 지역이 걸린 뒤에야 부른다
  expect(fetchProducts).not.toHaveBeenCalled();
  expect(searchAttractions).not.toHaveBeenCalled();

  // 목록이 비어 있으면 장치 대신 빈 상태가 선다 — 섹션마다 하나씩
  await waitFor(() => expect(screen.getAllByText('지금은 뽑을 항목이 없습니다.').length).toBeGreaterThanOrEqual(2));
  expect(screen.queryByRole('button', { name: '주사위 굴리기' })).toBeNull();
});
