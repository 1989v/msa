import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Link, MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import BlogPostPage from '../BlogPostPage';
import { toggleLike, ratePost, clearRating, type BlogPostDetail, type BlogReaction } from '../../../api/blogApi';

vi.mock('../../../api/blogApi', async (original) => ({
  ...await original<typeof import('../../../api/blogApi')>(),
  fetchPost: vi.fn(), fetchComments: vi.fn(async () => []),
  toggleLike: vi.fn(), ratePost: vi.fn(), clearRating: vi.fn(),
}));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
vi.mock('../../../auth/useAuth', () => ({ useAuth: () => ({ isLoggedIn: false }) }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => {} }));
vi.mock('../BlogShell', () => ({ default: ({ children }: { children: React.ReactNode }) => <>{children}</> }));
vi.mock('../BlogConcepts', () => ({ ConceptChips: () => null }));
vi.mock('../CommentThread', () => ({ default: () => null }));
vi.mock('../MarkdownBody', () => ({ default: () => null }));
vi.mock('../ReadingProgress', () => ({ default: () => null }));
vi.mock('../RelatedPosts', () => ({ default: () => null }));
vi.mock('../../../components/ads/AdSlot', () => ({ default: () => null }));
vi.mock('../../../components/favorite/FavoriteButton', () => ({ default: () => null }));
vi.mock('../../../components/share/SharePanel', () => ({ default: () => null }));
afterEach(() => { cleanup(); vi.clearAllMocks(); });

function detail(slug: string): BlogPostDetail {
  return {
    post: {
      id: slug === 'a' ? 1 : 2, slug, title: slug, summary: '', coverImageUrl: null,
      categoryPath: '/tech', categoryName: 'Tech', status: 'PUBLISHED',
      author: { handle: 'author', displayName: 'Author', avatarUrl: null, bio: null },
      publishedAt: null, updatedAt: null, readingMinutes: 4, viewCount: 13,
      likeCount: 2, commentCount: 3, ratingAverage: 0, ratingCount: 0,
    },
    body: 'Original body', breadcrumb: [], liked: false, myScore: null,
    conceptIds: ['concept'], shortUrl: '/s/original',
  };
}
function mount() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false, staleTime: Infinity } } });
  client.setQueryData(['blog', 'post', 'a'], detail('a'));
  client.setQueryData(['blog', 'post', 'b'], detail('b'));
  render(<QueryClientProvider client={client}><MemoryRouter initialEntries={['/posts/a']}>
    <Link to="/posts/b">Next post</Link>
    <Routes><Route path="/posts/:slug" element={<BlogPostPage />} /></Routes>
  </MemoryRouter></QueryClientProvider>);
  return client;
}
const next: BlogReaction = { liked: true, likeCount: 3, ratingAverage: 4, ratingCount: 1, myScore: 4 };

it('updates only the initiating slug after navigation and preserves detail fields', async () => {
  let finish!: (value: BlogReaction) => void;
  vi.mocked(toggleLike).mockImplementation(() => new Promise((resolve) => { finish = resolve; }));
  const client = mount();
  fireEvent.click(screen.getByRole('button', { name: /좋아요 2/ }));
  await waitFor(() => expect(toggleLike).toHaveBeenCalledWith('a'));
  expect(client.getQueryData(['blog', 'post', 'a'])).toEqual(detail('a'));
  fireEvent.click(screen.getByRole('link', { name: 'Next post' }));
  expect(screen.getByRole('button', { name: /좋아요 2/ })).toBeEnabled();
  await act(async () => finish(next));
  await waitFor(() => expect(client.getQueryData<BlogPostDetail>(['blog', 'post', 'a'])?.liked).toBe(true));
  expect(client.getQueryData(['blog', 'post', 'a'])).toEqual({
    ...detail('a'), liked: true, myScore: 4,
    post: { ...detail('a').post, likeCount: 3, ratingAverage: 4, ratingCount: 1 },
  });
  expect(client.getQueryData(['blog', 'post', 'b'])).toEqual(detail('b'));
  expect(screen.getByRole('button', { name: /좋아요 2/ })).toHaveAttribute('aria-pressed', 'false');
});

it('uses the successful cached score to clear a repeated rating', async () => {
  vi.mocked(ratePost).mockResolvedValue(next);
  vi.mocked(clearRating).mockResolvedValue({ ...next, myScore: null, ratingCount: 0, ratingAverage: 0 });
  const client = mount();
  fireEvent.click(screen.getByRole('button', { name: '4점' }));
  await waitFor(() => expect(client.getQueryData<BlogPostDetail>(['blog', 'post', 'a'])?.myScore).toBe(4));
  await waitFor(() => expect(screen.getByRole('button', { name: '4점' })).toBeEnabled());
  fireEvent.click(screen.getByRole('button', { name: '4점' }));
  await waitFor(() => expect(clearRating).toHaveBeenCalledWith('a'));
  expect(ratePost).toHaveBeenCalledWith('a', 4);
  await waitFor(() => expect(client.getQueryData<BlogPostDetail>(['blog', 'post', 'a'])?.myScore).toBeNull());
});
