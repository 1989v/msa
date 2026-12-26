import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import ShopProductDetailPage from './ShopProductDetailPage';
import { fetchProduct } from '../api/shopApi';

vi.mock('../components/ShopHeader', () => ({ default: () => null }));
vi.mock('../components/favorite/FavoriteButton', () => ({ default: () => null }));
vi.mock('../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
vi.mock('../seo/useSeo', () => ({ useSeo: () => {} }));
vi.mock('../api/shopApi', async () => ({ ...(await vi.importActual('../api/shopApi')), fetchProduct: vi.fn() }));

function ListLocation() {
  const location = useLocation();
  return <output data-testid="list-location">{location.pathname + location.search}</output>;
}
function mount(state?: unknown) {
  render(<MemoryRouter initialEntries={[{ pathname: '/shop/products/1', state }]}><Routes>
    <Route path="/shop/products/:id" element={<ShopProductDetailPage />} />
    <Route path="/shop" element={<ListLocation />} />
  </Routes></MemoryRouter>);
}
beforeEach(() => {
  vi.mocked(fetchProduct).mockReset();
  vi.mocked(fetchProduct).mockImplementation(() => new Promise(() => {}));
});
afterEach(cleanup);

describe('product detail return to listing', () => {
  it('returns to the previous query and page while loading', () => {
    mount({ shopReturnTo: '/shop?q=%EC%9A%B0%EC%82%B0&page=2' });
    const link = screen.getByRole('link', { name: '상품 목록으로' });
    expect(link).toHaveAttribute('href', '/shop?q=%EC%9A%B0%EC%82%B0&page=2');
    fireEvent.click(link);
    expect(screen.getByTestId('list-location')).toHaveTextContent('/shop?q=%EC%9A%B0%EC%82%B0&page=2');
  });
  it('offers the return link after a successful request', async () => {
    vi.mocked(fetchProduct).mockResolvedValue({ id: 1, name: '우산', price: 10000, stock: 3, status: 'ACTIVE' });
    mount({ shopReturnTo: '/shop?page=2' });
    expect(await screen.findByRole('heading', { name: '우산' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '상품 목록으로' })).toHaveAttribute('href', '/shop?page=2');
  });
  it('keeps the return link after a failed request', async () => {
    vi.mocked(fetchProduct).mockRejectedValue(new Error('unavailable'));
    mount({ shopReturnTo: '/shop?q=umbrella' });
    expect(await screen.findByRole('alert')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '상품 목록으로' })).toHaveAttribute('href', '/shop?q=umbrella');
  });
  it('falls back to the list for direct visits', () => {
    mount();
    fireEvent.click(screen.getByRole('link', { name: '상품 목록으로' }));
    expect(screen.getByTestId('list-location')).toHaveTextContent('/shop');
  });
  it.each(['https://example.com/shop', '//example.com/shop', '/shop/cart', '/shopping', '/shop#other', '/shop?x=1#other', '/shop?x=\\evil', '/shop?x=\nvalue', '/shop\n', 123, null])('rejects invalid destination %j', (shopReturnTo) => {
    mount({ shopReturnTo });
    expect(screen.getByRole('link', { name: '상품 목록으로' })).toHaveAttribute('href', '/shop');
  });
});
