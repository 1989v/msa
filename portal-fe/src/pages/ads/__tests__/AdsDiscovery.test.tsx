import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import AdsConsolePage from '../AdsConsolePage';
import { PLACEMENT_GUIDE } from '../campaignGuide';
import * as api from '../../../api/adsConsoleApi';
import * as auth from '../../../auth/auth';
import { advertiser, campaignOf, catalogWith } from './consoleFixtures';

vi.mock('../../../api/adsConsoleApi', async () => {
  const actual = await vi.importActual<typeof api>('../../../api/adsConsoleApi');
  return {
    ...actual,
    fetchAdvertiserMe: vi.fn(),
    fetchCampaigns: vi.fn(),
    fetchCreatives: vi.fn(),
    fetchReport: vi.fn(),
    fetchCatalog: vi.fn(),
  };
});
vi.mock('../../../auth/auth', async () => {
  const actual = await vi.importActual<typeof auth>('../../../auth/auth');
  return { ...actual, isLoggedIn: vi.fn() };
});

const campaigns = [
  campaignOf({ id: 11, name: 'Spring Reading' }),
  campaignOf({ id: 12, name: 'Spring Paused', status: 'PAUSED' }),
  campaignOf({ id: 13, name: '여름 모집', inPeriod: false }),
  campaignOf({ id: 14, name: '겨울 모집', dailyBudgetMicros: 10_000_000 }),
];

function renderDashboard(path = '/ads') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}><AdsConsolePage view="dashboard" /></MemoryRouter>
    </QueryClientProvider>,
  );
}

beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(auth.isLoggedIn).mockReturnValue(true);
  vi.mocked(api.fetchAdvertiserMe).mockResolvedValue(advertiser);
  vi.mocked(api.fetchCampaigns).mockResolvedValue(campaigns);
  vi.mocked(api.fetchCatalog).mockResolvedValue(catalogWith());
  vi.mocked(api.fetchReport).mockResolvedValue(campaigns.map((campaign) => ({
    campaignId: campaign.id,
    campaignName: campaign.name,
    date: '2026-12-26',
    impressions: 100,
    clicks: 5,
    ctr: 0.05,
    spendMicros: campaign.id === 14 ? 10_000_000 : 1_000_000,
    chargedMicros: 1_000_000,
    unbilledOverBudget: false,
    creatives: [],
  })));
  vi.mocked(api.fetchCreatives).mockImplementation(async (campaignId) => [{
    id: 100 + campaignId,
    campaignId,
    status: 'PENDING',
    title: `${campaignId}번 캠페인 소재`,
    body: '',
    landingUrl: 'https://example.com',
    imageUrl: null,
    rejectReason: null,
    reviewedAt: null,
  }]);
});
afterEach(() => { document.head.querySelector('meta[name="robots"]')?.remove(); });

describe('캠페인 찾기', () => {
  it('이름의 앞뒤 공백과 영문 대소문자를 무시하고 상태와 함께 좁힌다', async () => {
    renderDashboard();
    const search = await screen.findByRole('searchbox', { name: '캠페인 이름 검색' });
    await userEvent.type(search, '  sPrInG  ');
    let list = screen.getByRole('region', { name: '캠페인 목록' });
    expect(within(list).getByRole('link', { name: 'Spring Reading' })).toBeInTheDocument();
    expect(within(list).getByRole('link', { name: 'Spring Paused' })).toBeInTheDocument();
    expect(within(list).queryByRole('link', { name: '여름 모집' })).not.toBeInTheDocument();
    await userEvent.selectOptions(screen.getByRole('combobox', { name: '캠페인 상태' }), '일시정지');
    list = screen.getByRole('region', { name: '캠페인 목록' });
    expect(within(list).getAllByRole('link')).toHaveLength(1);
    expect(within(list).getByRole('link', { name: 'Spring Paused' })).toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent('전체 4개 중 1개');
  });

  it.each([
    ['게재 중', 'Spring Reading'],
    ['일시정지', 'Spring Paused'],
    ['기간 밖', '여름 모집'],
    ['예산 소진', '겨울 모집'],
  ])('표에 표시한 %s 상태로 해당 캠페인을 찾는다', async (status, name) => {
    renderDashboard();
    const filter = await screen.findByRole('combobox', { name: '캠페인 상태' });
    await screen.findByRole('option', { name: '예산 소진' });
    await userEvent.selectOptions(filter, status);
    const list = screen.getByRole('region', { name: '캠페인 목록' });
    expect(within(list).getAllByRole('link')).toHaveLength(1);
    expect(within(list).getByRole('link', { name })).toBeInTheDocument();
  });

  it('검색 결과가 없으면 안내하고 초기화로 검색어와 상태를 모두 지운다', async () => {
    renderDashboard();
    const search = await screen.findByRole('searchbox', { name: '캠페인 이름 검색' });
    const filter = screen.getByRole('combobox', { name: '캠페인 상태' });
    await userEvent.type(search, '없는 이름');
    await userEvent.selectOptions(filter, '일시정지');
    expect(screen.getByText('조건에 맞는 캠페인이 없습니다.')).toBeInTheDocument();
    expect(screen.queryByRole('region', { name: '캠페인 목록' })).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: '필터 초기화' }));
    expect(search).toHaveValue('');
    expect(filter).toHaveValue('');
    expect(within(screen.getByRole('region', { name: '캠페인 목록' })).getAllByRole('link')).toHaveLength(4);
    expect(screen.queryByText('조건에 맞는 캠페인이 없습니다.')).not.toBeInTheDocument();
  });

  it('캠페인을 좁혀도 오늘 합계와 모든 캠페인의 소재 심사를 유지한다', async () => {
    renderDashboard();
    await screen.findByText('14번 캠페인 소재');
    const spend = screen.getByText('오늘 지출').closest('.adc-kpi') as HTMLElement;
    expect(spend).toHaveTextContent('가시 노출 400 · 클릭 20');
    await userEvent.type(screen.getByRole('searchbox', { name: '캠페인 이름 검색' }), '없는 이름');
    expect(spend).toHaveTextContent('가시 노출 400 · 클릭 20');
    const reviews = screen.getByRole('heading', { name: '소재 심사' }).closest('section') as HTMLElement;
    for (const campaign of campaigns) {
      expect(within(reviews).getByText(`${campaign.id}번 캠페인 소재`)).toBeInTheDocument();
    }
    expect(api.fetchCampaigns).toHaveBeenCalledTimes(1);
    expect(api.fetchReport).toHaveBeenCalledTimes(1);
  });
});

describe('공개 광고 위치 안내', () => {
  it.each([false, true])('로그인 여부가 %s여도 이동이나 광고주 조회 없이 기존 위치 설명을 보여 준다', async (loggedIn) => {
    vi.mocked(auth.isLoggedIn).mockReturnValue(loggedIn);
    const replace = vi.fn();
    const original = Object.getOwnPropertyDescriptor(window, 'location');
    Object.defineProperty(window, 'location', {
      configurable: true,
      value: { ...window.location, href: 'http://localhost/ads?guide=placements', replace },
    });
    try {
      renderDashboard('/ads?guide=placements');
      expect(await screen.findByRole('heading', { name: '광고 위치 안내' })).toBeInTheDocument();
      for (const guide of Object.values(PLACEMENT_GUIDE)) expect(screen.getByText(guide.where)).toBeInTheDocument();
      if (!loggedIn) expect(screen.getByRole('link', { name: '로그인' })).toHaveAttribute('href', expect.stringContaining('/login?next='));
      expect(replace).not.toHaveBeenCalled();
      expect(api.fetchAdvertiserMe).not.toHaveBeenCalled();
      expect(api.fetchCampaigns).not.toHaveBeenCalled();
      expect(api.fetchReport).not.toHaveBeenCalled();
      expect(api.fetchCreatives).not.toHaveBeenCalled();
      expect(api.fetchCatalog).not.toHaveBeenCalled();
      expect(screen.queryByText(advertiser.displayName, { exact: false })).not.toBeInTheDocument();
      expect(screen.queryByText('잔액')).not.toBeInTheDocument();
      expect(screen.queryByText('Spring Reading')).not.toBeInTheDocument();
    } finally {
      if (original) Object.defineProperty(window, 'location', original);
    }
  });

  it.each([true, false])('광고주 등록 여부가 %s인 첫 화면에서 안내로 이동할 수 있다', async (registered) => {
    vi.mocked(api.fetchAdvertiserMe).mockResolvedValue(registered ? advertiser : null);
    renderDashboard();
    if (registered) await screen.findByText('잔액');
    else await screen.findByRole('heading', { name: '광고주 등록' });
    const guide = screen.getByRole('link', { name: '광고 위치 안내' });
    expect(guide).toHaveAttribute('href', expect.stringContaining('?guide=placements'));
    await userEvent.click(guide);
    expect(await screen.findByRole('heading', { name: '광고 위치 안내' })).toBeInTheDocument();
    expect(screen.queryByText('잔액')).not.toBeInTheDocument();
  });
});
