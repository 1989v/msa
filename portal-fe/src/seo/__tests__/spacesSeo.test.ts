import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { GOOGLEBOT_FILE_LIMIT, dioramaFiles, dioramaPages, portalPageHtml, renderGameSitemap, spaceSitemapEntries, withDioramaMeta } from '../../../scripts/prerender-seo.mjs';
import { extractRoutes, permitsRoute } from '../../../scripts/spa-routes.mjs';
import { GAME_ORIGIN, PLACE_ORIGIN, PORTAL_PAGES } from '../copy.mjs';
import { SPACE_EXHIBITS, SPACE_EXPERIENCES } from '../../pages/spaces/experiences.mjs';
const shell = '<html><head><!--seo:start--><title>Home</title><!--seo:end--></head><body><div id="root"></div></body></html>';
it('serves page-specific initial metadata and real destination links', () => {
  const html = portalPageHtml(shell, '/spaces');
  expect(html).toContain(`<title>${PORTAL_PAGES['/spaces'].title}</title>`);
  expect(html).toContain('<h1>가상여행</h1>');
  expect(html).toContain('https://1989v.com/spaces');
  SPACE_EXPERIENCES.forEach((space) => {
    expect(html).toContain(`href="${space.href}"`);
    expect(existsSync(`public${space.image}`)).toBe(true);
  });
  const nginx = readFileSync('nginx.conf', 'utf8');
  expect(nginx).toMatch(/location ~ \^\/\(tech\|portfolio\|shop\|spaces\)\$ \{[\s\S]*?try_files \/prerender\/\$1.html/);
});
it('allows /spaces and query strings in generated HTTP routing', () => {
  const routes = extractRoutes(readFileSync('src/App.tsx', 'utf8'));
  for (const path of ['/spaces', '/spaces?experience=walk', '/spaces?type=travel']) expect(permitsRoute(routes, '1989v.com', path)).toBe(true);
});

it('keeps unversioned Jeju gzip packs uncached and out of SPA fallback',()=>{
 const nginx=readFileSync('nginx.conf','utf8');const start=nginx.indexOf('location ~ "^/dioramas/jeju/');expect(start).toBeGreaterThan(0);
 const block=nginx.slice(start,nginx.indexOf('# Native ES modules',start));
 expect(block).toContain('gzip off;');expect(block).toContain('no-cache, must-revalidate');expect(block).toContain('try_files $uri =404;');expect(block).not.toContain('immutable');
 const jeju=SPACE_EXPERIENCES.find(s=>s.id==='jeju');expect(jeju).toMatchObject({category:'travel',categoryLabel:'3D 지도',width:1440,height:900,localHref:'/dioramas/jeju/index.html'});
});

describe('가상여행 정적 페이지', () => {
  const locs = (origin: string) => spaceSitemapEntries(origin).map((e) => e.loc);

  it('카드와 전시의 주소가 빠짐없이 그 호스트의 sitemap 에 들어간다', () => {
    const listed = [...locs(PLACE_ORIGIN), ...locs(GAME_ORIGIN)].sort();
    expect(listed).toEqual([...SPACE_EXPERIENCES, ...SPACE_EXHIBITS].map((s) => s.href).sort());
    for (const loc of locs(GAME_ORIGIN)) expect(renderGameSitemap([])).toContain(`<loc>${loc}</loc>`);
  });

  it('public 에 있는 디오라마 HTML 은 모두 색인 대상이다', () => {
    const files = readdirSync('public/dioramas', { recursive: true })
      .map(String).filter((f) => f.endsWith('.html')).map((f) => `dioramas/${f}`).sort();
    expect(dioramaPages().map((p) => p.file).sort()).toEqual(files);
  });

  it('디오라마마다 대표 주소와 공유 카드가 한 벌씩 들어간다', () => {
    for (const page of dioramaPages()) {
      const html = withDioramaMeta(readFileSync(`public/${page.file}`, 'utf8'), page);
      const head = new DOMParser().parseFromString(html.slice(0, html.indexOf('</head>')), 'text/html');
      const canonical = head.querySelectorAll('link[rel=canonical]');
      expect(canonical).toHaveLength(1);
      expect(canonical[0].getAttribute('href')).toBe(page.href);
      expect(head.querySelector('meta[property="og:title"]')?.getAttribute('content')).toBe(head.title);
      expect(existsSync(`public${page.image}`)).toBe(true);
      expect(withDioramaMeta(html, page)).toBe(html);
    }
  });

  it('내보내는 디오라마 HTML 은 구글봇이 끝까지 읽는 크기이고 뺀 스크립트는 원본 그대로다', () => {
    for (const page of dioramaPages()) {
      const source = readFileSync(`public/${page.file}`, 'utf8');
      const files = dioramaFiles(source, page);
      const html = files.find((f) => f.file === page.file)!.body;
      expect(Buffer.byteLength(html)).toBeLessThanOrEqual(GOOGLEBOT_FILE_LIMIT);
      const script = files.find((f) => f.file.endsWith('.js'));
      const rejoined = script
        ? html.replace(`<script src="${script.file.split('/').pop()}">`, () => `<script>${script.body}`)
        : html;
      expect(rejoined === withDioramaMeta(source, page)).toBe(true);
    }
  });

  it('스크립트를 빼도 한도를 넘는 디오라마는 빌드를 세운다', () => {
    const big = `<head><title>t</title><meta name="description" content="d"></head>${'가'.repeat(GOOGLEBOT_FILE_LIMIT)}`;
    expect(() => dioramaFiles(big, dioramaPages()[0])).toThrow(/2MB/);
  });

  it('제목이나 설명이 없는 디오라마는 빌드를 세운다', () => {
    expect(() => withDioramaMeta('<head><title>t</title></head>', dioramaPages()[0])).toThrow(/설명/);
  });
});
