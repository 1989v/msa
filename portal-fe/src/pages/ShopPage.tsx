import { useCallback, useEffect, useRef, useState } from 'react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import ShopHeader from '../components/ShopHeader';
import Footer from '../components/Footer';
import { portalTitle, portalUrl } from '../seo/copy.mjs';
import { useSeo } from '../seo/useSeo';
import {
  fetchProducts,
  searchProducts,
  suggestProducts,
  postImpressions,
  postClick,
  type ProductSummary,
  type SearchProduct,
  type ProductSuggestion,
  extractErrorMessage,
} from '../api/shopApi';
import { getUserId } from '../auth/auth';
import { formatWon } from './shopFormat';
import './Shop.css';
import { useHeritageSurface } from '../hooks/useHeritageSurface';
import DrawPanel from '../components/draw/DrawPanel';
import FavoriteButton from '../components/favorite/FavoriteButton';
const formatPrice = (n: string | number) => `₩${Math.round(Number(n)).toLocaleString('ko-KR')}`;

const PAGE_SIZE = 20;

/** 브라우즈(/api/v1/products)와 검색(/api/search/products) 결과를 카드 렌더용으로 통일 */
interface DisplayProduct {
  key: string;
  productId: string;
  name: string;
  price: string | number;
  status: string;
  stock: number | null; // 검색 결과에는 stock 없음
  categoryId: string | null;
  position: number | null; // 검색 결과 전용 (클릭 이벤트)
}

interface PageData {
  mode: 'browse' | 'search';
  /** 이 목록을 부른 검색어 — 둘러보기는 빈 문자열 */
  query: string;
  searchId: string | null;
  products: DisplayProduct[];
  totalElements: number;
  totalPages: number;
}

function fromBrowse(p: ProductSummary): DisplayProduct {
  return {
    key: `b-${p.id}`,
    productId: String(p.id),
    name: p.name,
    price: p.price,
    status: p.status,
    stock: p.stock,
    categoryId: null,
    position: null,
  };
}

function fromSearch(p: SearchProduct): DisplayProduct {
  return {
    key: `s-${p.id}`,
    productId: p.id,
    name: p.name,
    price: p.price,
    status: p.status,
    stock: null,
    categoryId: p.categoryId,
    position: p.position,
  };
}

export default function ShopPage() {
  useHeritageSurface();
  useSeo({
    title: portalTitle('스토어'),
    description: '상품을 검색하고 장바구니에 담아 주문까지 해 볼 수 있는 쇼핑 데모입니다.',
    canonical: portalUrl('/shop'),
  });
  const navigate = useNavigate();
  const location = useLocation();
  const shopReturnTo = `/shop${location.search}`;
  const [searchParams, setSearchParams] = useSearchParams();
  const keyword = (searchParams.get('q') ?? '').trim();
  const pageParam = searchParams.get('page') ?? '1';
  const pageNumber = Number(pageParam);
  const page = /^\d+$/.test(pageParam) && Number.isSafeInteger(pageNumber) && pageNumber > 0 ? pageNumber - 1 : 0;
  const [keywordInput, setKeywordInput] = useState(keyword);
  const [retry, setRetry] = useState(0);
  const updateQuery = (query: string, nextPage = 0) => {
    const next = new URLSearchParams(searchParams);
    if (query) next.set('q', query); else next.delete('q');
    if (nextPage > 0) next.set('page', String(nextPage + 1)); else next.delete('page');
    setSearchParams(next);
  };
  useEffect(() => { setKeywordInput(keyword); }, [keyword]);
  const [data, setData] = useState<PageData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  // 선물 상자의 후보 — 지금 모드(둘러보기/검색)의 결과 가운데 무작위 한 쪽(60개)을 담는다
  const [pick, setPick] = useState<{ items: DisplayProduct[]; searchId: string | null; query: string } | null>(null);
  const [pickError, setPickError] = useState(false);
  // 쪽을 고르려면 전체 건수를 알아야 해서 목록이 온 뒤에 부른다. 쪽을 넘길 때는 다시 부르지 않는다
  const poolQuery = data ? data.query : null;
  const poolTotal = data ? data.totalElements : null;
  useEffect(() => {
    if (poolQuery === null || poolTotal === null || poolTotal === 0) return;
    let cancelled = false;
    setPick(null);
    setPickError(false);
    const pages = Math.max(1, Math.ceil(poolTotal / 60));
    const randomPage = Math.floor(Math.random() * pages);
    const load = poolQuery.trim() === ''
      ? fetchProducts(randomPage, 60).then((r) => ({ items: r.products.map(fromBrowse), searchId: null }))
      : searchProducts(poolQuery, randomPage, 60).then((r) => ({ items: r.products.map(fromSearch), searchId: r.searchId }));
    load
      .then((r) => {
        if (!cancelled) setPick({ ...r, query: poolQuery });
      })
      .catch(() => {
        if (!cancelled) setPickError(true);
      });
    return () => {
      cancelled = true;
    };
  }, [poolQuery, poolTotal]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);

    const load = async () => {
      try {
        if (keyword.trim() === '') {
          const res = await fetchProducts(page, PAGE_SIZE);
          if (cancelled) return;
          setData({
            mode: 'browse',
            query: '',
            searchId: null,
            products: res.products.map(fromBrowse),
            totalElements: res.totalElements,
            totalPages: res.totalPages,
          });
        } else {
          const res = await searchProducts(keyword, page, PAGE_SIZE);
          if (cancelled) return;
          setData({
            mode: 'search',
            query: keyword,
            searchId: res.searchId,
            products: res.products.map(fromSearch),
            totalElements: res.totalElements,
            totalPages: res.totalPages,
          });
          // 노출(impression) 이벤트 — 검색 결과 렌더당 1회, fire-and-forget
          if (res.products.length > 0) {
            const userId = getUserId();
            postImpressions({
              searchId: res.searchId,
              ...(userId ? { userId } : {}),
              items: res.products.map((p) => ({
                categoryId: p.categoryId,
                productId: p.id,
                position: p.position,
              })),
            }).catch(() => {
              // 행동 로그 실패는 UX 에 영향 없음
            });
          }
        }
      } catch (e) {
        if (!cancelled) setError(extractErrorMessage(e, '상품을 불러오지 못했습니다.'));
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    load();
    return () => {
      cancelled = true;
    };
  }, [keyword, page, retry]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    suggestionRequest.current += 1;
    setSuggestions([]);
    setSuggestOpen(false);
    setActiveSuggestion(-1);
    updateQuery(keywordInput.trim());
  };

  // 자동완성 — 200ms 디바운스, 제출된 검색어와 같으면 생략
  const [suggestions, setSuggestions] = useState<ProductSuggestion[]>([]);
  const [suggestOpen, setSuggestOpen] = useState(false);
  const [activeSuggestion, setActiveSuggestion] = useState(-1);
  const suggestionRequest = useRef(0);
  useEffect(() => {
    if (suggestOpen && activeSuggestion >= 0) {
      document.getElementById(`shop-suggest-${activeSuggestion}`)?.scrollIntoView?.({ block: 'nearest' });
    }
  }, [activeSuggestion, suggestOpen]);
  useEffect(() => {
    let cancelled = false;
    const request = ++suggestionRequest.current;
    setSuggestions([]);
    setActiveSuggestion(-1);
    const q = keywordInput.trim();
    if (!suggestOpen || q.length < 1 || q === keyword) {
      return;
    }
    const timer = setTimeout(() => {
      suggestProducts(q)
        .then((items) => { if (!cancelled && request === suggestionRequest.current) setSuggestions(items); })
        .catch(() => { if (!cancelled && request === suggestionRequest.current) setSuggestions([]); }); // 자동완성 실패는 조용히 무시
    }, 200);
    return () => { cancelled = true; clearTimeout(timer); };
  }, [keywordInput, keyword, suggestOpen]);

  const handleSuggestionSelect = (name: string) => {
    setKeywordInput(name);
    suggestionRequest.current += 1;
    setSuggestions([]);
    setSuggestOpen(false);
    setActiveSuggestion(-1);
    updateQuery(name);
  };

  const handleCardClick = useCallback(
    (product: DisplayProduct) => {
      if (product.status !== 'ACTIVE') return;
      // 검색 결과 카드면 클릭 이벤트 발행 (fire-and-forget)
      if (data?.mode === 'search' && data.searchId && product.position != null) {
        const userId = getUserId();
        postClick({
          searchId: data.searchId,
          ...(userId ? { userId } : {}),
          categoryId: product.categoryId,
          productId: product.productId,
          position: product.position,
        }).catch(() => {
          // 행동 로그 실패는 무시
        });
      }
      navigate(`/shop/products/${product.productId}`, { viewTransition: true, state: { shopReturnTo } });
    },
    [data, navigate, shopReturnTo],
  );

  const totalPages = data?.totalPages ?? 0;

  return (
    <div className="shop-page">
      <ShopHeader />
      <main className="shop-container" aria-busy={loading}>
        <h1 className="shop-page-title">상품 둘러보기</h1>

        <form className="shop-search-form" onSubmit={handleSubmit} role="search">
          <div className="shop-search-input-wrap">
            <input
              type="search"
              className="shop-search-input"
              placeholder="상품명으로 검색"
              value={keywordInput}
              onChange={(e) => { suggestionRequest.current += 1; setSuggestions([]); setActiveSuggestion(-1); setKeywordInput(e.target.value); setSuggestOpen(true); }}
              onKeyDown={(e) => {
                if (e.nativeEvent.isComposing) return;
                if (e.key === 'Escape') {
                  if (suggestOpen && suggestions.length > 0) e.preventDefault();
                  suggestionRequest.current += 1;
                  setSuggestions([]);
                  setSuggestOpen(false);
                  setActiveSuggestion(-1);
                } else if (suggestOpen && suggestions.length > 0) {
                  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
                    e.preventDefault();
                    setActiveSuggestion((current) => e.key === 'ArrowDown'
                      ? (current + 1) % suggestions.length
                      : (current <= 0 ? suggestions.length - 1 : current - 1));
                  } else if (e.key === 'Enter' && activeSuggestion >= 0) {
                    e.preventDefault(); handleSuggestionSelect(suggestions[activeSuggestion].name);
                  }
                }
              }}
              onFocus={() => setSuggestOpen(true)}
              onBlur={() => setSuggestOpen(false)}
              aria-label="상품 검색"
              aria-expanded={suggestOpen && suggestions.length > 0}
              aria-controls={suggestOpen && suggestions.length > 0 ? 'shop-suggest-list' : undefined}
              aria-autocomplete="list"
              aria-activedescendant={suggestOpen && activeSuggestion >= 0 && suggestions[activeSuggestion] ? `shop-suggest-${activeSuggestion}` : undefined}
              role="combobox"
            />
            {suggestOpen && suggestions.length > 0 && (
              <ul className="shop-suggest-list" id="shop-suggest-list" role="listbox">
                {suggestions.map((s, index) => (
                  <li key={s.id} id={`shop-suggest-${index}`} role="option"
                    aria-selected={index === activeSuggestion}
                    className={`shop-suggest-item${index === activeSuggestion ? ' is-active' : ''}`}
                    onMouseDown={(e) => e.preventDefault()}
                    onClick={() => handleSuggestionSelect(s.name)}
                  >
                    {s.name}
                  </li>
                ))}
              </ul>
            )}
          </div>
          <button type="submit" className="shop-btn-primary">
            검색
          </button>
        </form>
        {!loading && !error && data && data.query === keyword && (
          <div className="shop-results-summary" role="status">
            <p>{keyword ? `“${keyword}” 검색 결과` : '전체 상품'} <strong>{data.totalElements.toLocaleString('ko-KR')}개</strong></p>
            {keyword && <button type="button" className="shop-btn-secondary" onClick={() => updateQuery('')}>전체 상품 보기</button>}
          </div>
        )}
        {/* 선물 상자 — 결과가 0건이면 뽑을 것이 없어 그리지 않는다 */}
        {!loading && !error && poolQuery === keyword && poolTotal !== null && poolTotal > 0 && (
          <div className="shop-draw">
          <DrawPanel<DisplayProduct>
            device="giftbox"
            label="상품 뽑기"
            headline="상자를 열어 상품 하나를 확인해 보세요"
            items={pick?.query === poolQuery ? pick.items : null}
            error={pickError}
            describe={(p) => ({
              title: p.name,
              meta: formatPrice(p.price),
              image: null,
              badge: p.status === 'ACTIVE' ? '판매 중' : '품절',
            })}
            caption={[poolQuery === null || poolQuery.trim() === '' ? '전체 상품' : `"${poolQuery}" 검색 결과`, `${poolTotal}개`]}
            goLabel="상품 보기"
            againLabel="다른 상품 뽑기"
            aside={(p) => <FavoriteButton type="PRODUCT" targetKey={p.productId} />}
            onGo={(p) => {
              // 검색 모드에서 뽑힌 것도 클릭이다 — 그 페이지의 searchId 로 남긴다
              if (pick?.searchId && p.position != null) {
                const userId = getUserId();
                postClick({
                  searchId: pick.searchId,
                  ...(userId ? { userId } : {}),
                  categoryId: p.categoryId,
                  productId: p.productId,
                  position: p.position,
                }).catch(() => {
                  // 행동 로그 실패는 무시
                });
              }
              navigate(`/shop/products/${p.productId}`, { viewTransition: true, state: { shopReturnTo } });
            }}
          />
          </div>
        )}

        {loading && (
          <div className="shop-product-grid" aria-hidden="true">
            {Array.from({ length: 6 }, (_, i) => (
              <div key={i} className="kh-skeleton shop-skeleton-card" />
            ))}
          </div>
        )}

        {!loading && error && (
          <div className="shop-status shop-status-error" role="alert">
            <p>{error}</p>
            <button type="button" className="shop-btn-secondary" onClick={() => setRetry((value) => value + 1)}>다시 시도</button>
          </div>
        )}

        {!loading && !error && data && data.products.length === 0 && (
          <div className="shop-status">
            <p>{page > 0 ? '이 페이지에 상품이 없습니다' : data.mode === 'search' ? '검색 결과가 없습니다' : '등록된 상품이 없습니다'}</p>
            {page > 0 ? (
              <button type="button" className="shop-btn-secondary" onClick={() => updateQuery(keyword)}>첫 페이지 보기</button>
            ) : keyword ? <p>다른 검색어를 입력하거나 전체 상품을 둘러보세요.</p> : null}
          </div>
        )}

        {!loading && !error && data && data.products.length > 0 && (
          <>
            <div className="shop-product-grid">
              {data.products.map((product) => {
                const clickable = product.status === 'ACTIVE';
                return (
                  <button
                    key={product.key}
                    type="button"
                    className={`shop-product-card${clickable ? '' : ' is-disabled'}`}
                    onClick={() => handleCardClick(product)}
                    disabled={!clickable}
                  >
                    <span className="shop-product-name">{product.name}</span>
                    <span className="shop-product-price">{formatWon(product.price)}</span>
                    <span className="shop-product-meta">
                      {product.stock != null && product.stock > 0 && (
                        <span className="shop-badge shop-badge-stock">재고 {product.stock}</span>
                      )}
                      {product.stock === 0 && (
                        <span className="shop-badge shop-badge-soldout">품절</span>
                      )}
                      {!clickable && (
                        <span className="shop-badge shop-badge-inactive">판매중지</span>
                      )}
                    </span>
                  </button>
                );
              })}
            </div>

            {totalPages > 1 && (
              <nav className="shop-pagination" aria-label="상품 목록 페이지 이동">
                <button
                  type="button"
                  className="shop-btn-secondary"
                  onClick={() => updateQuery(keyword, Math.max(0, page - 1))}
                  disabled={page <= 0}
                >
                  이전
                </button>
                <span className="shop-pagination-info">
                  {page + 1} / {totalPages}
                </span>
                <button
                  type="button"
                  className="shop-btn-secondary"
                  onClick={() => updateQuery(keyword, Math.min(totalPages - 1, page + 1))}
                  disabled={page >= totalPages - 1}
                >
                  다음
                </button>
              </nav>
            )}
          </>
        )}
      </main>

      <Footer />
    </div>
  );
}
