import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import NationalSearch from './NationalSearch';
import NationalDetail from './NationalDetail';
import { nationalImage, validCoordinates } from './national';
const index = { asOf:'2026-12-30', items:[{id:'912345',title:'全国博物館',type:'78',region:'26',address:'釜山文化路',detail:true},{id:'812345',title:'市場店',type:'79',region:'26',address:'釜山'},{id:'712345',title:'南道文化館',type:'78',region:'12',address:'南道'}] };
function mount(detail = false, initial = '/ja') { const client = new QueryClient({defaultOptions:{queries:{retry:false,retryDelay:0,gcTime:0}}}); return render(<QueryClientProvider client={client}><MemoryRouter initialEntries={[initial]}>{detail ? <NationalDetail lang="ja" id="912345" /> : <NationalSearch lang="ja" region="" />}</MemoryRouter></QueryClientProvider>); }
afterEach(() => {cleanup(); vi.unstubAllGlobals();});
it('searches native nationwide culture and makes shopping an explicit choice', async () => {
  const fetch = vi.fn().mockResolvedValue({ok:true,json:async()=>index}); vi.stubGlobal('fetch',fetch); mount();
  expect(await screen.findByRole('link',{name:'全国博物館'})).toHaveAttribute('href','/ja/attractions/kto-912345');
  expect(screen.queryByRole('link',{name:'市場店'})).toBeNull();
  fireEvent.change(screen.getByRole('searchbox'),{target:{value:'全国博物館'}}); fireEvent.click(screen.getByRole('button',{name:'検索'}));
  expect(await screen.findByRole('link',{name:'全国博物館'})).toHaveAttribute('href',expect.stringContaining('q='));
  fireEvent.change(screen.getByRole('searchbox'),{target:{value:''}}); fireEvent.click(screen.getByRole('button',{name:'検索'}));
  fireEvent.click(screen.getByRole('button',{name:'ショッピング'}));
  expect(await screen.findByRole('link',{name:'市場店'})).toBeInTheDocument();
  expect(screen.queryByRole('link',{name:'全国博物館'})).toBeNull();
  expect(fetch).toHaveBeenCalledTimes(1);
});
it('shows request failure and allows a retry', async () => {
  const fetch = vi.fn().mockRejectedValue(new Error('offline')); vi.stubGlobal('fetch',fetch); mount();
  expect(await screen.findByRole('alert')).toHaveTextContent('読み込めませんでした');
  fetch.mockResolvedValue({ok:true,json:async()=>index}); fireEvent.click(screen.getByRole('button',{name:'再試行'}));
  expect(await screen.findByRole('link',{name:'全国博物館'})).toBeInTheDocument();
});
it('renders native details as plain text with missing fields and no invented route', async () => {
  vi.stubGlobal('fetch',vi.fn().mockImplementation((url:string)=>Promise.resolve({ok:true,json:async()=>url.includes('/details/') ? {id:'912345',overview:'<script>bad()</script><p>文化紹介</p>',hours:'09:00–18:00',image:'https://evil.example/a.jpg'} : index}))); mount(true,'/ja/attractions/kto-912345?q=test');
  expect(await screen.findByRole('heading',{name:'全国博物館'})).toBeInTheDocument();
  expect(await screen.findByText('09:00–18:00')).toBeInTheDocument();
  expect(screen.queryByText('情報はありません')).toBeNull();
  expect(screen.getByRole('heading',{name:'全国博物館',level:1})).toBeInTheDocument();
  expect(screen.queryByRole('link',{name:/地図・経路/})).toBeNull();
  expect(screen.queryByRole('img')).toBeNull();
  expect(screen.getByRole('link',{name:/検索に戻る/})).toHaveAttribute('href','/ja?q=test');
});
it('rejects unsafe photo hosts and invalid coordinates',()=>{
  expect(nationalImage('https://visitkorea.or.kr.evil.example/a.jpg')).toBeUndefined();
  expect(nationalImage('http://tong.visitkorea.or.kr/a.jpg')).toBeUndefined();
  expect(validCoordinates({...index.items[0],lat:NaN,lon:127})).toBe(false);
});

it('offers merged Gwangju and Jeonnam region used by official records', async () => {
  vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:true,json:async()=>index})); mount();
  expect(await screen.findByRole('link',{name:'南道文化館'})).toBeInTheDocument();
  expect(screen.getByRole('option',{name:'光州・全羅南道'})).toHaveValue('12');
  expect(screen.queryByRole('option',{name:'光州'})).toBeNull();
  expect(screen.queryByRole('option',{name:'全羅南道'})).toBeNull();
});

it('bounds result rendering regardless of legacy limit and pages through national results', async () => {
  vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:true,json:async()=>({asOf:'2026-12-30',items:Array.from({length:40},(_,i)=>({id:String(i),title:`全国${i}`,type:'79',region:'unknown',address:'住所'}))})}));
  mount(false,'/ja?category=shopping&limit=100000');
  expect(await screen.findByRole('link',{name:'全国0'})).toBeInTheDocument();
  expect(screen.getAllByRole('article')).toHaveLength(12);
  expect(screen.queryByText('unknown')).toBeNull();
  fireEvent.click(screen.getByRole('button',{name:'次へ'}));
  expect(screen.getByRole('link',{name:'全国12'})).toBeInTheDocument();
  expect(screen.queryByRole('link',{name:'全国0'})).toBeNull();
  fireEvent.click(screen.getByRole('button',{name:'前へ'}));
  expect(screen.getByRole('link',{name:'全国0'})).toBeInTheDocument();
});
it('omits absent visit facts and empty lists for listing-only details',async()=>{
  vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:true,json:async()=>({...index,items:[{...index.items[0],detail:false}]})}));
  const {container} = mount(true);
  expect(await screen.findByRole('heading',{name:'全国博物館',level:1})).toBeInTheDocument();
  expect(container.querySelector('dl')).toBeNull();
  expect(container.querySelector('ul')).toBeNull();
});

it('shows official visiting fields as text and collapses activity descriptions',async()=>{
  vi.stubGlobal('fetch',vi.fn().mockImplementation((url:string)=>Promise.resolve({ok:true,json:async()=>url.includes('/details/') ? {id:'912345',phone:'案内所 +82-2-1234',age:'6歳以上',duration:'約90分',parkingFee:'30分 1,000ウォン',experience:'<b>陶芸体験</b><br>予約案内'} : index})));
  const {container}=mount(true);
  expect(await screen.findByText('案内所 +82-2-1234')).toBeInTheDocument();
  expect(screen.getByText('お問い合わせ')).toBeInTheDocument();
  expect(screen.getByText('6歳以上')).toBeInTheDocument();
  expect(screen.getByText('約90分')).toBeInTheDocument();
  expect(screen.getByText('30分 1,000ウォン')).toBeInTheDocument();
  const activity=screen.getByText('体験プログラムを見る').closest('details')!;
  expect(activity.open).toBe(false);
  fireEvent.click(screen.getByText('体験プログラムを見る'));
  expect(activity).toHaveTextContent('陶芸体験');
  expect(container.querySelector('a[href^="tel:"]')).toBeNull();
  expect(activity.querySelector('b')).toBeNull();
});
it('interleaves reviewed guides on page two without repeats and focuses results for page actions',async()=>{
  vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:true,json:async()=>({asOf:'2026-12-30',items:Array.from({length:40},(_,i)=>({id:String(i),title:`公開${i}`,type:'76',region:'11',address:'住所'}))})}));
  const {container}=mount();
  await screen.findByRole('link',{name:'公開0'});
  const first=[...container.querySelectorAll('.travel-results h2 a')].map(a=>a.getAttribute('href')?.split('?')[0]);
  expect(container.querySelectorAll('.travel-result-tag')).toHaveLength(6);
  fireEvent.click(screen.getByRole('button',{name:'次へ'}));
  expect(container.querySelectorAll('.travel-result-tag')).toHaveLength(6);
  const second=[...container.querySelectorAll('.travel-results h2 a')].map(a=>a.getAttribute('href')?.split('?')[0]);
  expect(second.some(href=>first.includes(href))).toBe(false);
  expect(container.querySelector('.travel-results')).toHaveFocus();
  fireEvent.click(screen.getByRole('button',{name:'3Dガイド'}));
  expect(container.querySelectorAll('.travel-result-tag')).toHaveLength(12);
});
it('keeps verified Gyeongbokgung identity in the main language switcher',async()=>{
  vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:true,json:async()=>({asOf:'2026-12-30',items:[{id:'912345',title:'景福宮',type:'76',region:'11',address:'서울',siteId:'gyeongbokgung',otherId:'331238'}]})}));
  mount(true,'/ja/attractions/kto-912345');
  await screen.findByRole('heading',{name:'景福宮',level:1});
  expect(screen.getByRole('link',{name:'简体中文',hidden:true})).toHaveAttribute('href','/zh-cn/attractions/kto-331238');
  expect(screen.getByRole('link',{name:'한국어',hidden:true}).getAttribute('href')).toMatch(/^\/attractions\/\d+$/);
});
it('offers verified official detail for a localized guide query even when source text differs',async()=>{
  vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:true,json:async()=>({asOf:'2026-12-30',items:[{id:'281736',title:'Royal Palace',type:'76',region:'11',address:'Seoul',siteId:'gyeongbokgung'}]})}));
  mount(false,'/ja?q=%E6%99%AF%E7%A6%8F%E5%AE%AE');
  expect(await screen.findByRole('link',{name:'公式の観光情報'})).toHaveAttribute('href',expect.stringContaining('/ja/attractions/kto-281736?'));
});
