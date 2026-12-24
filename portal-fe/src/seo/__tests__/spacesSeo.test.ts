import { readFileSync, existsSync } from 'node:fs';
import { expect, it } from 'vitest';
import { portalPageHtml } from '../../../scripts/prerender-seo.mjs';
import { extractRoutes, permitsRoute } from '../../../scripts/spa-routes.mjs';
import { PORTAL_PAGES } from '../copy.mjs';
import { SPACE_EXPERIENCES } from '../../pages/spaces/experiences.mjs';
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
