import { fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import SellerProductsPage from '../SellerProductsPage';
import type { ProductSummary, SellerApplication, SellerProfile } from '../../../api/shopApi';

vi.mock('../../../api/shopApi', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../../../api/shopApi')>();
  return {
    ...actual,
    fetchMySellerApplication: vi.fn(),
    fetchMySeller: vi.fn(),
    fetchSellerProducts: vi.fn(),
  };
});
vi.mock('../../../auth/auth', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../../../auth/auth')>();
  return { ...actual, isLoggedIn: () => true };
});

import { fetchMySeller, fetchMySellerApplication, fetchSellerProducts } from '../../../api/shopApi';

const application = (over: Partial<SellerApplication>): SellerApplication => ({
  id: 7,
  status: 'ACTIVE',
  businessName: '한지상회',
  businessRegistrationNo: '1234567890',
  representativeName: '홍길동',
  bankName: '국민은행',
  accountMasked: '******4567',
  shippingFee: 3000,
  settlementCycle: 'WEEKLY',
  commissionRateBp: 1000,
  rejectReason: null,
  suspendReason: null,
  appliedAt: '2026-09-24T00:00:00Z',
  updatedAt: '2026-09-24T00:00:00Z',
  ...over,
});

const me: SellerProfile = { ...application({}), memberId: 'm-7' };

const product = (id: number, name: string): ProductSummary => ({
  id,
  name,
  price: 1000,
  status: 'ACTIVE',
  stock: 3,
  createdAt: '2026-09-24T00:00:00',
  sellerId: 7,
});

const renderPage = () =>
  render(
    <MemoryRouter>
      <SellerProductsPage />
    </MemoryRouter>,
  );

describe('판매자 상품 화면', () => {
  beforeEach(() => {
    vi.mocked(fetchMySellerApplication).mockReset();
    vi.mocked(fetchMySeller).mockReset().mockResolvedValue(me);
    vi.mocked(fetchSellerProducts)
      .mockReset()
      .mockResolvedValue({ products: [product(1, '내 한지 노트'), product(4, '내 벼루')], totalElements: 2, totalPages: 1 });
  });

  it('ACTIVE 면 판매자 전용 내 상품 목록을 한 번 묻고 그 상품을 보여 준다', async () => {
    vi.mocked(fetchMySellerApplication).mockResolvedValue(application({}));
    renderPage();
    expect(await screen.findByText('내 한지 노트')).toBeInTheDocument();
    expect(screen.getByText('내 벼루')).toBeInTheDocument();
    expect(screen.getByText('승인됨')).toBeInTheDocument();
    expect(fetchSellerProducts).toHaveBeenCalledTimes(1);
    expect(vi.mocked(fetchSellerProducts).mock.calls[0][0]).toBe(0);
  });

  it('판매 중지된 상품도 목록에 남고 상태 표시가 붙는다', async () => {
    vi.mocked(fetchMySellerApplication).mockResolvedValue(application({}));
    vi.mocked(fetchSellerProducts).mockResolvedValue({
      products: [product(4, '내 벼루'), { ...product(1, '중지된 붓'), status: 'INACTIVE' }],
      totalElements: 2,
      totalPages: 1,
    });
    renderPage();
    const stopped = (await screen.findByText('중지된 붓')).closest('li');
    expect(stopped).toHaveTextContent('판매 중지');
    expect(screen.getByText('내 벼루').closest('li')).toHaveTextContent('판매 중');
  });

  describe('상품 검색과 필터', () => {
    const products: ProductSummary[] = [
      { ...product(123, 'Hanji 노트'), brand: 'PaperHouse', category: 'Stationery' },
      { ...product(456, '중지된 붓'), status: 'INACTIVE', stock: 0 },
      { ...product(789, '품절된 벼루'), stock: 0 },
      { ...product(999, '중지된 먹'), status: 'INACTIVE' },
    ];

    beforeEach(() => {
      vi.mocked(fetchMySellerApplication).mockResolvedValue(application({}));
      vi.mocked(fetchSellerProducts).mockResolvedValue({ products, totalElements: 4, totalPages: 1 });
    });

    const selectOption = (label: string, text: string) => {
      const select = screen.getByRole('combobox', { name: label });
      const option = within(select).getByRole('option', { name: text }) as HTMLOptionElement;
      fireEvent.change(select, { target: { value: option.value } });
    };

    it.each(['  hAnJi  ', '  pApErHoUsE  ', '  sTaTiOnErY  ', '  23  '])(
      '검색어 %s로 이름·브랜드·카테고리·상품 번호의 일부를 찾는다',
      async (query) => {
        renderPage();
        const search = await screen.findByRole('searchbox', { name: '상품 검색' });
        fireEvent.change(search, { target: { value: query } });
        expect(screen.getByText('Hanji 노트')).toBeInTheDocument();
        expect(screen.queryByText('중지된 붓')).not.toBeInTheDocument();
        expect(screen.queryByText('품절된 벼루')).not.toBeInTheDocument();
        expect(screen.queryByText('중지된 먹')).not.toBeInTheDocument();
        expect(fetchSellerProducts).toHaveBeenCalledTimes(1);
      },
    );

    it('판매 상태와 재고 상태를 함께 적용하고 검색 조건도 교집합으로 좁힌다', async () => {
      renderPage();
      const search = await screen.findByRole('searchbox', { name: '상품 검색' });
      selectOption('판매 상태', '판매 중지');
      selectOption('재고 상태', '재고 없음');
      expect(screen.getByText('중지된 붓')).toBeInTheDocument();
      expect(screen.queryByText('중지된 먹')).not.toBeInTheDocument();
      expect(screen.queryByText('품절된 벼루')).not.toBeInTheDocument();
      fireEvent.change(search, { target: { value: '벼루' } });
      expect(screen.getByText('조건에 맞는 상품이 없습니다')).toBeInTheDocument();
      expect(screen.queryByText('아직 등록한 상품이 없습니다')).not.toBeInTheDocument();
      expect(screen.queryByText('중지된 붓')).not.toBeInTheDocument();
    });

    it('판매 중이며 재고가 있는 상품을 찾고 초기화하면 모든 상품을 돌려준다', async () => {
      renderPage();
      const search = await screen.findByRole('searchbox', { name: '상품 검색' });
      fireEvent.change(search, { target: { value: '노트' } });
      selectOption('판매 상태', '판매 중');
      selectOption('재고 상태', '재고 있음');
      expect(screen.getByText('Hanji 노트')).toBeInTheDocument();
      expect(screen.queryByText('품절된 벼루')).not.toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: '초기화' }));
      expect(search).toHaveValue('');
      for (const label of ['판매 상태', '재고 상태']) {
        const select = screen.getByRole('combobox', { name: label });
        expect(within(select).getByRole('option', { name: '전체' })).toHaveProperty('selected', true);
      }
      for (const p of products) expect(screen.getByText(p.name)).toBeInTheDocument();
      expect(fetchSellerProducts).toHaveBeenCalledTimes(1);
    });

    it('필터 뒤 수정 버튼은 화면에 남은 상품을 편집한다', async () => {
      renderPage();
      const search = await screen.findByRole('searchbox', { name: '상품 검색' });
      fireEvent.change(search, { target: { value: '456' } });
      const row = screen.getByText('중지된 붓').closest('li')!;
      fireEvent.click(within(row).getByRole('button', { name: '수정' }));
      expect(screen.getByText('상품 #456 수정')).toBeInTheDocument();
      expect(screen.getByRole('textbox', { name: '상품명' })).toHaveValue('중지된 붓');
    });
  });

  it('반려면 상태·반려 사유·재신청 링크를 보여 주고 판매자 포털과 상품 목록은 부르지 않는다', async () => {
    vi.mocked(fetchMySellerApplication).mockResolvedValue(
      application({ status: 'REJECTED', rejectReason: '사업자번호 불일치', commissionRateBp: null }),
    );
    renderPage();
    expect(await screen.findByText('반려됨')).toBeInTheDocument();
    expect(screen.getByText('사업자번호 불일치')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '다시 신청하기' })).toHaveAttribute('href', '/shop/seller/apply');
    expect(fetchMySeller).not.toHaveBeenCalled();
    expect(fetchSellerProducts).not.toHaveBeenCalled();
  });

  it('정지·심사 중·미신청도 각자의 상태로 갈린다', async () => {
    vi.mocked(fetchMySellerApplication).mockResolvedValue(
      application({ status: 'SUSPENDED', suspendReason: '허위 표시' }),
    );
    const { unmount } = renderPage();
    expect(await screen.findByText('정지됨')).toBeInTheDocument();
    expect(screen.getByText('허위 표시')).toBeInTheDocument();
    unmount();

    vi.mocked(fetchMySellerApplication).mockResolvedValue(application({ status: 'PENDING', commissionRateBp: null }));
    const second = renderPage();
    expect(await screen.findByText('심사 중')).toBeInTheDocument();
    second.unmount();

    vi.mocked(fetchMySellerApplication).mockResolvedValue(null);
    renderPage();
    expect(await screen.findByText('아직 입점 신청이 없습니다')).toBeInTheDocument();
    expect(fetchSellerProducts).not.toHaveBeenCalled();
  });
});
