import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import ShopHeader from '../components/ShopHeader';
import { portalTitle, portalUrl } from '../seo/copy.mjs';
import { useSeo } from '../seo/useSeo';
import {
  fetchMyOrders,
  extractErrorMessage,
  type MyOrder,
  type OrderStatus,
} from '../api/shopApi';
import { isLoggedIn, buildLoginHref } from '../auth/auth';
import { formatDateTime, formatWon } from './shopFormat';
import './Shop.css';
import './MyOrdersFilters.css';
import { useHeritageSurface } from '../hooks/useHeritageSurface';

const STATUS_LABEL: Record<OrderStatus, string> = {
  CREATED: '주문 접수',
  PAYMENT_PENDING: '결제 확인 중',
  PAID: '결제 완료',
  CONFIRMED: '주문 확정',
  FULFILLING: '배송 준비',
  COMPLETED: '구매 확정',
  CANCELLED: '주문 취소',
  FAILED: '주문 실패',
};

// 상태 톤: 진행 중=warning / 확정 이후=accent-text(positive) / 취소=muted / 실패=연지 테두리.
// P/L(profit/loss) 색상은 전략 성과 전용이므로 미사용 (DESIGN.md §8). 색만으로 가르지 않도록 낱말이 함께 있다.
const STATUS_BADGE_CLASS: Record<OrderStatus, string> = {
  CREATED: 'shop-badge-pending',
  PAYMENT_PENDING: 'shop-badge-pending',
  PAID: 'shop-badge-pending',
  CONFIRMED: 'shop-badge-completed',
  FULFILLING: 'shop-badge-completed',
  COMPLETED: 'shop-badge-completed',
  CANCELLED: 'shop-badge-cancelled',
  FAILED: 'shop-badge-failed',
};

export default function MyOrdersPage() {
  useHeritageSurface();
  useSeo({ title: portalTitle('주문 내역'), canonical: portalUrl('/shop/orders'), noindex: true });
  const navigate = useNavigate();
  const [orders, setOrders] = useState<MyOrder[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<OrderStatus | ''>('');
  const [productQuery, setProductQuery] = useState('');

  const query = productQuery.trim().toLowerCase();
  const productIdQuery = query.startsWith('#') ? query.slice(1).trim() : query;
  const filteredOrders = orders?.filter((order) =>
    (!statusFilter || order.status === statusFilter)
    && (!query || order.items.some((item) =>
      item.productName?.toLowerCase().includes(query)
      || String(item.productId) === productIdQuery,
    )),
  );

  useEffect(() => {
    if (!isLoggedIn()) {
      window.location.replace(buildLoginHref());
      return;
    }
    let cancelled = false;
    fetchMyOrders()
      .then((list) => {
        if (cancelled) return;
        // 최신순 정렬
        const sorted = [...list].sort(
          (a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime(),
        );
        setOrders(sorted);
      })
      .catch((e) => {
        if (!cancelled) setError(extractErrorMessage(e, '주문 내역을 불러오지 못했습니다.'));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [navigate]);

  return (
    <div className="shop-page">
      <ShopHeader />
      <main className="shop-container shop-container-narrow">
        <h1 className="shop-page-title">주문내역</h1>

        {loading && (
          <div className="shop-order-list" aria-hidden="true">
            {Array.from({ length: 3 }, (_, i) => (
              <div key={i} className="shop-skeleton-card" />
            ))}
          </div>
        )}

        {!loading && error && (
          <div className="shop-status shop-status-error" role="alert">
            {error}
          </div>
        )}

        {!loading && !error && orders && orders.length === 0 && (
          <div className="shop-status">
            <p style={{ marginBottom: 'var(--ko-space-4)' }}>아직 주문 내역이 없습니다.</p>
            <Link to="/shop" className="shop-btn-primary">
              상품 보러 가기
            </Link>
          </div>
        )}

        {!loading && !error && orders && orders.length > 0 && (
          <>
            <section className="my-orders-filters" aria-label="주문 내역 검색">
              <div className="my-orders-filters-fields">
                <label className="my-orders-filters-field" htmlFor="my-orders-status">
                  <span>주문 상태</span>
                  <select
                    id="my-orders-status"
                    value={statusFilter}
                    onChange={(event) => setStatusFilter(event.target.value as OrderStatus | '')}
                  >
                    <option value="">전체</option>
                    {Object.entries(STATUS_LABEL).map(([status, label]) => (
                      <option key={status} value={status}>{label}</option>
                    ))}
                  </select>
                </label>
                <label className="my-orders-filters-field" htmlFor="my-orders-product">
                  <span>상품 검색</span>
                  <input
                    id="my-orders-product"
                    type="search"
                    value={productQuery}
                    placeholder="상품명 또는 상품 번호"
                    onChange={(event) => setProductQuery(event.target.value)}
                  />
                </label>
              </div>
              <div className="my-orders-filters-summary">
                <p role="status">전체 {orders.length}건 중 {filteredOrders?.length ?? 0}건</p>
                <button
                  type="button"
                  className="shop-btn-secondary"
                  disabled={!statusFilter && !productQuery}
                  onClick={() => {
                    setStatusFilter('');
                    setProductQuery('');
                  }}
                >
                  검색 조건 초기화
                </button>
              </div>
            </section>
            {filteredOrders?.length === 0 && (
              <div className="shop-status">
                <p>조건에 맞는 주문이 없습니다.</p>
                <p>주문 상태나 상품 검색어를 바꿔 보세요.</p>
              </div>
            )}
            <div className="shop-order-list">
              {filteredOrders?.map((order) => {
                const badgeClass = STATUS_BADGE_CLASS[order.status] ?? 'shop-badge-cancelled';
                const label = STATUS_LABEL[order.status] ?? order.status;
                return (
                  <article key={order.orderId} className="shop-order-card">
                    <div className="shop-order-card-head">
                      <time className="shop-order-date" dateTime={order.createdAt}>
                        {formatDateTime(order.createdAt)}
                      </time>
                      <span className={`shop-badge ${badgeClass}`}>{label}</span>
                    </div>
                    <Link to={`/shop/orders/${order.orderId}`} className="shop-order-link">
                      주문 {order.orderId} 상세
                    </Link>
                    <div className="shop-order-items">
                      {order.items.map((item, idx) => (
                        <div key={idx} className="shop-order-item-row">
                          <span>{item.productName || `상품 #${item.productId}`}</span>
                          <span>
                            {formatWon(item.unitPrice)} × {item.quantity}
                          </span>
                        </div>
                      ))}
                    </div>
                    <div className="shop-order-total">
                      <span className="shop-detail-label">총 결제금액</span>
                      <span className="shop-order-total-value">{formatWon(order.totalAmount)}</span>
                    </div>
                  </article>
                );
              })}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
