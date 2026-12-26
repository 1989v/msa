import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { UnifiedHit, UnifiedResult } from '../../../api/searchApi';

vi.mock('../../../components/GNB', () => ({ default: () => null }));
vi.mock('../../../components/Footer', () => ({ default: () => null }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => undefined }));
vi.mock('../../../analytics/tracker', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../../../analytics/tracker')>()),
  track: vi.fn(),
}));
vi.mock('../../../api/searchApi', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../../../api/searchApi')>()),
  fetchUnifiedSearch: vi.fn(),
}));

import { fetchUnifiedSearch } from '../../../api/searchApi';
import UnifiedSearchPage from '../UnifiedSearchPage';
import { clearSearchResultCache } from '../searchResultCache';

/*
 * 통합 검색의 summary 는 화면이 손대지 않는다 — 관광지는 서버가 목록 요약을 이미 정리했고,
 * 다른 타입 본문에 관광 원천 정리(태그 제거)를 걸면 `List<String>` 같은 글자가 지워진다.
 * 판정은 그려진 DOM 텍스트다.
 */

const hit = (over: Partial<UnifiedHit>): UnifiedHit => ({
  type: 'blog_post', id: '1', slug: 's', title: 't', summary: null, category: null, thumbnailUrl: null, facets: {}, score: 1,
  ...over,
});

beforeEach(() => {
  clearSearchResultCache();
  vi.mocked(fetchUnifiedSearch).mockReset();
});
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe('UnifiedSearchPage summary', () => {
  it('관광지 외 타입의 summary 는 받은 글자 그대로 보인다(List<String> 이 지워지지 않는다)', async () => {
    const result: UnifiedResult = {
      query: 'kotlin',
      understood: { type: null, residual: null },
      groups: [
        { type: 'blog_post', total: 1, hits: [hit({ id: 'b1', title: '제네릭', summary: 'List<String> 은 불공변이다' })] },
        { type: 'attraction', total: 1, hits: [hit({ type: 'attraction', id: 'a1', title: '극장', summary: 'K-movie <PARASITE> - …' })] },
      ],
    };
    vi.mocked(fetchUnifiedSearch).mockResolvedValue(result);
    render(
      <MemoryRouter initialEntries={['/search?q=kotlin']}>
        <UnifiedSearchPage />
      </MemoryRouter>,
    );

    expect(await screen.findByText('List<String> 은 불공변이다')).toBeInTheDocument();
    // 관광지도 서버 값을 다시 풀지 않는다
    expect(screen.getByText('K-movie <PARASITE> - …')).toBeInTheDocument();
  });
});

describe('UnifiedSearchPage 썸네일', () => {
  it('http tong 썸네일은 https 로, 다른 호스트는 그대로 그린다', async () => {
    const result: UnifiedResult = {
      query: '궁',
      understood: { type: null, residual: null },
      groups: [
        { type: 'attraction', total: 1, hits: [hit({ type: 'attraction', id: 'a1', title: '경복궁', thumbnailUrl: 'http://tong.visitkorea.or.kr/cms/resource/1/t.jpg' })] },
        { type: 'blog_post', total: 1, hits: [hit({ id: 'b1', title: '글', thumbnailUrl: 'http://example.com/cover.jpg' })] },
      ],
    };
    vi.mocked(fetchUnifiedSearch).mockResolvedValue(result);
    const { container } = render(
      <MemoryRouter initialEntries={['/search?q=궁']}>
        <UnifiedSearchPage />
      </MemoryRouter>,
    );

    await screen.findByText('경복궁');
    expect(container.querySelectorAll('img[src^="https://tong."]')).toHaveLength(1);
    expect(container.querySelectorAll('img[src^="http://tong."]')).toHaveLength(0);
    expect(container.querySelector('img[src="http://example.com/cover.jpg"]')).not.toBeNull();
  });
});


function Navigation() {
  const navigate = useNavigate();
  const location = useLocation();
  return <>
    <span aria-label="location">{location.pathname}{location.search}</span>
    <button onClick={() => navigate('/elsewhere')}>leave</button>
    <button onClick={() => navigate(-1)}>back</button>
    <button onClick={() => navigate(1)}>forward</button>
  </>;
}

function searchPage(entry: string) {
  return render(<MemoryRouter initialEntries={[entry]}>
    <Navigation />
    <Routes>
      <Route path="/search" element={<UnifiedSearchPage />} />
      <Route path="/elsewhere" element={<p>elsewhere</p>} />
    </Routes>
  </MemoryRouter>);
}

function response(query: string, title: string, type: UnifiedHit['type'] = 'game'): UnifiedResult {
  return { query, understood: { type: null, residual: null }, groups: [
    { type, total: 1, hits: [hit({ type, id: title, title })] },
  ] };
}

function deferred<T>() {
  let resolve!: (value: T) => void;
  let reject!: (reason?: unknown) => void;
  const promise = new Promise<T>((res, rej) => { resolve = res; reject = rej; });
  return { promise, resolve, reject };
}

function submitQuery(query: string) {
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: query } });
  fireEvent.submit(screen.getByRole('search'));
}

describe('category search and recovery', () => {
  it('selects a category before submitting and preserves it in the URL and request', async () => {
    vi.mocked(fetchUnifiedSearch).mockResolvedValue(response('coffee', 'coffee game'));
    searchPage('/search');
    fireEvent.click(screen.getByRole('button', { name: '게임' }));
    expect(screen.getByRole('button', { name: '게임' })).toHaveAttribute('aria-pressed', 'true');
    expect(fetchUnifiedSearch).not.toHaveBeenCalled();
    submitQuery('coffee');
    await screen.findByText('coffee game');
    expect(fetchUnifiedSearch).toHaveBeenLastCalledWith('coffee', 'game', undefined, 20);
    expect(screen.getByLabelText('location')).toHaveTextContent('/search?q=coffee&type=game');
  });

  it('ignores unsupported URL categories and searches all categories', async () => {
    vi.mocked(fetchUnifiedSearch).mockResolvedValue(response('coffee', 'all results'));
    searchPage('/search?q=coffee&type=unknown');
    await screen.findByText('all results');
    expect(fetchUnifiedSearch).toHaveBeenCalledWith('coffee', undefined, undefined, 5);
    expect(screen.getByRole('button', { name: '전체' })).toHaveAttribute('aria-pressed', 'true');
  });

  it('restores results immediately after leaving and going back, retains them when refresh fails, and retries', async () => {
    const refresh = deferred<UnifiedResult>();
    vi.mocked(fetchUnifiedSearch)
      .mockResolvedValueOnce(response('coffee', 'saved result'))
      .mockReturnValueOnce(refresh.promise)
      .mockResolvedValueOnce(response('coffee', 'new result'));
    searchPage('/search?q=coffee&type=game');
    await screen.findByText('saved result');
    fireEvent.click(screen.getByRole('button', { name: 'leave' }));
    expect(screen.queryByText('saved result')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'back' }));
    expect(screen.getByText('saved result')).toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent('최신 결과를 불러오는 중입니다');
    await act(async () => refresh.reject(new Error('offline')));
    expect(screen.getByRole('alert')).toHaveTextContent('이전 검색 결과를 보여 드립니다');
    expect(screen.getByText('saved result')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '다시 검색' }));
    await screen.findByText('new result');
    expect(fetchUnifiedSearch).toHaveBeenLastCalledWith('coffee', 'game', undefined, 20);
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });

  it('keeps query and category history separate and never shows another category while waiting', async () => {
    const scoped = deferred<UnifiedResult>();
    const allRefresh = deferred<UnifiedResult>();
    vi.mocked(fetchUnifiedSearch)
      .mockResolvedValueOnce(response('coffee', 'all coffee'))
      .mockReturnValueOnce(scoped.promise)
      .mockReturnValueOnce(allRefresh.promise)
      .mockReturnValue(new Promise<UnifiedResult>(() => {}));
    searchPage('/search?q=coffee');
    await screen.findByText('all coffee');
    fireEvent.click(screen.getByRole('button', { name: '게임' }));
    expect(screen.queryByText('all coffee')).not.toBeInTheDocument();
    await act(async () => scoped.resolve(response('coffee', 'game coffee')));
    fireEvent.click(screen.getByRole('button', { name: 'back' }));
    expect(screen.getByText('all coffee')).toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent('최신 결과를 불러오는 중입니다');
    expect(screen.queryByText('game coffee')).not.toBeInTheDocument();
    expect(screen.getByLabelText('location')).toHaveTextContent('/search?q=coffee');
    fireEvent.click(screen.getByRole('button', { name: 'forward' }));
    expect(screen.getByText('game coffee')).toBeInTheDocument();
    expect(screen.getByLabelText('location')).toHaveTextContent('type=game');
  });

  it('marks restored results as refreshing when returning before the next query finishes', async () => {
    const next = deferred<UnifiedResult>();
    const refresh = deferred<UnifiedResult>();
    vi.mocked(fetchUnifiedSearch)
      .mockResolvedValueOnce(response('first', 'cached first'))
      .mockReturnValueOnce(next.promise)
      .mockReturnValueOnce(refresh.promise);
    searchPage('/search?q=first');
    await screen.findByText('cached first');
    submitQuery('second');
    fireEvent.click(screen.getByRole('button', { name: 'back' }));
    expect(screen.getByText('cached first')).toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent('최신 결과를 불러오는 중입니다');
    await act(async () => next.resolve(response('second', 'late second')));
    expect(screen.queryByText('late second')).not.toBeInTheDocument();
    await act(async () => refresh.resolve(response('first', 'fresh first')));
    expect(screen.getByText('fresh first')).toBeInTheDocument();
  });

  it('does not replace the current query with a late response from an older request', async () => {
    const old = deferred<UnifiedResult>();
    vi.mocked(fetchUnifiedSearch).mockReturnValueOnce(old.promise).mockResolvedValueOnce(response('new', 'current result'));
    searchPage('/search?q=old');
    submitQuery('new');
    await screen.findByText('current result');
    await act(async () => old.resolve(response('old', 'late old result')));
    expect(screen.getByText('current result')).toBeInTheDocument();
    expect(screen.queryByText('late old result')).not.toBeInTheDocument();
  });

  it('broadens empty scoped results with the same query', async () => {
    vi.mocked(fetchUnifiedSearch)
      .mockResolvedValueOnce({ query: 'coffee', understood: { type: null, residual: null }, groups: [] })
      .mockResolvedValueOnce(response('coffee', 'broader result'));
    searchPage('/search?q=coffee&type=game');
    fireEvent.click(await screen.findByRole('button', { name: '전체에서 검색' }));
    await screen.findByText('broader result');
    expect(fetchUnifiedSearch).toHaveBeenLastCalledWith('coffee', undefined, undefined, 5);
    expect(screen.getByLabelText('location')).toHaveTextContent('/search?q=coffee');
  });

  it('retries a failed first request without changing the query or category', async () => {
    vi.mocked(fetchUnifiedSearch).mockRejectedValueOnce(new Error('offline')).mockResolvedValueOnce(response('coffee', 'retried result'));
    searchPage('/search?q=coffee&type=game');
    await screen.findByRole('alert');
    fireEvent.click(screen.getByRole('button', { name: '다시 검색' }));
    await screen.findByText('retried result');
    expect(fetchUnifiedSearch).toHaveBeenCalledTimes(2);
    expect(fetchUnifiedSearch).toHaveBeenLastCalledWith('coffee', 'game', undefined, 20);
  });

  it('refreshes when submitting the unchanged query again', async () => {
    vi.mocked(fetchUnifiedSearch).mockResolvedValueOnce(response('coffee', 'first result')).mockResolvedValueOnce(response('coffee', 'refreshed result'));
    searchPage('/search?q=coffee&type=game');
    await screen.findByText('first result');
    submitQuery('coffee');
    await screen.findByText('refreshed result');
    await waitFor(() => expect(fetchUnifiedSearch).toHaveBeenCalledTimes(2));
  });
});
