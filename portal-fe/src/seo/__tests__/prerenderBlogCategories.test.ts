import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { blogCategoryPages, blogSitemapEntries } from '../../../scripts/prerender-seo.mjs';
import { blogCategoryUrl } from '../copy.mjs';

const shell = '<html lang="ko"><head><!--seo:start--><title>Home</title><!--seo:end--></head><body><div id="root"></div></body></html>';
const post = (slug: string, categoryPath: string) => ({
  slug, categoryPath, categoryName: '검색', title: `제목 ${slug}`, summary: `요약 ${slug}`, publishedAt: '2026-10-15T19:50:38',
});
const blog = {
  categories: [
    { path: '/tech', name: '기술', description: '서버 · 검색', postCount: 2 },
    { path: '/tech/server/search', name: '검색', description: '색인 · 랭킹', postCount: 1 },
    { path: '/life', name: '일상', description: '취미 · 기록', postCount: 0 },
  ],
  posts: [post('a', '/tech/server/search'), post('b', '/tech'), post('c', '/technology')],
};
const page = (path: string) => {
  const found = blogCategoryPages(shell, blog).find((p: { path: string }) => p.path === `prerender/_hosts/blog.1989v.com/c${path}.html`);
  return new DOMParser().parseFromString(found!.html, 'text/html');
};
const links = (doc: Document) => Array.from(doc.querySelectorAll('ul a')).map((a) => a.getAttribute('href'));

describe('블로그 분류 프리렌더', () => {
  it('제목 · 대표 주소 · 하위 분류의 글까지 초기 HTML 에 싣는다', () => {
    const doc = page('/tech');
    expect(doc.title).toContain('기술');
    expect(doc.querySelector('link[rel=canonical]')?.getAttribute('href')).toBe(blogCategoryUrl('/tech'));
    expect(doc.querySelector('meta[name=robots]')).toBeNull();
    expect(links(doc)).toEqual(['/posts/a', '/posts/b']);
    expect(doc.body.textContent).toContain('요약 a');
    expect(links(page('/tech/server/search'))).toEqual(['/posts/a']);
  });

  it('글이 없는 분류는 noindex 이고 sitemap 과 분류 링크에서 빠진다', () => {
    expect(page('/life').querySelector('meta[name=robots]')?.getAttribute('content')).toBe('noindex, follow');
    expect(page('/tech').querySelector('a[href="/c/life"]')).toBeNull();
    const locs = blogSitemapEntries(blog).map((e) => e.loc);
    expect(locs).toContain(blogCategoryUrl('/tech'));
    expect(locs).not.toContain(blogCategoryUrl('/life'));
  });

  it('nginx 가 분류 주소를 blog 호스트의 프리렌더 파일로 잇는다', () => {
    const rule = readFileSync('nginx.conf', 'utf8').match(/location ~ (\^\/c\/\S+) \{[\s\S]*?try_files (\S+) @spa_or_404;/);
    const [, pattern, file] = rule!;
    const emitted = blogCategoryPages(shell, blog).map((p: { path: string }) => `/${p.path}`);
    for (const { path } of blog.categories) {
      const match = `/c${path}`.match(new RegExp(pattern));
      expect(emitted).toContain(file.replace('$host', 'blog.1989v.com').replace('$1', match![1]));
    }
  });
});
