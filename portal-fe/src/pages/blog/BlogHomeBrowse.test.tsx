import { render, screen, fireEvent, waitFor, cleanup, within } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ReactNode } from 'react';
import type { BlogCategoryNode, BlogPostSummary } from '../../api/blogApi';
import { fetchCategories, fetchPosts } from '../../api/blogApi';
import BlogHomePage from './BlogHomePage';
vi.mock('../../api/blogApi', () => ({ fetchCategories: vi.fn(), fetchPosts: vi.fn() }));
vi.mock('../../components/dispenser/PickSheet', () => ({ PickPanel: () => null }));
vi.mock('./BlogShell', () => ({ default: ({ children }: { children: ReactNode }) => <>{children}</> }));
vi.mock('../../components/favorite/FavoriteButton', () => ({ default: () => null }));
vi.mock('../../seo/useSeo', () => ({ useSeo: vi.fn() }));
vi.mock('../../hooks/useHeritageSurface', () => ({ useHeritageSurface: vi.fn() }));
const article: BlogPostSummary = {
 id: 1, slug: 'entry', title: '목록의 글', summary: '요약', coverImageUrl: null, categoryPath: '/tech', categoryName: '기술',
 author: { handle: 'writer', displayName: '작성자', avatarUrl: null, bio: null }, status: 'PUBLISHED', publishedAt: null, updatedAt: null,
 readingMinutes: 1, viewCount: 0, likeCount: 0, commentCount: 0, ratingAverage: 0, ratingCount: 0,
};
const result = (page = 0, items = [article]) => ({ items, page, size: 12, totalElements: 24, totalPages: 2 });
const child: BlogCategoryNode = { id: 2, slug: 'server', name: '서버', description: null, path: '/tech/server', depth: 2, orderNo: 1, postCount: 1, children: [] };
const topic = { ...child, id: 1, slug: 'tech', name: '기술', path: '/tech', depth: 1, children: [child] };
function Info() { const l = useLocation(); return <output data-testid="location">{JSON.stringify({ pathname: l.pathname, search: l.search, hash: l.hash, state: l.state })}</output>; }
function Detail() { const navigate = useNavigate(); return <button onClick={() => navigate(-1)}>목록으로 돌아가기</button>; }
function mount(state: unknown = { retained: 'yes' }) {
 const client = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 } } });
 render(<QueryClientProvider client={client}><MemoryRouter initialEntries={[{ pathname: '/blog', search: '?source=home', hash: '#latest', state }]}><Info /><Routes><Route path="/blog" element={<BlogHomePage />} /><Route path="*" element={<Detail />} /></Routes></MemoryRouter></QueryClientProvider>);
}
afterEach(cleanup);
beforeEach(() => {
 vi.clearAllMocks(); vi.mocked(fetchCategories).mockResolvedValue([topic]);
 vi.mocked(fetchPosts).mockImplementation(async (p = {}) => p.size === 60 || p.categoryPath ? result(0, []) : result(p.page));
});
describe('Blog home browsing', () => {
 it('preserves address and state, focuses latest heading and restores page after reading', async () => {
  mount(); fireEvent.click(await screen.findByRole('button', { name: '다음' }));
  await waitFor(() => expect(fetchPosts).toHaveBeenCalledWith({ page: 1, size: 12 }));
  expect(screen.getByRole('heading', { name: '최신 글' })).toHaveFocus();
  expect(JSON.parse(screen.getByTestId('location').textContent!)).toEqual({ pathname: '/blog', search: '?source=home', hash: '#latest', state: { retained: 'yes', blogHomePage: 1 } });
  fireEvent.click(await screen.findByRole('link', { name: /목록의 글/ }));
  fireEvent.click(screen.getByRole('button', { name: '목록으로 돌아가기' }));
  expect(await screen.findByText('2 / 2')).toBeInTheDocument();
 });
 it('links child categories outside the parent card', async () => {
  mount(); const nav = await screen.findByRole('navigation', { name: '기술 세부 주제' });
  const link = within(nav).getByRole('link', { name: '서버' });
  expect(link).toHaveAttribute('href', '/c/tech/server'); expect(link.parentElement?.closest('a')).toBeNull();
  expect(screen.getByRole('heading', { name: '기술' }).closest('a')).toHaveAttribute('href', '/c/tech');
 });
 it('retries categories independently while posts remain available', async () => {
  vi.mocked(fetchCategories).mockRejectedValueOnce(new Error('offline')); mount();
  expect(await screen.findByText('목록의 글')).toBeInTheDocument();
  fireEvent.click(await screen.findByRole('button', { name: '주제 다시 불러오기' }));
  expect(await screen.findByRole('navigation', { name: '기술 세부 주제' })).toBeInTheDocument();
  expect(fetchCategories).toHaveBeenCalledTimes(2);
 });
 it.each(['empty', 'error'])('offers first page for later %s page', async (mode) => {
  vi.mocked(fetchPosts).mockImplementation(async (p = {}) => {
   if (p.page === 1) { if (mode === 'error') throw new Error('offline'); return result(1, []); }
   return p.size === 60 || p.categoryPath ? result(0, []) : result();
  });
  mount({ blogHomePage: 1 }); fireEvent.click(await screen.findByRole('button', { name: '첫 페이지 보기' }));
  expect(await screen.findByText('목록의 글')).toBeInTheDocument(); expect(screen.getByRole('heading', { name: '최신 글' })).toHaveFocus();
  expect(JSON.parse(screen.getByTestId('location').textContent!).state.blogHomePage).toBe(0);
 });
 it.each([-1, 1.5, '1', null])('ignores invalid saved page %s', async (blogHomePage) => {
  mount({ blogHomePage }); await screen.findByText('목록의 글');
  expect(fetchPosts).toHaveBeenCalledWith({ page: 0, size: 12 }); expect(screen.getByRole('button', { name: '이전' })).toBeDisabled();
 });
});
