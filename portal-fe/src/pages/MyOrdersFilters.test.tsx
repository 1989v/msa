import { fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fetchMyOrders, type MyOrder } from '../api/shopApi';
import MyOrdersPage from './MyOrdersPage';

vi.mock('../api/shopApi', () => ({
  fetchMyOrders: vi.fn(),
  extractErrorMessage: (_error: unknown, fallback: string) => fallback,
}));
vi.mock('../auth/auth', () => ({
  isLoggedIn: () => true,
  buildLoginHref: () => '/login',
}));
vi.mock('../components/ShopHeader', () => ({ default: () => <header>쇼핑</header> }));
vi.mock('../hooks/useHeritageSurface', () => ({ useHeritageSurface: vi.fn() }));
vi.mock('../seo/useSeo', () => ({ useSeo: vi.fn() }));

const orders: MyOrder[] = [
  {
    orderId: 101,
    totalAmount: 25000,
    status: 'COMPLETED',
    failureReason: null,
    refundedAmount: 0,
    createdAt: '2026-12-01T10:00:00',
    items: [
      { productId: 12, productName: 'Blue Mug', quantity: 2, unitPrice: 10000, status: 'PURCHASE_CONFIRMED' },
      { productId: 19, productName: '한지 노트', quantity: 1, unitPrice: 5000, status: 'PURCHASE_CONFIRMED' },
    ],
  },
  {
    orderId: 102,
    totalAmount: 7000,
    status: 'CANCELLED',
    failureReason: null,
    refundedAmount: 7000,
    createdAt: '2026-12-03T10:00:00',
    items: [{ productId: 70, productName: 'Red Mug', quantity: 1, unitPrice: 7000, status: 'CANCELLED' }],
  },
  {
    orderId: 103,
    totalAmount: 9000,
    status: 'PAID',
    failureReason: null,
    refundedAmount: 0,
    createdAt: '2026-12-02T10:00:00',
    items: [{ productId: 7, productName: '', quantity: 3, unitPrice: 3000, status: 'ACTIVE' }],
  },
];

function renderPage() {
  return render(<MemoryRouter><MyOrdersPage /></MemoryRouter>);
}

function productSearch() {
  return screen.getByRole('searchbox', { name: '상품 검색' });
}

function statusSelect() {
  return screen.getByRole('combobox', { name: '주문 상태' });
}

describe('주문 내역 검색', () => {
  beforeEach(() => {
    vi.mocked(fetchMyOrders).mockReset().mockResolvedValue(orders);
  });

  it('offers every order status and preserves the newest-first order without changing the fetched list', async () => {
    renderPage();
    await screen.findByRole('searchbox', { name: '상품 검색' });

    expect(within(statusSelect()).getAllByRole('option').map((option) => option.textContent)).toEqual([
      '전체', '주문 접수', '결제 확인 중', '결제 완료', '주문 확정', '배송 준비', '구매 확정', '주문 취소', '주문 실패',
    ]);
    expect(screen.getAllByRole('link').map((link) => link.textContent)).toEqual([
      '주문 102 상세', '주문 103 상세', '주문 101 상세',
    ]);
    expect(orders.map((order) => order.orderId)).toEqual([101, 102, 103]);
    expect(screen.getByRole('button', { name: '검색 조건 초기화' })).toBeDisabled();
  });

  it('combines status and trimmed case-insensitive product search while preserving the whole matching purchase', async () => {
    renderPage();
    await screen.findByRole('searchbox', { name: '상품 검색' });

    fireEvent.change(productSearch(), { target: { value: '  mUg  ' } });
    expect(screen.getAllByRole('article')).toHaveLength(2);
    fireEvent.change(statusSelect(), { target: { value: 'COMPLETED' } });

    const card = screen.getByRole('article');
    expect(within(card).getByText('Blue Mug')).toBeInTheDocument();
    expect(within(card).getByText('한지 노트')).toBeInTheDocument();
    expect(within(card).getByText('₩10,000 × 2')).toBeInTheDocument();
    expect(within(card).getByText('₩5,000 × 1')).toBeInTheDocument();
    expect(within(card).getByText('₩25,000')).toBeInTheDocument();
    expect(within(card).getByText('구매 확정')).toBeInTheDocument();
    expect(within(card).getByRole('link', { name: '주문 101 상세' })).toHaveAttribute('href', '/shop/orders/101');
    expect(screen.getByRole('status')).toHaveTextContent('전체 3건 중 1건');
    expect(fetchMyOrders).toHaveBeenCalledTimes(1);
  });

  it('finds a product with no name by its exact ID, with an optional hash', async () => {
    renderPage();
    await screen.findByRole('searchbox', { name: '상품 검색' });

    for (const query of ['7', '  #7  ']) {
      fireEvent.change(productSearch(), { target: { value: query } });
      expect(screen.getAllByRole('article')).toHaveLength(1);
      expect(screen.getByText('상품 #7')).toBeInTheDocument();
      expect(screen.queryByText('Red Mug')).not.toBeInTheDocument();
      expect(screen.getByRole('link', { name: '주문 103 상세' })).toHaveAttribute('href', '/shop/orders/103');
    }
    expect(fetchMyOrders).toHaveBeenCalledTimes(1);
  });

  it('distinguishes no matches from no orders and resets both search conditions', async () => {
    renderPage();
    await screen.findByRole('searchbox', { name: '상품 검색' });
    fireEvent.change(statusSelect(), { target: { value: 'COMPLETED' } });
    fireEvent.change(productSearch(), { target: { value: '없는 상품' } });

    expect(screen.getByText('조건에 맞는 주문이 없습니다.')).toBeInTheDocument();
    expect(screen.queryByText('아직 주문 내역이 없습니다.')).not.toBeInTheDocument();
    expect(screen.queryAllByRole('article')).toHaveLength(0);
    expect(screen.getByRole('status')).toHaveTextContent('전체 3건 중 0건');

    fireEvent.click(screen.getByRole('button', { name: '검색 조건 초기화' }));
    expect(productSearch()).toHaveValue('');
    expect(statusSelect()).toHaveValue('');
    expect(screen.getAllByRole('article')).toHaveLength(3);
    expect(screen.queryByText('조건에 맞는 주문이 없습니다.')).not.toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent('전체 3건 중 3건');
    expect(fetchMyOrders).toHaveBeenCalledTimes(1);
  });

  it('treats a whitespace-only search as empty', async () => {
    renderPage();
    await screen.findByRole('searchbox', { name: '상품 검색' });
    fireEvent.change(productSearch(), { target: { value: '   ' } });
    expect(screen.getAllByRole('article')).toHaveLength(3);
    expect(screen.getByRole('status')).toHaveTextContent('전체 3건 중 3건');
  });

  it('keeps the original empty-order message and shopping link without search controls', async () => {
    vi.mocked(fetchMyOrders).mockResolvedValue([]);
    renderPage();

    expect(await screen.findByText('아직 주문 내역이 없습니다.')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '상품 보러 가기' })).toHaveAttribute('href', '/shop');
    expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
    expect(screen.queryByText('조건에 맞는 주문이 없습니다.')).not.toBeInTheDocument();
  });

  it('does not show search controls or empty results while orders are loading', () => {
    vi.mocked(fetchMyOrders).mockReturnValue(new Promise<MyOrder[]>(() => {}));
    const { container } = renderPage();

    expect(container.querySelectorAll('.shop-skeleton-card')).toHaveLength(3);
    expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
    expect(screen.queryByText('아직 주문 내역이 없습니다.')).not.toBeInTheDocument();
    expect(screen.queryByText('조건에 맞는 주문이 없습니다.')).not.toBeInTheDocument();
  });

  it('preserves the load error without showing filters or an empty-order message', async () => {
    vi.mocked(fetchMyOrders).mockRejectedValue(new Error('request failed'));
    renderPage();

    expect(await screen.findByRole('alert')).toHaveTextContent('주문 내역을 불러오지 못했습니다.');
    expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
    expect(screen.queryByText('아직 주문 내역이 없습니다.')).not.toBeInTheDocument();
    expect(screen.queryByText('조건에 맞는 주문이 없습니다.')).not.toBeInTheDocument();
  });
});
