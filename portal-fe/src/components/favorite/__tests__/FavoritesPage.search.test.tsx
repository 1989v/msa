import { render, screen, cleanup } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import FavoritesPage from '../FavoritesPage';
import { fetchFavorites, fetchCollections } from '../../../api/wishlistApi';
import { hydrate } from '../favoriteCards';
vi.mock('../../../api/wishlistApi', () => ({ fetchFavorites: vi.fn(), fetchCollections: vi.fn() }));
vi.mock('../favoriteCards', () => ({ hydrate: vi.fn() }));
vi.mock('../../../auth/auth', () => ({ isLoggedIn: () => true, buildLoginHref: () => '/login' }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => { } }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => { } }));
vi.mock('../FavoriteButton', () => ({ default: () => null }));
vi.mock('../CollectionShareBar', () => ({ default: () => null }));
vi.mock('../../Footer', () => ({ default: () => null }));
vi.mock('../FavoriteCollections', () => ({
  CollectionBar: ({ onChange }: { onChange: (value: { kind: 'unclassified' }) => void }) => <button onClick={() => onChange({ kind: 'unclassified' })}>미분류</button>,
  MoveToCollection: () => null,
}));
function open(path = '/favorites') {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[path]}>
        <FavoritesPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}
beforeEach(() => {
  vi.mocked(fetchCollections).mockResolvedValue([]);
  vi.mocked(fetchFavorites).mockResolvedValue({ items: [{ id: 1, targetKey: 'z', targetType: 'GAME', collectionId: null, createdAt: '' }, { id: 2, targetKey: 'a', targetType: 'GAME', collectionId: null, createdAt: '' }], totalCount: 150 });
  vi.mocked(hydrate).mockImplementation(async (_type, key) => ({ targetKey: key, title: key === 'z' ? 'Zulu' : 'Alpha', meta: key === 'z' ? 'Puzzle' : 'Arcade', href: `/games/${key}`, imageUrl: null, external: false }));
});
afterEach(() => {
  cleanup();
  vi.resetAllMocks();
});
it('searches descriptions locally, sorts names, clears and shows no-match', async () => {
  open();
  await screen.findByText('Zulu');
  await userEvent.selectOptions(screen.getByLabelText('정렬'), 'name');
  expect(screen.getAllByRole('link')[0]).toHaveTextContent('Alpha');
  await userEvent.type(screen.getByLabelText('불러온 항목 검색'), 'PUZZLE');
  expect(screen.queryByText('Alpha')).not.toBeInTheDocument();
  expect(screen.getByRole('status')).toHaveTextContent('불러온 2개 중 1개 표시');
  await userEvent.clear(screen.getByLabelText('불러온 항목 검색'));
  await userEvent.type(screen.getByLabelText('불러온 항목 검색'), 'missing');
  expect(screen.getByText('불러온 항목 중 검색 결과가 없습니다.')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: '검색 지우기' }));
  expect(screen.getByText('Alpha')).toBeInTheDocument();
  expect(fetchFavorites).toHaveBeenCalledTimes(1);
});
it('retries failed favorites reads', async () => {
  vi.mocked(fetchFavorites).mockRejectedValueOnce(new Error('offline'));
  open();
  await userEvent.click(await screen.findByRole('button', { name: '찜 목록 다시 불러오기' }));
  await screen.findByText('Zulu');
  expect(fetchFavorites).toHaveBeenCalledTimes(2);
});
it('missing hydration offers retry without false empty copy', async () => {
  vi.mocked(hydrate).mockResolvedValue(null);
  open();
  await screen.findByText('2개 항목을 불러오지 못했습니다.');
  expect(screen.queryByText(/찜한 게임이 없습니다/)).not.toBeInTheDocument();
  expect(screen.getByRole('button', { name: '불러오지 못한 항목 다시 시도' })).toBeInTheDocument();
});
it('offers English controls and honest loading scope', async () => {
  open('/en/favorites');
  await screen.findByLabelText('Search loaded items');
  expect(screen.getByLabelText('Sort')).toBeInTheDocument();
  expect(screen.getByText(/up to 100/)).toBeInTheDocument();
});

it('retries collections and clears search when tabs and filters change', async () => {
  vi.mocked(fetchCollections).mockRejectedValueOnce(new Error('offline'));
  open();
  await screen.findByText('Zulu');
  await userEvent.type(screen.getByLabelText('불러온 항목 검색'), 'Zulu');
  await userEvent.click(screen.getByRole('button', { name: '관광지' }));
  await userEvent.click(await screen.findByRole('button', { name: '여행 묶음 다시 불러오기' }));
  await screen.findByRole('button', { name: '미분류' });
  expect(screen.getByLabelText('불러온 항목 검색')).toHaveValue('');
  await userEvent.type(screen.getByLabelText('불러온 항목 검색'), 'Alpha');
  await userEvent.click(screen.getByRole('button', { name: '미분류' }));
  await screen.findByText('Zulu');
  expect(screen.getByLabelText('불러온 항목 검색')).toHaveValue('');
  expect(fetchFavorites).toHaveBeenLastCalledWith(expect.objectContaining({ unclassified: true }));
});
