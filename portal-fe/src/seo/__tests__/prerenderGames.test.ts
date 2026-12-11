import { gamePlayGuide, gameSelectionGuide } from '../gameGuide.mjs';
import { gameUrl } from '../copy.mjs';
import { expect, it } from 'vitest';
import { renderDetail, renderHub } from '../../../scripts/prerender-seo.mjs';
import { gameHubHero, gameHubHeroText, gameHubIntro, hubMeta, hreflangAlternates, gameHubGuide } from '../copy.mjs';
const shell = '<html><head><!--seo:start--><title>x</title><!--seo:end--></head><body><div id="root"></div></body></html>';
const game = { slug: 'test', title: '<Test & play>', titleEn: 'Test & play', genre: 'ACTION', tags: [], description: '소개 <script>danger</script> & 설명', descriptionEn: 'Read <intro> & play', playerMode: 'MULTI', supportsMobile: true, estimatedMinutes: 5, ratingCount: 1, ratingAvg: 8 };
it.each(['ko', 'en'])('shares visible guide and language links: %s', (lang) => { const html = renderHub(shell, lang, [game]); const doc = new DOMParser().parseFromString(html, 'text/html'); const guide = gameHubGuide(lang); expect(doc.querySelector('#games-guide-heading')?.textContent).toBe(guide.heading); for (const text of guide.paragraphs) expect(doc.body.textContent).toContain(text); for (const item of guide.genres) expect(doc.querySelector(`section a[href="${item.href}"]`)?.textContent).toBe(item.label); expect(html.indexOf('games-guide-heading')).toBeGreaterThan(html.indexOf('/games/test')); expect(doc.body.textContent).toContain(lang === 'ko' ? game.title : game.titleEn); expect(doc.querySelector('intro')).toBeNull(); });
it('escapes intro and includes only known facts before ratings', () => { const html = renderDetail(shell, 'ko', game, [game]); const doc = new DOMParser().parseFromString(html, 'text/html'); expect(doc.body.textContent).toContain(game.description); expect(doc.body.querySelector('script')).toBeNull(); expect(doc.body.textContent).toContain('2인 이상'); expect(doc.body.textContent).toContain('모바일 지원'); expect(html.indexOf('소개 &lt;script&gt;')).toBeLessThan(html.indexOf('★')); const unknown = renderDetail(shell, 'en', { ...game, playerMode: null, supportsMobile: false, estimatedMinutes: null }, [game]); expect(unknown).not.toContain('<li>Single player</li>'); expect(unknown).not.toContain('<li>Mobile</li>'); });

it.each(['ko', 'en'])('renders verified selection and instructions from shared copy: %s', (lang) => {
  const hub = new DOMParser().parseFromString(renderHub(shell, lang, [game]), 'text/html');
  expect(gameSelectionGuide(lang).groups).toHaveLength(4);
  for (const group of gameSelectionGuide(lang).groups) expect(hub.body.textContent).toContain(group.heading);
  for (const pick of gameSelectionGuide(lang).picks) {
    expect(hub.querySelector(`section a[href="${pick.href}"]`)?.textContent).toBe(pick.title);
    expect(hub.body.textContent).toContain(pick.reason);
    const target = { ...game, slug: pick.slug, entryUrl: `/games/${pick.slug}/index.html` };
    const html = renderDetail(shell, lang, target, [target]);
    const doc = new DOMParser().parseFromString(html, 'text/html');
    for (const item of gamePlayGuide(pick.slug, lang)!) {
      expect(doc.querySelector('.game-play-guide')?.textContent).toContain(item.label);
      expect(doc.querySelector('.game-play-guide')?.textContent).toContain(item.text);
    }
    expect(doc.querySelector('link[rel="canonical"]')?.getAttribute('href')).toBe(gameUrl(lang, `/games/${pick.slug}`));
    expect(html.indexOf('class="game-play-guide"')).toBeGreaterThan(html.indexOf('소개 &lt;script&gt;') >= 0 ? html.indexOf('소개 &lt;script&gt;') : html.indexOf('Read &lt;intro&gt;'));
    expect(html.indexOf('class="game-play-guide"')).toBeLessThan(html.indexOf('★'));
  }
});
it('leaves non-target introductions unchanged', () => {
  expect(gamePlayGuide('test', 'ko')).toBeNull();
  expect(gamePlayGuide('toString', 'ko')).toBeNull();
  expect(renderDetail(shell, 'ko', game, [game])).not.toContain('game-play-guide');
});


it.each(['ko', 'en'])('renders the game home heading and lead the screen shows, with 82-game metadata: %s', (lang) => {
  const games = Array.from({ length: 82 }, (_, i) => ({ ...game, slug: `g${i}` }));
  const doc = new DOMParser().parseFromString(renderHub(shell, lang, games), 'text/html');
  expect(doc.querySelector('.gh-hero-lead')?.textContent).toBe(gameHubHero(lang).lead);
  expect(doc.querySelectorAll('h1')).toHaveLength(1);
  expect(doc.querySelector('h1')?.textContent).toBe(gameHubHeroText(lang));
  // 전체 목록(/games)은 목록 화면의 제목과 소개를 쓴다
  const list = new DOMParser().parseFromString(renderHub(shell, lang, games, 'list'), 'text/html');
  expect(list.querySelector('h1')?.textContent).toBe(hubMeta(lang, 82).heading);
  expect(list.querySelector('.games-subtitle')?.textContent).toBe(gameHubIntro(lang));
  expect(doc.querySelector('meta[name="description"]')?.getAttribute('content')).toBe(hubMeta(lang, 82).description);
  expect(hubMeta(lang, 82).description).toContain('1989v 게임');
  expect(hubMeta(lang, 82).description).toContain(lang === 'en' ? '82 free' : '82종');
  for (const alt of hreflangAlternates('')) {
    expect(doc.querySelector(`link[hreflang="${alt.hreflang}"]`)?.getAttribute('href')).toBe(alt.href);
  }
});

it.each(['ko','en'])('bootstraps a newly uploaded title from metadata while the API catalog is still old: %s', async (lang) => {
 const { fetchCatalog } = await import('../../../scripts/prerender-seo.mjs');
 const descriptor = { slug:'future-upload', title:'새 게임',titleEn:'Future Upload', description:'반사판을 움직여 골을 넣으세요.',descriptionEn:'Move the reflector and score a goal.',
  entryUrl:'/games/future-upload/index.html',thumbnailUrl:'/games/future-upload/cover.png',genre:'VERSUS',tags:['physics','multiplayer'],status:'BETA',supportsMobile:true,orientation:'BOTH',loadType:'IFRAME' };
 const merged = await fetchCatalog({
  api: async (path: string) => path.startsWith('/api/v1/games?') ? { content:[game] } : game,
  publications: { publicGames:[descriptor], directOnly:[] },
  firstPublications:[descriptor.slug],
 });
 expect(merged.map(item=>item.slug)).toEqual(['future-upload','test']);
 const doc = new DOMParser().parseFromString(renderDetail(shell,lang,merged[0],merged),'text/html');
 expect(doc.querySelector('h1')?.textContent).toContain(lang==='en' ? descriptor.titleEn : descriptor.title);
 expect(doc.body.textContent).toContain(lang==='en' ? descriptor.descriptionEn : descriptor.description);
 expect(doc.querySelector('link[rel="canonical"]')?.getAttribute('href')).toBe(gameUrl(lang,'/games/future-upload'));
 expect(doc.querySelector('meta[property="og:image"]')?.getAttribute('content')).toContain(descriptor.thumbnailUrl);
 expect(gamePlayGuide('future-upload',lang)).toBeNull();
 const listing = new DOMParser().parseFromString(renderHub(shell,lang,merged),'text/html');
 expect(listing.querySelector(`a[href="${lang==='en'?'/en':''}/games/future-upload"]`)).toBeTruthy();
});

it('paginates capped API catalogs and never restores a pre-existing absent manifest', async () => {
 const { fetchCatalog } = await import('../../../scripts/prerender-seo.mjs');
 const existing={...game,slug:'existing',description:'Current API copy',status:'PUBLISHED'};
 const declared={...existing,description:'Stale manifest copy',entryUrl:'/games/existing/index.html',thumbnailUrl:'/games/existing/cover.png',loadType:'IFRAME',orientation:'BOTH'};
 const missing={...declared,slug:'suspended'};
 const calls:string[]=[];
 const api=async (path:string) => {
  calls.push(path);
  if(path.includes('page=0')) return {content:[existing],totalPages:2};
  if(path.includes('page=1')) return {content:[{...existing,slug:'second'}],totalPages:2};
  return path.endsWith('/second') ? {...existing,slug:'second'} : existing;
 };
 const result=await fetchCatalog({api,publications:{publicGames:[declared,missing],directOnly:[]},firstPublications:[]});
 expect(result.map(item=>item.slug)).toEqual(['existing','second']);
 expect(result[0].description).toBe('Current API copy');
 expect(calls.some(path=>path.includes('page=1'))).toBe(true);
 const local=await fetchCatalog({api:async()=>({content:[],totalPages:1}),publications:{publicGames:[missing],directOnly:[]},firstPublications:[]});
 expect(local).toEqual([]);
});
