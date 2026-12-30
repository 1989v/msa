import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { cafeMeta, cafeRelatedDrinkNames } from '../copy.mjs';
import { rankSitemapEntries, renderCafeBrandHtml, renderCafeDrinkHtml, renderCafeHtml, sortCafeBrandMenus } from '../../../scripts/prerender-seo.mjs';
const shell = '<html lang="ko"><head><!--seo:start--><title>x</title><!--seo:end--></head><body><div id="root"></div></body></html>';
describe('cafe dedicated SEO', () => {
  it('renders the cafe title, description and canonical in initial HTML', () => {
    const meta = cafeMeta();
    const html = renderCafeHtml(shell);
    expect(html).toContain(`<title>${meta.title}</title>`);
    expect(html).toContain(meta.description);
    expect(html).toContain('href="https://rank.1989v.com/cafe"');
    expect(meta.noindex).toBe(false);
    expect(html).not.toContain('시군구별 최저가');
  });
  it('excludes query combinations and detail variants from indexing', () => {
    expect(cafeMeta({ filtered: true }).noindex).toBe(true);
    expect(cafeMeta({ detail: true }).noindex).toBe(true);
    expect(cafeMeta({ detail: true, drinkKey: 'v1_example' }).canonical).toBe('https://rank.1989v.com/cafe/drinks/v1_example');
    const nginx = readFileSync(resolve(__dirname, '../../../nginx.conf'), 'utf8');
    expect(nginx).toContain('try_files /prerender/_hosts/$host/cafe.html /index.html;');
    expect(nginx).toContain('add_header X-Robots-Tag $cafe_robots_tag always;');
    const script = readFileSync(resolve(__dirname, '../../../scripts/prerender-seo.mjs'), 'utf8');
    expect(script).toContain("{ loc: rankUrl('/cafe'), priority: '0.7', lastmod: cafeLastmod }");
    expect(script).toContain('prerender/_hosts/${RANK_HOST}/cafe.html');
  });
});

it('keeps search and condition tools noindex before JS while preserving the main canonical', () => {
  const nginx = readFileSync(resolve(__dirname, '../../../nginx.conf'), 'utf8');
  expect(nginx).toMatch(/location ~ \^\/cafe\/\(search\|filter\|results\)\/\?\$ \{[^}]*X-Robots-Tag \$private_robots_tag always;/);
  expect(cafeMeta({ filtered: true }).canonical).toBe('https://rank.1989v.com/cafe');
  expect(renderCafeHtml(shell)).toContain('href="/cafe/filter"');
  expect(renderCafeHtml(shell)).toContain('디카페인은 0mg와 다릅니다.');
});

it('serves drink WebP files without falling through to the private detail SPA', () => {
  const nginx = readFileSync(resolve(__dirname, '../../../nginx.conf'), 'utf8');
  expect(nginx).toMatch(/location \^~ \/cafe\/drinks\/ \{\s*[^]*?location ~ \\.webp\$ \{[^}]*Cache-Control "no-cache, must-revalidate";[^}]*try_files \$uri =404;/);
});

it('indexes a drink comparison only when enough cafes sell it, with the same rule in HTML, nginx and the screen', () => {
  expect(cafeMeta({ drinkName: '아메리카노', brandCount: 11 }).noindex).toBe(false);
  expect(cafeMeta({ drinkName: '아메리카노', brandCount: 4 }).noindex).toBe(true);
  expect(cafeMeta({ drinkName: '아메리카노', brandCount: 11, filtered: true }).noindex).toBe(true);
  expect(cafeMeta({ drinkName: '아메리카노', brandCount: 11 }).canonical).toBe('https://rank.1989v.com/cafe/drink/%EC%95%84%EB%A9%94%EB%A6%AC%EC%B9%B4%EB%85%B8');
  const html = renderCafeDrinkHtml(shell, {
    drinkName: '아메리카노', brandCount: 2,
    brands: [
      { brandName: '메가MGC커피', representative: { menuName: '아메리카노', temperature: 'ICE', sizeLabel: null, cupVolumeMl: 710, caffeineMg: 199.7, caffeineStatus: 'DISCLOSED', sugarG: 0, kcal: 12.2 } },
      { brandName: '우지커피', representative: { menuName: '디카페인 아메리카노', temperature: 'HOT', sizeLabel: '20oz', cupVolumeMl: 591, caffeineMg: 0, caffeineStatus: 'DECAF', sugarG: null, kcal: 15 } },
      { brandName: '커피에반하다', representative: { menuName: '아메리카노', temperature: 'ICE', sizeLabel: null, cupVolumeMl: 720, caffeineMg: 150, caffeineStatus: 'DISCLOSED', sugarG: 230, kcal: 228, sugarDoubtful: true } },
    ],
  });
  expect(html).toContain('<td>150mg</td><td>확인 필요</td><td>228kcal</td>');
  expect(html).toContain('<title>아메리카노 카페인·당류·칼로리 카페별 비교 | 1989v 랭킹</title>');
  expect(html).toContain('<h1>아메리카노 카페별 비교</h1>');
  expect(html).toContain('<td>ICE · 710ml</td><td>199.7mg</td><td>0g</td><td>12.2kcal</td>');
  expect(html).toContain('<td>디카페인</td><td>미공개</td>');
  const nginx = readFileSync(resolve(__dirname, '../../../nginx.conf'), 'utf8');
  expect(nginx).toContain('try_files /prerender/_hosts/$host/cafe/drink/$1.html @cafe_drink_noindex;');
  expect(nginx).toMatch(/location @cafe_drink_noindex \{[^}]*X-Robots-Tag \$private_robots_tag always;/);
});

it('links the frequently compared drinks from the cafe hub', () => {
  const html = renderCafeHtml(shell, [{ drinkName: '카페라떼', brandCount: 13, brands: [] }]);
  expect(html).toContain('<a href="/cafe/drink/%EC%B9%B4%ED%8E%98%EB%9D%BC%EB%96%BC">카페라떼 카페별 비교</a> · 카페 13곳');
});

it('carries the path to each indexable cafe page as structured data and names a detail by its drink', () => {
  const trail = (meta: { jsonLd: { '@type': string; itemListElement: { name: string; item: string }[] }[] }) => meta.jsonLd[0].itemListElement.map(item => [item.name, item.item]);
  expect(trail(cafeMeta())).toEqual([['1989v 랭킹', 'https://rank.1989v.com/'], ['카페 음료 성분 비교', 'https://rank.1989v.com/cafe']]);
  const drink = cafeMeta({ drinkName: '아메리카노', brandCount: 11 });
  expect(drink.jsonLd[0]['@type']).toBe('BreadcrumbList');
  expect(trail(drink).at(-1)).toEqual(['아메리카노 카페별 비교', drink.canonical]);
  expect(cafeMeta({ filtered: true }).jsonLd).toEqual([]);
  expect(cafeMeta({ detail: true, drinkKey: 'k', detailName: '이디야 카페 아메리카노' })).toMatchObject({ title: '이디야 카페 아메리카노 카페인·당류·칼로리 | 1989v 랭킹', noindex: true, jsonLd: [] });
  expect(renderCafeHtml(shell)).toContain('"@type":"BreadcrumbList"');
});

it('links drink comparisons to each other and dates them in the sitemap by the latest checked menu', () => {
  const names = [{ drinkName: '카페라떼', brandCount: 32 }, { drinkName: '아메리카노', brandCount: 29 }, { drinkName: '꿀아메리카노', brandCount: 5 }, { drinkName: '바닐라라떼', brandCount: 23 }];
  expect(cafeRelatedDrinkNames('아메리카노', names)).toEqual(['꿀아메리카노', '카페라떼', '바닐라라떼']);
  expect(cafeRelatedDrinkNames('바닐라라떼', names, 1)).toEqual(['카페라떼']);
  const drink = { drinkName: '아메리카노', brandCount: 29, brands: [
    { brandName: '메가MGC커피', representative: { menuName: '아메리카노', checkedAt: '2026-12-26' } },
    { brandName: '스타벅스', representative: { menuName: '카페 아메리카노', checkedAt: '2026-12-27' } },
  ] };
  const html = renderCafeDrinkHtml(shell, drink, names);
  expect(html).toContain(`<h2>다른 음료 비교</h2><ul><li><a href="/cafe/drink/${encodeURIComponent('꿀아메리카노')}">꿀아메리카노 카페별 비교</a></li>`);
  expect(html).toContain('"@type":"BreadcrumbList"');
  const entries = rankSitemapEntries([], [drink, { drinkName: '카페라떼', brandCount: 32, brands: [] }]);
  expect(entries.find(entry => entry.loc.endsWith('/cafe'))?.lastmod).toBe('2026-12-27');
  expect(entries.find(entry => entry.loc.includes('/cafe/drink/%EC%95%84'))?.lastmod).toBe('2026-12-27');
  expect(entries.find(entry => entry.loc.includes(encodeURIComponent('카페라떼')))?.lastmod).toBeUndefined();
});

it('gives each cafe an indexed drink list with its sources, a trademark notice and links to the other cafes', () => {
  const meta = cafeMeta({ brand: { slug: 'mega', name: '메가MGC커피' } });
  expect(meta.title).toBe('메가MGC커피 음료 칼로리·카페인·당류 | 1989v 랭킹');
  expect(meta.canonical).toBe('https://rank.1989v.com/cafe/brand/mega');
  expect(meta.noindex).toBe(false);
  expect(cafeMeta({ brand: { slug: 'mega', name: '메가MGC커피' }, filtered: true }).noindex).toBe(true);
  expect(cafeMeta({ brand: { slug: 'mega' } }).title).toBe(cafeMeta().title);
  const brands = [
    { brandSlug: 'mega', brandName: '메가MGC커피', checkedAt: '2026-12-26', sourceUrls: ['https://www.mega-mgccoffee.com/menu/?menu_category1=1', 'https://www.mega-mgccoffee.com/menu/?menu_category1=2'], menus: [
      { menuName: '아메리카노', temperature: 'ICE', sizeLabel: null, cupVolumeMl: 710, caffeineMg: 199.7, caffeineStatus: 'DISCLOSED', sugarG: 0, kcal: 12.2 },
      { menuName: '수상한 라떼', temperature: 'HOT', sizeLabel: 'R', cupVolumeMl: null, caffeineMg: null, caffeineStatus: 'UNDISCLOSED', sugarG: 230, kcal: 228, sugarDoubtful: true },
      { menuName: '콜드브루 원액', temperature: null, sizeLabel: null, cupVolumeMl: null, caffeineMg: 937.6, caffeineStatus: 'DISCLOSED', sugarG: 0, kcal: 51, multiServing: true },
    ] },
    { brandSlug: 'starbucks', brandName: '스타벅스', checkedAt: '2026-12-27', sourceUrls: ['https://www.data.go.kr/data/15127578/openapi.do'], menus: [{ menuName: '카페 아메리카노', caffeineStatus: 'DISCLOSED', caffeineMg: 150, sugarG: 0, kcal: 10 }] },
  ];
  const html = renderCafeBrandHtml(shell, brands[0], brands);
  expect(html).toContain('<title>메가MGC커피 음료 칼로리·카페인·당류 | 1989v 랭킹</title>');
  expect(html).toContain('<h1>메가MGC커피 음료 비교</h1>');
  expect(html).toContain('<caption>메가MGC커피 음료 · 메뉴마다 온도·사이즈 한 가지 · 1회 제공량 기준 · 당류 낮은 순</caption>');
  expect(html).toContain('<th scope="row">아메리카노</th><td>ICE · 710ml</td><td>199.7mg</td><td>0g</td><td>12.2kcal</td>');
  expect(html).toContain('<td>미공개</td><td>확인 필요</td><td>228kcal</td>');
  expect(html).toContain('<td>여러 잔 분량</td><td>937.6mg</td>');
  expect(html).toContain('자료 출처: <a href="https://www.mega-mgccoffee.com" rel="nofollow noopener">mega-mgccoffee.com</a> · 확인일 2026-12-26');
  expect(html).toContain('상호와 로고는 각 권리자의 상표이며 브랜드와 제휴하지 않습니다.');
  expect(html).toContain('<h2>다른 브랜드</h2><ul><li><a href="/cafe/brand/starbucks">스타벅스 음료</a></li></ul>');
  expect(html).toContain('"@type":"BreadcrumbList"');
  expect(html).toContain('href="https://rank.1989v.com/cafe/brand/mega"');
  expect(renderCafeHtml(shell, [], brands)).toContain('<h2>브랜드별 음료</h2><ul><li><a href="/cafe/brand/mega">메가MGC커피 음료</a></li><li><a href="/cafe/brand/starbucks">스타벅스 음료</a></li></ul>');
  const entries = rankSitemapEntries([], [], brands);
  expect(entries.filter(entry => entry.loc.includes('/cafe/brand/')).map(entry => [entry.loc, entry.lastmod])).toEqual([
    ['https://rank.1989v.com/cafe/brand/mega', '2026-12-26'], ['https://rank.1989v.com/cafe/brand/starbucks', '2026-12-27'],
  ]);
  const nginx = readFileSync(resolve(__dirname, '../../../nginx.conf'), 'utf8');
  expect(nginx).toMatch(/location ~ \^\/cafe\/brand\/\(\[\^\/\]\+\)\$ \{[^}]*X-Robots-Tag \$cafe_robots_tag always;[^}]*try_files \/prerender\/_hosts\/\$host\/cafe\/brand\/\$1\.html @cafe_drink_noindex;/);
});

it('orders a brand table the way the brand list on screen does', async () => {
  const { compareCafeRows } = await import('../../pages/rank/cafeComparison');
  const row = (drinkKey: string, extra: Record<string, unknown>) => ({ drinkKey, brandSlug: 'mega', brandName: '메가MGC커피', menuName: drinkKey, caffeineStatus: 'DISCLOSED', caffeineMg: 10, kcal: 100, sugarG: 0, ...extra });
  const menus = [
    row('k-sweet', { sugarG: 40 }), row('k-jug', { sugarG: 1, multiServing: true }), row('k-zero-b', { sugarG: 0 }), row('k-unknown', { sugarG: null }),
    row('k-doubt', { sugarG: 2, sugarDoubtful: true }), row('k-zero-a', { sugarG: 0 }), row('k-light', { sugarG: 5.4 }), row('k-ten', { sugarG: 10 }),
  ];
  const screen = [...menus].sort((a, b) => compareCafeRows(a as never, b as never, 'serving', [{ metric: 'sugar', direction: 'asc' }])).map(r => r.drinkKey);
  expect(sortCafeBrandMenus(menus).map((r: { drinkKey: string }) => r.drinkKey)).toEqual(screen);
  expect(screen.slice(0, 4)).toEqual(['k-zero-a', 'k-zero-b', 'k-light', 'k-ten']);
});

