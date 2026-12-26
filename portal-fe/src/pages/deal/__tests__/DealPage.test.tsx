import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import DealPage from '../DealPage';
import { DEAL_AFFILIATE_NOTE } from '../../../seo/copy.mjs';
import type { DealOffer, DealSection } from '../../../api/dealApi';

vi.mock('../../../api/dealApi', () => ({
  fetchDealSections: vi.fn(),
  fetchDealSearch: vi.fn(),
}));

import { fetchDealSearch, fetchDealSections } from '../../../api/dealApi';

const sections: DealSection[] = [
  {
    category: { code: 'travel', label: '여행', tagline: '항공 · 숙소' },
    offers: [
      {
        slug: 'trip-com',
        merchant: '트립닷컴',
        title: '해외 호텔 예약',
        benefit: '최대 10% 할인',
        summary: null,
        revenueType: 'AFFILIATE',
        disclosureRequired: true,
        validUntil: null,
      },
      {
        slug: 'airport-coupon',
        merchant: '공항공사',
        title: '주차 할인 쿠폰',
        benefit: '무료 쿠폰',
        summary: null,
        revenueType: 'PLAIN',
        disclosureRequired: false,
        validUntil: null,
      },
    ],
  },
];

function renderPage(client = new QueryClient({ defaultOptions: { queries: { retry: false } } })) {
  const view = render(
    <QueryClientProvider client={client}>
      <DealPage />
    </QueryClientProvider>,
  );
  return { ...view, client };
}

function offer(slug: string, overrides: Partial<DealOffer> = {}): DealOffer {
  return {
    slug,
    merchant: `${slug} 제공처`,
    title: `${slug} 혜택`,
    benefit: `${slug} 할인`,
    summary: `${slug} 이용 조건`,
    revenueType: 'PLAIN',
    disclosureRequired: false,
    validUntil: null,
    ...overrides,
  };
}

function category(code: string, label: string, offers: DealOffer[]): DealSection {
  return { category: { code, label, tagline: null }, offers };
}

describe('DealPage', () => {
  beforeEach(() => {
    vi.mocked(fetchDealSections).mockReset();
    vi.mocked(fetchDealSections).mockResolvedValue(sections);
    vi.mocked(fetchDealSearch).mockReset();
  });

  it('공정위 고지는 제휴 카드 안에만 붙는다 — 페이지 전체가 광고로 읽히지 않아야 한다', async () => {
    renderPage();
    const notes = await screen.findAllByText(DEAL_AFFILIATE_NOTE);
    const affiliate = screen.getByRole('link', { name: /해외 호텔 예약/ });

    expect(notes).toHaveLength(1);
    expect(affiliate).toContainElement(notes[0]);
  });

  it('제휴 링크에만 sponsored 를 붙인다 — 수수료 없는 링크까지 광고로 표시하지 않는다', async () => {
    renderPage();
    const affiliate = await screen.findByRole('link', { name: /해외 호텔 예약/ });
    const plain = await screen.findByRole('link', { name: /주차 할인 쿠폰/ });

    expect(affiliate).toHaveAttribute('rel', 'sponsored nofollow noopener');
    expect(plain).toHaveAttribute('rel', 'nofollow noopener');
  });

  it('모든 아웃바운드는 리다이렉터를 거친다 — 원본 URL 을 화면에 걸지 않는다', async () => {
    renderPage();
    const affiliate = await screen.findByRole('link', { name: /해외 호텔 예약/ });
    const plain = await screen.findByRole('link', { name: /주차 할인 쿠폰/ });

    expect(affiliate).toHaveAttribute('href', '/go/trip-com');
    expect(plain).toHaveAttribute('href', '/go/airport-coupon');
  });

  it('검색 결과도 같은 카드 규칙을 탄다 — 고지·rel·리다이렉터가 목록과 갈리면 안 된다', async () => {
    vi.mocked(fetchDealSearch).mockResolvedValue([
      {
        category: { code: 'commerce', label: '커머스', tagline: null },
        offers: [
          {
            slug: 'coupang-rocket',
            merchant: '쿠팡',
            title: '로켓와우 체험',
            benefit: '무료 체험',
            summary: null,
            revenueType: 'AFFILIATE',
            disclosureRequired: true,
            validUntil: null,
          },
        ],
      },
    ]);
    renderPage();
    await screen.findByRole('link', { name: /해외 호텔 예약/ });

    fireEvent.change(screen.getByLabelText('혜택 검색'), { target: { value: '쿠팡' } });

    const hit = await screen.findByRole('link', { name: /로켓와우 체험/ });
    expect(fetchDealSearch).toHaveBeenCalledWith('쿠팡');
    expect(hit).toHaveAttribute('href', '/go/coupang-rocket');
    expect(hit).toHaveAttribute('rel', 'sponsored nofollow noopener');
    expect(screen.getAllByText(DEAL_AFFILIATE_NOTE)).toHaveLength(1);
  });

  it('검색 중에는 전체 목록 대신 결과만 남는다 — 둘이 함께 보이면 무엇이 결과인지 흐려진다', async () => {
    vi.mocked(fetchDealSearch).mockResolvedValue([]);
    renderPage();
    await screen.findByRole('link', { name: /해외 호텔 예약/ });

    fireEvent.change(screen.getByLabelText('혜택 검색'), { target: { value: '없는혜택' } });

    expect(await screen.findByText(/검색 결과가 없습니다/)).toBeTruthy();
    expect(screen.queryByRole('link', { name: /해외 호텔 예약/ })).toBeNull();
  });

  it('마감 임박순은 분류를 유지하면서 종료일이 가까운 혜택부터 보여 준다', async () => {
    vi.mocked(fetchDealSections).mockResolvedValue([
      category('travel', '여행', [
        offer('later', { validUntil: '2099-12-30T00:00:00Z' }),
        offer('unknown'),
        offer('sooner', { validUntil: '2099-01-01T00:00:00Z' }),
      ]),
      category('life', '생활', [offer('life', { validUntil: '2098-01-01T00:00:00Z' })]),
    ]);
    renderPage();
    await screen.findByRole('link', { name: /later 혜택/ });

    const expiryOption = screen.getByRole('option', { name: '마감 임박순' }) as HTMLOptionElement;
    fireEvent.change(screen.getByLabelText('정렬'), { target: { value: expiryOption.value } });

    const travel = screen.getByRole('heading', { name: '여행', level: 2 }).closest('section')!;
    expect(within(travel).getAllByRole('link').map((link) => link.getAttribute('href'))).toEqual([
      '/go/sooner', '/go/later', '/go/unknown',
    ]);
    expect(screen.getAllByRole('heading', { level: 2 }).map((heading) => heading.textContent)).toEqual(
      expect.arrayContaining(['여행', '생활']),
    );
    fireEvent.click(screen.getByRole('button', { name: /^여행/ }));
    expect(screen.queryByRole('link', { name: /life 혜택/ })).toBeNull();
    expect(screen.getByRole('link', { name: /sooner 혜택/ })).toBeInTheDocument();
  });

  it('새 검색어를 입력하면 이전 결과를 숨기고 검색어를 지우면 전체 목록으로 돌아간다', async () => {
    vi.mocked(fetchDealSearch)
      .mockResolvedValueOnce([category('travel', '여행', [offer('first-result')])])
      .mockImplementationOnce(() => new Promise(() => {}));
    renderPage();
    await screen.findByRole('link', { name: /해외 호텔 예약/ });
    const input = screen.getByLabelText('혜택 검색');

    fireEvent.change(input, { target: { value: '첫 검색' } });
    await screen.findByRole('link', { name: /first-result 혜택/ });
    fireEvent.change(input, { target: { value: '다음 검색' } });

    expect(screen.queryByRole('link', { name: /first-result 혜택/ })).toBeNull();
    await waitFor(() => expect(fetchDealSearch).toHaveBeenCalledWith('다음 검색'));
    expect(screen.queryByRole('link', { name: /first-result 혜택/ })).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '검색어 지우기' }));
    expect(input).toHaveValue('');
    expect(await screen.findByRole('link', { name: /해외 호텔 예약/ })).toBeInTheDocument();
  });

  it('목록 요청 실패 후 다시 시도로 혜택을 불러온다', async () => {
    vi.mocked(fetchDealSections)
      .mockRejectedValueOnce(new Error('unavailable'))
      .mockResolvedValueOnce(sections);
    renderPage();

    fireEvent.click(await screen.findByRole('button', { name: '다시 시도' }));

    expect(await screen.findByRole('link', { name: /해외 호텔 예약/ })).toBeInTheDocument();
    expect(fetchDealSections).toHaveBeenCalledTimes(2);
  });

  it('검색 요청 실패 후 다시 시도는 같은 검색어를 다시 조회한다', async () => {
    vi.mocked(fetchDealSearch)
      .mockRejectedValueOnce(new Error('unavailable'))
      .mockResolvedValueOnce([category('life', '생활', [offer('recovered')])]);
    renderPage();
    await screen.findByRole('link', { name: /해외 호텔 예약/ });
    fireEvent.change(screen.getByLabelText('혜택 검색'), { target: { value: '생활' } });

    fireEvent.click(await screen.findByRole('button', { name: '다시 시도' }));

    expect(await screen.findByRole('link', { name: /recovered 혜택/ })).toBeInTheDocument();
    expect(fetchDealSearch).toHaveBeenNthCalledWith(2, '생활');
  });

  it('종료된 혜택은 링크를 막고 종료일이 없거나 잘못된 혜택은 상태를 알린다', async () => {
    vi.mocked(fetchDealSections).mockResolvedValue([
      category('life', '생활', [
        offer('expired', { validUntil: '2000-01-01T00:00:00Z' }),
        offer('unknown'),
        offer('invalid', { validUntil: 'not-a-date' }),
      ]),
    ]);
    renderPage();

    expect(await screen.findByText('종료')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'expired 혜택' })).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /expired 혜택/ })).toBeNull();
    expect(screen.getByRole('link', { name: /unknown 혜택/ })).toHaveAttribute('href', '/go/unknown');
    expect(screen.getByRole('link', { name: /invalid 혜택/ })).toHaveAttribute('href', '/go/invalid');
    expect(screen.getByText('종료일 미정')).toBeInTheDocument();
    expect(screen.getByText('종료일 정보 없음')).toBeInTheDocument();
  });

  it('선택한 혜택의 제공처·혜택·조건·종료일을 비교하고 선택을 해제하거나 모두 비운다', async () => {
    vi.mocked(fetchDealSections).mockResolvedValue([
      category('life', '생활', [offer('one'), offer('two')]),
    ]);
    renderPage();
    const first = await screen.findByRole('button', { name: 'one 혜택 비교' });
    expect(first).toHaveAttribute('aria-pressed', 'false');

    fireEvent.click(first);

    expect(first).toHaveAttribute('aria-pressed', 'true');
    const comparison = screen.getByRole('region', { name: '혜택 비교' });
    for (const text of ['one 제공처', 'one 할인', 'one 이용 조건', '종료일 미정']) {
      expect(within(comparison).getByText(text)).toBeInTheDocument();
    }
    fireEvent.click(first);
    expect(first).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(first);
    fireEvent.click(screen.getByRole('button', { name: 'two 혜택 비교' }));
    fireEvent.click(screen.getByRole('button', { name: '비교 비우기' }));
    expect(first).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByRole('button', { name: 'two 혜택 비교' })).toHaveAttribute('aria-pressed', 'false');
    expect(screen.queryByRole('button', { name: 'one 혜택 비교 제외' })).toBeNull();
  });

  it('분류와 검색을 바꿔도 비교 선택은 유지하고 같은 혜택을 중복 없이 최대 3개만 선택한다', async () => {
    const one = offer('one');
    vi.mocked(fetchDealSections).mockResolvedValue([
      category('travel', '여행', [one, offer('two')]),
      category('life', '생활', [offer('three'), offer('four')]),
    ]);
    vi.mocked(fetchDealSearch).mockResolvedValue([category('travel', '여행', [one])]);
    renderPage();
    fireEvent.click(await screen.findByRole('button', { name: 'one 혜택 비교' }));
    fireEvent.click(screen.getByRole('button', { name: 'two 혜택 비교' }));
    fireEvent.click(screen.getByRole('button', { name: /^생활/ }));
    fireEvent.click(screen.getByRole('button', { name: 'three 혜택 비교' }));

    expect(screen.getByRole('button', { name: 'four 혜택 비교' })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'four 혜택 비교' }));
    let comparison = screen.getByRole('region', { name: '혜택 비교' });
    expect(within(comparison).queryByText('four 혜택')).toBeNull();
    fireEvent.change(screen.getByLabelText('혜택 검색'), { target: { value: 'one' } });
    const searchedOne = await screen.findByRole('button', { name: 'one 혜택 비교' });
    expect(searchedOne).toHaveAttribute('aria-pressed', 'true');
    comparison = screen.getByRole('region', { name: '혜택 비교' });
    expect(within(comparison).getAllByRole('button', { name: /비교 제외$/ })).toHaveLength(3);
    expect(within(comparison).getAllByText('one 혜택')).toHaveLength(1);
    fireEvent.click(searchedOne);
    expect(within(screen.getByRole('region', { name: '혜택 비교' })).getAllByRole('button', { name: /비교 제외$/ })).toHaveLength(2);
    fireEvent.click(screen.getByRole('button', { name: '검색어 지우기' }));
    expect(await screen.findByRole('button', { name: 'four 혜택 비교' })).toBeEnabled();
  });

  it('목록이 갱신되면 비교 중인 혜택도 최신 내용으로 바뀐다', async () => {
    vi.mocked(fetchDealSections).mockResolvedValue([
      category('life', '생활', [offer('one', { benefit: '기존 5% 할인' })]),
    ]);
    const { client } = renderPage();
    fireEvent.click(await screen.findByRole('button', { name: 'one 혜택 비교' }));
    expect(within(screen.getByRole('region', { name: '혜택 비교' })).getByText('기존 5% 할인')).toBeInTheDocument();

    act(() => {
      client.setQueryData(
        ['deal', 'sections'],
        [category('life', '생활', [offer('one', { benefit: '변경된 10% 할인' })])],
        { updatedAt: Date.now() + 1_000 },
      );
    });

    const comparison = screen.getByRole('region', { name: '혜택 비교' });
    expect(await within(comparison).findByText('변경된 10% 할인')).toBeInTheDocument();
    expect(within(comparison).queryByText('기존 5% 할인')).toBeNull();
    expect(screen.getByRole('button', { name: 'one 혜택 비교' })).toHaveAttribute('aria-pressed', 'true');
  });

  it.each([false, true])('retains newer search terms through pending and cleared searches (selected before search: %s)', async (selectBeforeSearch) => {
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    const timestamp = Date.now() + 10_000;
    const snapshot = (benefit: string) => [category('life', '생활', [offer('one', { benefit })])];
    client.setQueryData(['deal', 'sections'], snapshot('10%'), { updatedAt: timestamp });
    client.setQueryData(['deal', 'search', 'one'], snapshot('20%'), { updatedAt: timestamp + 1 });
    vi.mocked(fetchDealSearch).mockImplementation(() => new Promise(() => {}));
    renderPage(client);
    if (selectBeforeSearch) fireEvent.click(screen.getByRole('button', { name: 'one 혜택 비교' }));
    fireEvent.change(screen.getByLabelText('혜택 검색'), { target: { value: 'one' } });
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('1건'));
    if (!selectBeforeSearch) fireEvent.click(screen.getByRole('button', { name: 'one 혜택 비교' }));
    const comparison = () => within(screen.getByRole('region', { name: '혜택 비교' }));
    expect(comparison().getByText('20%')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('혜택 검색'), { target: { value: 'pending' } });
    expect(comparison().getByText('20%')).toBeInTheDocument();
    await waitFor(() => expect(fetchDealSearch).toHaveBeenCalledWith('pending'));
    expect(comparison().getByText('20%')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '검색어 지우기' }));
    expect(comparison().getByText('20%')).toBeInTheDocument();
    // Let the search observer move to the empty key after its debounce.
    await act(async () => { await new Promise((resolve) => setTimeout(resolve, 350)); });
    expect(comparison().getByText('20%')).toBeInTheDocument();
    act(() => { client.setQueryData(['deal', 'sections'], snapshot('30%'), { updatedAt: timestamp + 2 }); });
    await waitFor(() => expect(comparison().getByText('30%')).toBeInTheDocument());
    act(() => { client.setQueryData(['deal', 'sections'], snapshot('older terms'), { updatedAt: timestamp + 1 }); });
    await waitFor(() => expect(screen.getByRole('link', { name: /older terms/ })).toBeInTheDocument());
    expect(comparison().getByText('30%')).toBeInTheDocument();
    act(() => { client.setQueryData(['deal', 'sections'], snapshot('equal timestamp'), { updatedAt: timestamp + 2 }); });
    await waitFor(() => expect(screen.getByRole('link', { name: /equal timestamp/ })).toBeInTheDocument());
    expect(comparison().getByText('30%')).toBeInTheDocument();
  });

});
