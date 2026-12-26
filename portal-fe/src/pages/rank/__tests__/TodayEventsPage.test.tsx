import userEvent from '@testing-library/user-event';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter, useLocation, useNavigate } from 'react-router-dom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import type { Attraction, AttractionSearchResult } from '../../../api/placeApi';

vi.mock('../../../api/placeApi', async original => ({
  ...await original<typeof import('../../../api/placeApi')>(),
  fetchAdministrativeRegions: vi.fn(async () => [{ code: '11', name: '서울특별시' }]),
  searchAttractions: vi.fn(),
}));
const viewport = vi.hoisted(() => ({ desktop: false }));
vi.mock('../useCafeDesktop', () => ({ useCafeDesktop: () => viewport.desktop }));
vi.mock('../RankWebNav', () => ({ default: () => null }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface() {} }));
vi.mock('../../../components/Footer', () => ({ default: () => null }));
vi.mock('../../../components/shell/AppInstallMenu', () => ({ default: () => null }));
vi.mock('../../../components/ThemeToggle', () => ({ default: () => null }));

import { fetchAdministrativeRegions, searchAttractions } from '../../../api/placeApi';
import { todayKst } from '../../../seo/eventSchedule';
import TodayEventsPage from '../TodayEventsPage';
import { fetchEventHighlights, todayEventsQuery } from '../todayEvents';
import { rankEventPages, placeHubPages } from '../../../../scripts/prerender-seo.mjs';
import { TODAY_EVENTS_META } from '../../../seo/copy.mjs';

const event = { id: '42', title: '겨울 축제', contentTypeId: '15', eventStart: '2026-01-01', eventEnd: '2099-12-31', sidoName: '서울', sigunguName: '종로구', signalsAsOf: '2026-12-08' } as Attraction;
function result(events: Attraction[] = [], total = events.length, currentPage = 0): AttractionSearchResult {
  return { searchId: 'test', attractions: events, totalElements: total, totalPages: Math.ceil(total / 20), currentPage };
}
function HistoryControls() {
  const navigate = useNavigate();
  const location = useLocation();
  return <><button onClick={() => navigate(-1)}>Test back</button><button onClick={() => navigate(1)}>Test forward</button><output aria-label="test URL">{location.search}</output></>;
}
function mount(path = '/events') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(<QueryClientProvider client={client}><MemoryRouter initialEntries={[path]}><TodayEventsPage /><HistoryControls /></MemoryRouter></QueryClientProvider>);
}
beforeEach(() => {
  vi.clearAllMocks();
  viewport.desktop = false;
  vi.mocked(fetchAdministrativeRegions).mockResolvedValue([{ code: '11', name: '서울특별시' }] as Awaited<ReturnType<typeof fetchAdministrativeRegions>>);
  vi.mocked(searchAttractions).mockImplementation(async query => query.sort === 'eventStart' ? result([event], 21, query.page) : result());
});
afterEach(cleanup);

it('keeps today inclusive and event-only, using legal region codes and exact source categories', () => {
  expect(todayEventsQuery('11', '공연')).toEqual({ lang: 'ko', category: 'festival', eventStatus: 'ONGOING', sidoCode: '11', eventCategory: 'EV02' });
  expect(todayEventsQuery('', '전체').keyword).toBeUndefined();
});

it.each([
  ['축제', 'EV01'], ['공연', 'EV02'], ['전시회', 'EV030100'], ['박람회', 'EV030200'], ['스포츠경기', 'EV030300'], ['기타행사', 'EV030400'],
] as const)('sends the exact %s category on every list and highlight request', async (kind, code) => {
  mount(`/events?kind=${kind}`);
  await screen.findByText('클릭·찜 자료가 부족해 전체 일정을 보여 줍니다.');
  expect(searchAttractions).toHaveBeenCalledTimes(3);
  for (const [query] of vi.mocked(searchAttractions).mock.calls) {
    expect(query.eventCategory).toBe(code);
    expect(query.keyword).toBeUndefined();
  }
});

it('uses real click-ranked results before saves and does not invent a count', async () => {
  vi.mocked(searchAttractions).mockResolvedValue(result([event]));
  const selected = await fetchEventHighlights(todayEventsQuery('', '전체'));
  expect(selected.basis).toBe('clicked');
  expect(searchAttractions).toHaveBeenCalledTimes(1);
  expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({ sort: 'clicked', size: 6 }));
});

it('falls back from missing clicks to real saves', async () => {
  vi.mocked(searchAttractions).mockResolvedValueOnce(result()).mockResolvedValueOnce(result([event]));
  expect((await fetchEventHighlights(todayEventsQuery('', '전체'))).basis).toBe('saved');
  expect(searchAttractions).toHaveBeenLastCalledWith(expect.objectContaining({ sort: 'saved' }));
});

it('discloses unavailable signals and preserves deterministic start-date fallback', async () => {
  vi.mocked(searchAttractions).mockRejectedValueOnce(new Error('unavailable')).mockResolvedValueOnce(result());
  expect(await fetchEventHighlights(todayEventsQuery('', '전체'))).toMatchObject({ basis: 'schedule', unavailable: true });
  expect(searchAttractions).toHaveBeenCalledTimes(2);
});

it('renders KST today, schedule disclosure and existing detail links without signal counts', async () => {
  mount();
  await screen.findByText('클릭·찜 자료가 부족해 전체 일정을 보여 줍니다.');
  expect(screen.getByText(todayKst())).toHaveAttribute('datetime', todayKst());
  expect(screen.getAllByRole('link', { name: /겨울 축제/ })[0]).toHaveAttribute('href', 'https://place.1989v.com/attractions/42');
  expect(screen.getByText(/한국관광공사에 등록된 행사 종류/)).toBeInTheDocument();
  expect(screen.getAllByRole('link', { name: /겨울 축제/ })).toHaveLength(1);
  expect(searchAttractions).toHaveBeenCalledTimes(3);
  expect(screen.queryByRole('heading', { name: '오늘의 행사 둘러보기' })).not.toBeInTheDocument();
  expect(screen.getByRole('heading', { name: '오늘 진행 중인 행사 (21)' })).toBeInTheDocument();
});

it('retains filters on pagination and resets page when changing kind or region', async () => {
  mount('/events?region=11&kind=축제&page=1');
  await screen.findByRole('button', { name: '이전' });
  fireEvent.click(screen.getByRole('button', { name: '전시회' }));
  await waitFor(() => expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({ sidoCode: '11', eventCategory: 'EV030100', page: 0, size: 20 })));
  fireEvent.click(await screen.findByRole('button', { name: '다음' }));
  await waitFor(() => expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({ sidoCode: '11', eventCategory: 'EV030100', page: 1, size: 20 })));
  fireEvent.change(screen.getByLabelText('지역'), { target: { value: '' } });
  await waitFor(() => expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({ sidoCode: undefined, eventCategory: 'EV030100', page: 0, size: 20 })));
});

it('distinguishes an empty result from a failed request and allows retry', async () => {
  vi.mocked(searchAttractions).mockRejectedValue(new Error('offline'));
  mount();
  expect(await screen.findByRole('alert')).toHaveTextContent('행사를 불러오지 못했습니다.');
  vi.mocked(searchAttractions).mockResolvedValue(result());
  fireEvent.click(screen.getByRole('button', { name: '다시 불러오기' }));
  await screen.findByText('이 조건에 맞는 행사가 없습니다. 기간이나 지역을 바꿔 보세요.');
});

it('publishes discoverable static navigation and accurate route metadata without frozen daily results', () => {
  const shell = '<html><head><!--seo:start--><!--seo:end--></head><body><div id="root"></div></body></html>';
  expect(placeHubPages(shell, { ko: [], en: [] }, { ko: [], en: [] })[0].html).not.toContain('href="/events"');
  const page = rankEventPages(shell)[0];
  expect(page.path).toBe('prerender/_hosts/rank.1989v.com/events.html');
  const doc = new DOMParser().parseFromString(page.html, 'text/html');
  expect(doc.title).toBe(TODAY_EVENTS_META.title);
  expect(doc.querySelector('link[rel="canonical"]')?.getAttribute('href')).toBe('https://rank.1989v.com/events');
  expect(doc.querySelector('h1')?.textContent).toBe('오늘 뭐하지?');
});


it.each(['clicked', 'saved'] as const)('labels %s highlights with their actual place-service source', async sort => {
  vi.mocked(searchAttractions).mockImplementation(async query => query.sort === sort || query.sort === 'eventStart' ? result([event]) : result());
  mount();
  await screen.findByRole('heading', { name: sort === 'clicked' ? '관광지 목록에서 많이 누른 행사' : '회원이 많이 찜한 행사' });
  expect(screen.getByText(/클릭 출처: 관광지 탐색·통합 검색/)).toHaveTextContent('이 랭킹 화면의 클릭·찜 통계는 수집하지 않습니다.');
  expect(screen.queryByText(/이 사이트에서 많이/)).not.toBeInTheDocument();
  for (const link of screen.getAllByRole('link', { name: /겨울 축제/ })) expect(link).toHaveAttribute('href', 'https://place.1989v.com/attractions/42');
});

it('keeps filtered variants noindex with the rank canonical and a rank home link', async () => {
  mount('/events?region=11&kind=공연');
  await screen.findByText('클릭·찜 자료가 부족해 전체 일정을 보여 줍니다.');
  expect(document.querySelector('link[rel="canonical"]')).toHaveAttribute('href', 'https://rank.1989v.com/events');
  expect(document.querySelector('meta[name="robots"]')).toHaveAttribute('content', expect.stringContaining('noindex'));
  expect(screen.getByRole('link', { name: '랭킹 홈' })).toHaveAttribute('href', '/rank');
});

it('exposes source category chips and restores URL filters on back', async () => {
  mount('/events?region=11&kind=축제&page=1');
  await screen.findByRole('button', { name: '다음' });
  expect(screen.getByRole('group', { name: '행사 종류' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: '축제' })).toHaveAttribute('aria-pressed', 'true');
  fireEvent.click(screen.getByRole('button', { name: '전시회' }));
  await waitFor(() => expect(screen.getByRole('button', { name: '전시회' })).toHaveAttribute('aria-pressed', 'true'));
  expect(screen.getByLabelText('test URL')).not.toHaveTextContent('page=');
  fireEvent.click(screen.getByRole('button', { name: 'Test back' }));
  await waitFor(() => expect(screen.getByRole('button', { name: '축제' })).toHaveAttribute('aria-pressed', 'true'));
  expect(screen.getByLabelText('지역')).toHaveValue('11');
  expect(screen.getByLabelText('test URL')).toHaveTextContent('page=1');
});

it('recovers an out-of-range page without discarding filters and focuses the schedule', async () => {
  vi.mocked(searchAttractions).mockImplementation(async query => query.sort === 'eventStart' ? result(query.page ? [] : [event], 1, query.page) : result());
  mount('/events?region=11&kind=공연&page=9');
  fireEvent.click(await screen.findByRole('button', { name: '첫 페이지로' }));
  await screen.findByRole('link', { name: /겨울 축제/ });
  await waitFor(() => expect(screen.getByRole('heading', { name: '오늘 진행 중인 행사 (1)' })).toHaveFocus());
  expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({ page: 0, sidoCode: '11', eventCategory: 'EV02' }));
});

it('clears empty filters and keeps disclosures collapsed below results', async () => {
  vi.mocked(searchAttractions).mockResolvedValue(result());
  mount('/events?region=11&kind=공연');
  await screen.findByText('이 조건에 맞는 행사가 없습니다. 기간이나 지역을 바꿔 보세요.');
  fireEvent.click(screen.getAllByRole('button', { name: '조건 초기화' }).at(-1)!);
  await waitFor(() => expect(screen.getByLabelText('지역')).toHaveValue(''));
  expect(screen.getByRole('button', { name: '전체' })).toHaveAttribute('aria-pressed', 'true');
  expect(screen.getByText('출처와 집계 기준').closest('details')).not.toHaveAttribute('open');
  expect(screen.getByLabelText('test URL').textContent).toBe('');
  expect(screen.getByLabelText('지역')).toHaveFocus();
});

it('falls back from a broken thumbnail to a full photo and then a stable placeholder', async () => {
  vi.mocked(searchAttractions).mockImplementation(async query => query.sort === 'eventStart' ? result([{ ...event, thumbnailUrl: 'https://example.test/thumb.jpg', imageUrl: 'https://example.test/full.jpg' }]) : result());
  mount();
  const link = await screen.findByRole('link', { name: /겨울 축제/ });
  expect(link.querySelector('img')).toHaveAttribute('src', 'https://example.test/thumb.jpg');
  fireEvent.error(link.querySelector('img')!);
  expect(link.querySelector('img')).toHaveAttribute('src', 'https://example.test/full.jpg');
  fireEvent.error(link.querySelector('img')!);
  expect(link.querySelector('img')).toBeNull();
  expect(link).toHaveTextContent('행사 안내');
});

it('keeps the selected region and schedule usable when region options fail', async () => {
  vi.mocked(fetchAdministrativeRegions).mockRejectedValue(new Error('offline'));
  mount('/events?region=11');
  expect(await screen.findByRole('alert')).toHaveTextContent('지역 목록을 불러오지 못했습니다.');
  expect(await screen.findByRole('link', { name: /겨울 축제/ })).toBeInTheDocument();
  expect(screen.getByLabelText('지역')).toHaveValue('11');
  vi.mocked(fetchAdministrativeRegions).mockResolvedValue([{ code: '11', name: '서울특별시' }] as Awaited<ReturnType<typeof fetchAdministrativeRegions>>);
  fireEvent.click(screen.getByRole('button', { name: '지역 다시 불러오기' }));
  await screen.findByRole('option', { name: '서울특별시' });
});

it('lets keyboard users select a category and continue through chips without losing focus', async () => {
  const user = userEvent.setup();
  mount();
  await screen.findByRole('link', { name: /겨울 축제/ });
  screen.getByRole('button', { name: '축제' }).focus();
  await user.keyboard('{Enter}');
  await waitFor(() => expect(screen.getByRole('button', { name: '축제' })).toHaveAttribute('aria-pressed', 'true'));
  expect(screen.getByRole('button', { name: '축제' })).toHaveFocus();
  await user.tab();
  expect(screen.getByRole('button', { name: '공연' })).toHaveFocus();
  await user.keyboard(' ');
  await waitFor(() => expect(screen.getByRole('button', { name: '공연' })).toHaveAttribute('aria-pressed', 'true'));
});

it('preserves real popular events when the complete schedule fails without presenting an empty schedule', async () => {
  vi.mocked(searchAttractions).mockImplementation(async query => {
    if (query.sort === 'eventStart') throw new Error('offline');
    return result([event]);
  });
  mount();
  await screen.findByRole('alert');
  expect(await screen.findByRole('heading', { name: '관광지 목록에서 많이 누른 행사' })).toBeInTheDocument();
  expect(screen.getByRole('link', { name: /겨울 축제/ })).toBeInTheDocument();
  expect(screen.queryByText(/이 조건으로 오늘 진행 중인 행사가 없습니다/)).not.toBeInTheDocument();
  expect(screen.queryByRole('navigation', { name: '행사 목록 페이지' })).not.toBeInTheDocument();
});

it('uses a loaded, credited real event poster on desktop and removes it if its images fail', async () => {
  viewport.desktop = true;
  const posterEvent = { ...event, source: 'TOURAPI', imageUrl: 'https://example.test/poster.jpg', introRaw: JSON.stringify({ eventplace: '종로 문화회관' }) };
  vi.mocked(searchAttractions).mockImplementation(async query => query.sort === 'eventStart' ? result([posterEvent]) : result());
  const { container } = mount();
  await screen.findByRole('heading', { name: '겨울 축제' });
  const poster = container.querySelector('.today-events-poster')!;
  expect(poster).toHaveAttribute('hidden');
  fireEvent.load(poster.querySelector('img')!);
  expect(poster).not.toHaveAttribute('hidden');
  expect(poster.querySelector('a')).toHaveAttribute('href', 'https://place.1989v.com/attractions/42');
  expect(poster).toHaveTextContent('종로 문화회관');
  expect(poster).toHaveTextContent('사진 출처: 한국관광공사');
  expect(screen.queryByText('행사 상세 보기')).not.toBeInTheDocument();
  expect(screen.queryByText('진행 중')).not.toBeInTheDocument();
  fireEvent.error(poster.querySelector('img')!);
  expect(container.querySelector('.today-events-poster')).toBeNull();
  expect(screen.getByRole('link', { name: /겨울 축제/ })).toBeInTheDocument();
});

it('does not create a placeholder hero for events without a photo or known photo source', async () => {
  viewport.desktop = true;
  vi.mocked(searchAttractions).mockImplementation(async query => query.sort === 'eventStart' ? result([{ ...event, imageUrl: 'https://example.test/unknown.jpg' }, { ...event, id: '43', source: 'TOURAPI' }]) : result());
  const { container } = mount();
  await screen.findByRole('heading', { name: '오늘 진행 중인 행사 (2)' });
  expect(container.querySelector('.today-events-poster')).toBeNull();
});

it.each([
  ['2026-12-09', '2026-12-09', '12월 9일'],
  ['2026-12-09', '2026-12-31', '12월 9일 ~ 12월 31일'],
  ['2026-12-31', '2027-01-02', '12월 31일 ~ 2027년 1월 2일'],
])('renders date-only event periods without timezone conversion: %s to %s', async (start, end, label) => {
  vi.mocked(searchAttractions).mockImplementation(async query => query.sort === 'eventStart' ? result([{ ...event, eventStart: start, eventEnd: end }]) : result());
  mount();
  const link = await screen.findByRole('link', { name: /겨울 축제/ });
  expect(link.querySelector('.today-event-dates')).toHaveTextContent(todayKst().startsWith('2026-') ? label : `2026년 ${label}`);
  expect(link.querySelector('time')).toHaveAttribute('datetime', start);
});

it('submits a trimmed keyword while retaining region, category and period and resetting pagination', async () => {
  const user = userEvent.setup();
  mount('/events?region=11&kind=공연&period=weekend&page=1');
  await screen.findByRole('button', { name: '다음' });
  await user.type(screen.getByRole('searchbox', { name: '검색어' }), '  겨울  ');
  // Typing remains a draft until the search form is submitted.
  expect(screen.getByLabelText('test URL')).not.toHaveTextContent('q=');
  await user.click(screen.getByRole('button', { name: '검색' }));
  await waitFor(() => expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({
    keyword: '겨울', sidoCode: '11', eventCategory: 'EV02', eventStatus: 'WEEKEND', page: 0,
  })));
  const params = new URLSearchParams(screen.getByLabelText('test URL').textContent!);
  expect(params.get('q')).toBe('겨울');
  expect(params.has('page')).toBe(false);
});

it.each([
  ['이번 주말', 'weekend', 'WEEKEND'],
  ['이번 달', 'month', 'THIS_MONTH'],
] as const)('selects %s with the matching API period and resets pagination', async (label, period, eventStatus) => {
  mount('/events?region=11&kind=축제&q=겨울&page=1');
  await screen.findByRole('button', { name: '다음' });
  expect(screen.getByRole('button', { name: '오늘' })).toHaveAttribute('aria-pressed', 'true');
  fireEvent.click(screen.getByRole('button', { name: label }));
  await waitFor(() => expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({
    eventStatus, keyword: '겨울', sidoCode: '11', eventCategory: 'EV01', page: 0,
  })));
  expect(screen.getByRole('button', { name: label })).toHaveAttribute('aria-pressed', 'true');
  expect(new URLSearchParams(screen.getByLabelText('test URL').textContent!).get('period')).toBe(period);
});

it('restores submitted search, period, region, category and page from a fresh URL and browser back', async () => {
  const user = userEvent.setup();
  mount('/events?region=11&kind=공연&period=month&q=겨울&page=1');
  await screen.findByRole('button', { name: '다음' });
  expect(screen.getByRole('searchbox', { name: '검색어' })).toHaveValue('겨울');
  expect(screen.getByRole('button', { name: '이번 달' })).toHaveAttribute('aria-pressed', 'true');
  await user.clear(screen.getByRole('searchbox', { name: '검색어' }));
  await user.type(screen.getByRole('searchbox', { name: '검색어' }), '봄{Enter}');
  await waitFor(() => expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({ keyword: '봄', page: 0 })));
  await user.click(screen.getByRole('button', { name: 'Test back' }));
  await waitFor(() => expect(screen.getByRole('searchbox', { name: '검색어' })).toHaveValue('겨울'));
  expect(screen.getByLabelText('지역')).toHaveValue('11');
  expect(screen.getByRole('button', { name: '공연' })).toHaveAttribute('aria-pressed', 'true');
  expect(screen.getByRole('button', { name: '이번 달' })).toHaveAttribute('aria-pressed', 'true');
  expect(new URLSearchParams(screen.getByLabelText('test URL').textContent!).get('page')).toBe('1');
});

it('clears every submitted filter including search and period to recover empty results', async () => {
  vi.mocked(searchAttractions).mockResolvedValue(result());
  mount('/events?region=11&kind=공연&period=weekend&q=겨울');
  await screen.findAllByRole('button', { name: '조건 초기화' });
  fireEvent.click(screen.getAllByRole('button', { name: '조건 초기화' }).at(-1)!);
  await waitFor(() => expect(screen.getByLabelText('test URL')).toBeEmptyDOMElement());
  expect(screen.getByRole('searchbox', { name: '검색어' })).toHaveValue('');
  expect(screen.getByRole('button', { name: '오늘' })).toHaveAttribute('aria-pressed', 'true');
  expect(screen.getByRole('button', { name: '전체' })).toHaveAttribute('aria-pressed', 'true');
  expect(screen.getByLabelText('지역')).toHaveValue('');
  expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({ eventStatus: 'ONGOING', page: 0 }));
});

it.each([
  ['2026-02-30', '2026-02-30'],
  ['not-a-date', 'not-a-date'],
] as const)('omits invalid event dates: %s', async (eventStart, eventEnd) => {
  vi.mocked(searchAttractions).mockImplementation(async query => query.sort === 'eventStart' ? result([{ ...event, eventStart, eventEnd }]) : result());
  mount();
  const link = await screen.findByRole('link', { name: /겨울 축제/ });
  expect(link.querySelector('time')).toBeNull();
  expect(link).not.toHaveTextContent('NaN');
});


it('broadens an empty keyword result without discarding the selected period and region', async () => {
  vi.mocked(searchAttractions).mockResolvedValue(result());
  mount('/events?region=11&kind=공연&period=weekend&q=겨울');
  fireEvent.click(await screen.findByRole('button', { name: '검색어 지우기' }));
  await waitFor(() => expect(screen.getByRole('searchbox', { name: '검색어' })).toHaveValue(''));
  const params = new URLSearchParams(screen.getByLabelText('test URL').textContent!);
  expect(params.has('q')).toBe(false);
  expect(params.get('region')).toBe('11');
  expect(params.get('kind')).toBe('공연');
  expect(params.get('period')).toBe('weekend');
});


it('keeps a focused draft across unrelated filters and trims the submitted keyword', async () => {
  const user = userEvent.setup();
  mount('/events?q=겨울');
  const input = screen.getByRole('searchbox', { name: '검색어' });
  await user.clear(input);
  await user.type(input, '  봄  ');
  fireEvent.click(screen.getByRole('button', { name: '이번 달' }));
  expect(input).toHaveValue('  봄  ');
  expect(input).toHaveFocus();
  await user.keyboard('{Enter}');
  await waitFor(() => expect(searchAttractions).toHaveBeenCalledWith(expect.objectContaining({ keyword: '봄', eventStatus: 'THIS_MONTH' })));
  expect(input).toHaveValue('봄');
  expect(input).toHaveFocus();
  fireEvent.click(screen.getByRole('button', { name: 'Test back' }));
  await waitFor(() => expect(input).toHaveValue('겨울'));
  fireEvent.click(screen.getByRole('button', { name: 'Test forward' }));
  await waitFor(() => expect(input).toHaveValue('봄'));
});

it('clears an unsubmitted draft on reset when the URL keyword is already empty', async () => {
  const user = userEvent.setup();
  mount('/events?region=11');
  const input = screen.getByRole('searchbox', { name: '검색어' });
  await user.type(input, '봄');
  await user.click(screen.getByRole('button', { name: '조건 초기화' }));
  expect(input).toHaveValue('');
  expect(screen.getByLabelText('지역')).toHaveFocus();
  await waitFor(() => expect(screen.getByLabelText('test URL')).toBeEmptyDOMElement());
});
