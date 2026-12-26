import { act, cleanup, createEvent, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fetchProducts, searchProducts, suggestProducts } from '../api/shopApi';
import ShopPage from './ShopPage';

vi.mock('../components/ShopHeader', () => ({ default: () => null }));
vi.mock('../components/Footer', () => ({ default: () => null }));
vi.mock('../components/draw/DrawPanel', () => ({
  default: ({ items, onGo }: { items: typeof product[] | null; onGo: (item: typeof product) => void }) =>
    items?.length ? <button onClick={() => onGo(items[0])}>Open drawn product</button> : null,
}));
vi.mock('../components/favorite/FavoriteButton', () => ({ default: () => null }));
vi.mock('../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
vi.mock('../seo/useSeo', () => ({ useSeo: () => {} }));
vi.mock('../auth/auth', () => ({ getUserId: () => null }));
vi.mock('../api/shopApi', () => ({
  fetchProducts: vi.fn(), searchProducts: vi.fn(), suggestProducts: vi.fn(),
  postImpressions: vi.fn().mockResolvedValue(undefined),
  postClick: vi.fn().mockResolvedValue(undefined),
  extractErrorMessage: (_error: unknown, fallback: string) => fallback,
}));

const product = { id: '17', name: 'Canvas bag', price: 12000, status: 'ACTIVE', categoryId: 'bags', position: 1 };
const result = { searchId: 'search-1', products: [product], totalElements: 65, totalPages: 4, currentPage: 0 };

function LocationProbe() {
  const location = useLocation();
  const navigate = useNavigate();
  return <>
    <output data-testid="location">{location.pathname}{location.search}</output>
    <output data-testid="route-state">{JSON.stringify(location.state)}</output>
    <button onClick={() => navigate(-1)}>Back in test</button>
  </>;
}

function openShop(entry = '/shop') {
  return render(<MemoryRouter initialEntries={[entry]}>
    <LocationProbe />
    <Routes>
      <Route path="/shop" element={<ShopPage />} />
      <Route path="/shop/products/:id" element={<div>Product detail</div>} />
    </Routes>
  </MemoryRouter>);
}

beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(fetchProducts).mockResolvedValue({ products: [], totalElements: 0, totalPages: 0 });
  vi.mocked(searchProducts).mockResolvedValue(result);
  vi.mocked(suggestProducts).mockResolvedValue([]);
});
afterEach(cleanup);

describe('shop browsing continuity', () => {
  it('restores a shared query and one-based page, then keeps them when returning from a card', async () => {
    openShop('/shop?q=bag&page=3');
    expect(screen.getByRole('combobox', { name: '상품 검색' })).toHaveValue('bag');
    await waitFor(() => expect(searchProducts).toHaveBeenCalledWith('bag', 2, 20));
    fireEvent.click(await screen.findByRole('button', { name: /Canvas bag/ }));
    expect(screen.getByTestId('location')).toHaveTextContent('/shop/products/17');
    expect(JSON.parse(screen.getByTestId('route-state').textContent!)).toMatchObject({ shopReturnTo: '/shop?q=bag&page=3' });
    fireEvent.click(screen.getByRole('button', { name: 'Back in test' }));
    expect(screen.getByRole('combobox', { name: '상품 검색' })).toHaveValue('bag');
    await waitFor(() => expect(searchProducts).toHaveBeenCalledWith('bag', 2, 20));
  });

  it('updates the URL when paging and resets the page when submitting another query', async () => {
    openShop('/shop?q=bag&page=2');
    await screen.findByRole('button', { name: /Canvas bag/ });
    fireEvent.click(screen.getByRole('button', { name: '다음' }));
    await waitFor(() => expect(searchProducts).toHaveBeenCalledWith('bag', 2, 20));
    expect(new URLSearchParams(screen.getByTestId('location').textContent!.split('?')[1]).get('page')).toBe('3');
    fireEvent.change(screen.getByRole('combobox', { name: '상품 검색' }), { target: { value: 'shoes' } });
    fireEvent.click(screen.getByRole('button', { name: '검색' }));
    await waitFor(() => expect(searchProducts).toHaveBeenCalledWith('shoes', 0, 20));
    const params = new URLSearchParams(screen.getByTestId('location').textContent!.split('?')[1]);
    expect(params.get('q')).toBe('shoes');
    expect([null, '1']).toContain(params.get('page'));
  });

  it('clears both query and page from an empty search', async () => {
    vi.mocked(searchProducts).mockResolvedValue({ ...result, products: [], totalElements: 0, totalPages: 0 });
    openShop('/shop?q=missing&page=3');
    const clear = await screen.findByRole('button', { name: '전체 상품 보기' });
    fireEvent.click(clear);
    await waitFor(() => expect(fetchProducts).toHaveBeenCalledWith(0, 20));
    expect(screen.getByRole('combobox', { name: '상품 검색' })).toHaveValue('');
    const params = new URLSearchParams(screen.getByTestId('location').textContent!.split('?')[1]);
    expect(params.has('q')).toBe(false);
    expect([null, '1']).toContain(params.get('page'));
  });

  it('retries the failed request without losing the query or page', async () => {
    vi.mocked(searchProducts).mockRejectedValueOnce(new Error('offline'));
    openShop('/shop?q=bag&page=2');
    fireEvent.click(await screen.findByRole('button', { name: '다시 시도' }));
    await screen.findByRole('button', { name: /Canvas bag/ });
    expect(vi.mocked(searchProducts).mock.calls.filter(([, page, size]) => page === 1 && size === 20)).toHaveLength(2);
    expect(screen.getByTestId('location')).toHaveTextContent('/shop?q=bag&page=2');
  });

  it('selects a suggestion with the keyboard', async () => {
    vi.mocked(suggestProducts).mockResolvedValue([{ id: '17', name: 'Canvas bag' }]);
    openShop();
    const input = screen.getByRole('combobox', { name: '상품 검색' });
    fireEvent.focus(input);
    fireEvent.change(input, { target: { value: 'Can' } });
    await screen.findByRole('option');
    fireEvent.keyDown(input, { key: 'ArrowDown' });
    expect(input).toHaveAttribute('aria-activedescendant');
    fireEvent.keyDown(input, { key: 'Enter' });
    await waitFor(() => expect(searchProducts).toHaveBeenCalledWith('Canvas bag', 0, 20));
    expect(input).toHaveValue('Canvas bag');
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();
  });

  it.each(['card', 'draw'])('canonicalizes a trailing-slash return target from the %s', async (source) => {
    openShop('/shop/?q=bag&page=2');
    const target = source === 'card'
      ? await screen.findByRole('button', { name: /Canvas bag/ })
      : await screen.findByRole('button', { name: 'Open drawn product' });
    fireEvent.click(target);
    expect(screen.getByTestId('location')).toHaveTextContent('/shop/products/17');
    expect(JSON.parse(screen.getByTestId('route-state').textContent!)).toEqual({ shopReturnTo: '/shop?q=bag&page=2' });
  });

  it('dismisses visible suggestions on first Escape and permits native clear on the next', async () => {
    vi.mocked(suggestProducts).mockResolvedValue([{ id: '17', name: 'Canvas bag' }]);
    openShop();
    const input = screen.getByRole('combobox', { name: '상품 검색' });
    fireEvent.change(input, { target: { value: 'Can' } });
    await screen.findByRole('option');
    fireEvent.keyDown(input, { key: 'ArrowDown' });
    const firstEscape = createEvent.keyDown(input, { key: 'Escape', cancelable: true });
    fireEvent(input, firstEscape);
    expect(firstEscape.defaultPrevented).toBe(true);
    expect(input).toHaveValue('Can');
    expect(input).not.toHaveAttribute('aria-activedescendant');
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();
    const secondEscape = createEvent.keyDown(input, { key: 'Escape', cancelable: true });
    fireEvent(input, secondEscape);
    expect(secondEscape.defaultPrevented).toBe(false);
    // jsdom does not implement the search input's native Escape clear action.
    if (!secondEscape.defaultPrevented) fireEvent.change(input, { target: { value: '' } });
    expect(input).toHaveValue('');
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();
  });

  it('invalidates pending suggestions when Escape is pressed before the popup appears', async () => {
    let resolveSuggestions!: (items: { id: string; name: string }[]) => void;
    vi.mocked(suggestProducts).mockReturnValue(new Promise((resolve) => { resolveSuggestions = resolve; }));
    openShop();
    const input = screen.getByRole('combobox', { name: '상품 검색' });
    fireEvent.change(input, { target: { value: 'Can' } });
    await waitFor(() => expect(suggestProducts).toHaveBeenCalledWith('Can'));
    const escape = createEvent.keyDown(input, { key: 'Escape', cancelable: true });
    fireEvent(input, escape);
    expect(escape.defaultPrevented).toBe(false);
    await act(async () => { resolveSuggestions([{ id: '17', name: 'Canvas bag' }]); });
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();
    fireEvent.focus(input);
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();
  });

});
