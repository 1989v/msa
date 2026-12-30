import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { placeHreflangAlternates, placeHubMeta, placeUrl } from '../copy.mjs';
import sites from '../../pages/place/tour3d/sites.json';
import { placeHubPages, placeHubSitemapEntries } from '../../../scripts/prerender-seo.mjs';
import { extractRoutes, permitsRoute } from '../../../scripts/spa-routes.mjs';
const langs = ['ko','en','ja','zh-CN'];
const shell = '<!doctype html><html lang="ko"><head><!--seo:start--><title>Test</title><!--seo:end--></head><body><div id="root"></div></body></html>';
describe('four-language travel hubs', () => {
  it('shares reciprocal canonical alternates only for existing language hubs', () => {
    const expected = [...langs.map(lang => ({hreflang:lang,href:placeUrl(lang)})),{hreflang:'x-default',href:placeUrl('en')}];
    expect(placeHreflangAlternates('')).toEqual(expected);
    expect(placeHreflangAlternates('/regions/11').map((alt: {hreflang:string}) => alt.hreflang)).toEqual(['ko','en','x-default']);
    expect(placeHubSitemapEntries().map((entry: {loc:string}) => entry.loc)).toEqual(langs.map(lang => placeUrl(lang)));
    for (const entry of placeHubSitemapEntries()) expect(entry.alternates).toEqual(expected);
  });
  it('renders all four host-specific shells with matching runtime metadata and truthful localized content', () => {
    const pages = placeHubPages(shell,{ko:[],en:[]},{ko:[],en:[]});
    expect(pages).toHaveLength(4);
    for (const [index,lang] of langs.entries()) {
      const doc = new DOMParser().parseFromString(pages[index].html,'text/html');
      expect(doc.documentElement.lang).toBe(lang);
      expect(doc.title).toBe(placeHubMeta(lang).title);
      expect(doc.querySelector('link[rel=canonical]')?.getAttribute('href')).toBe(placeUrl(lang));
      expect([...doc.querySelectorAll('link[hreflang]')].map(el => el.getAttribute('hreflang'))).toEqual([...langs,'x-default']);
      if (index>1) {
        expect(doc.querySelectorAll('main li a')).toHaveLength(sites.length);
        expect(doc.querySelector('meta[property="og:locale"]')?.getAttribute('content')).toBe(lang==='ja'?'ja_JP':'zh_CN');
        expect(doc.querySelector('main')?.textContent).toContain(String(sites.length));
        expect(doc.querySelector('link[type="application/rss+xml"]')).toBeNull();
      }
    }
  });
  it('allows language/region aliases for SPA reloads and uses host-keyed nginx hub files', () => {
    const source = readFileSync('src/App.tsx','utf8');
    const routes = extractRoutes(source);
    for (const lang of ['ja','zh-cn']) for (const path of ['', '/place','/regions/11','/place/regions/11','/attractions/gyeongbokgung']) expect(permitsRoute(routes,'place.1989v.com',`/${lang}${path}`)).toBe(true);
    const nginx = readFileSync('nginx.conf','utf8');
    for (const lang of ['ja','zh-cn']) expect(nginx).toContain(`try_files /prerender/_hosts/$host.${lang}.html /index.html;`);
  });
});
