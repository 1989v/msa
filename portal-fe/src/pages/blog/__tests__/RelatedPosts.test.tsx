import { render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fetchPosts, type BlogPostSummary } from '../../../api/blogApi';
import RelatedPosts from '../RelatedPosts';
import { selectRelatedPosts } from '../selectRelatedPosts';
vi.mock('../../../api/blogApi', () => ({ fetchPosts: vi.fn() }));
const post = (id: number): BlogPostSummary => ({
  id, slug: `post-${id}`, title: `글 ${id}`, summary: '요약', coverImageUrl: null,
  categoryPath: '/tech/server', categoryName: '서버', status: 'PUBLISHED',
  author: { handle: 'writer', displayName: '글쓴이', avatarUrl: null, bio: null },
  publishedAt: null, updatedAt: null, readingMinutes: 4, viewCount: 0, likeCount: 0,
  commentCount: 0, ratingAverage: 0, ratingCount: 0,
});
const page = (items: BlogPostSummary[]) => ({ items, page: 0, size: 8, totalElements: items.length, totalPages: 1 });
function mount(current = post(1), conceptIds?: string[]) {
 const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
 return render(<QueryClientProvider client={client}><MemoryRouter><RelatedPosts post={current} conceptIds={conceptIds} /></MemoryRouter></QueryClientProvider>);
}
describe('RelatedPosts', () => {
 beforeEach(() => { vi.mocked(fetchPosts).mockReset(); });
 it('excludes self, duplicate IDs/slugs, drafts and caps at three', () => {
  expect(selectRelatedPosts([post(1), {...post(2), slug: 'post-1'}, post(3), post(3), {...post(4), slug: 'post-3'}, {...post(5), status: 'DRAFT'}, post(6), post(7), post(8)], post(1)).map(p => p.id)).toEqual([3,6,7]);
 });
 it('prioritizes concept, fills category and attributes authors', async () => {
  vi.mocked(fetchPosts).mockImplementation(async params => page(params.concept ? [post(2)] : [post(2),post(3),post(4)]));
  mount(post(1), ['kafka', 'unused']);
  await screen.findByRole('link', {name:'글 4'});
  expect(screen.getAllByRole('heading', {level:3}).map(h=>h.textContent)).toEqual(['글 2','글 3','글 4']);
  expect(screen.getByRole('link', {name:'글 2'})).toHaveAttribute('href','/posts/post-2');
  expect(screen.getAllByRole('link', {name:'글쓴이'})[0]).toHaveAttribute('href','/authors/writer');
  expect(fetchPosts).toHaveBeenCalledWith({concept:'kafka',page:0,size:8});
  expect(fetchPosts).toHaveBeenCalledTimes(2);
 });
 it('keeps category discovery on failure', async () => {
  vi.mocked(fetchPosts).mockRejectedValue(new Error('unavailable')); mount();
  await waitFor(()=>expect(fetchPosts).toHaveBeenCalledTimes(1));
  expect(screen.getByRole('link', {name:'서버 글 더 보기'})).toHaveAttribute('href','/c/tech/server');
  expect(screen.queryByRole('list')).not.toBeInTheDocument();
 });
 it.each(['concept', 'category'])('uses surviving results when %s request fails', async (failure) => {
  vi.mocked(fetchPosts).mockImplementation(async params => {
   if ((failure === 'concept') === Boolean(params.concept)) throw new Error('unavailable');
   return page([post(2)]);
  });
  mount(post(1), ['kafka']);
  expect(await screen.findByRole('link', {name:'글 2'})).toBeInTheDocument();
  expect(screen.getByRole('link', {name:'서버 글 더 보기'})).toBeInTheDocument();
 });
 it('skips absent category/concept', () => {
  mount({...post(1), categoryPath:''}); expect(fetchPosts).not.toHaveBeenCalled(); expect(screen.queryByRole('region')).not.toBeInTheDocument();
 });
});
