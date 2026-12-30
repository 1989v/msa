import SeasonDiscovery from '../SeasonDiscovery';
import { useEffect, useMemo, useRef } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { regionLabel } from '../tour3d/regionLabel';
import { searchSites, siteTitle, prefix } from './catalogue';
import { loadNational, nationalKey, normalizeTravel, plainNational, type NationalIndex, type NationalLang } from './national';
const categories = [
  ['sights', '観光・文化', '景点与文化', ['76','78','75']],
  ['guides', '3Dガイド', '3D导览', []],
  ['food', 'グルメ', '美食', ['82']], ['shopping', 'ショッピング', '购物', ['79']],
  ['events', 'イベント', '活动', ['85']], ['stays', '宿泊', '住宿', ['80']], ['all', 'すべて', '全部', []],
] as const;
const regions = ['12','11','26','27','28','30','31','36','41','51','43','44','52','47','48','50'];
export default function NationalSearch({lang, region}: {lang: NationalLang; region: string}) {
  const ja = lang === 'ja'; const base = prefix(lang); const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const query = params.get('q') ?? ''; const category = params.get('category') ?? 'sights';
  const requestedPage = Math.max(0, Math.min(100000, Math.floor(Number(params.get('page')) || 0)));
  const normalizedQuery = normalizeTravel(query);
  const activeRegion = region === '29' || region === '46' ? '12' : region === '42' ? '51' : region === '45' ? '52' : region;
  const selected = categories.find(item => item[0] === category) ?? categories[0];
  const catalogue = useQuery({queryKey: nationalKey(lang), queryFn: ({signal}) => loadNational<NationalIndex>(lang,'index',signal), staleTime: 3600000, retry: 1});
  const update = (key: string, value: string) => { const next = new URLSearchParams(params); if (value) next.set(key,value); else next.delete(key); next.delete('limit'); next.delete('page'); if (key === 'region') navigate(`${base}?${next}`); else setParams(next); };
  const curated = selected[0] === 'sights' || selected[0] === 'all' || selected[0] === 'guides' ? (activeRegion === '12' ? [...searchSites(query,'29'),...searchSites(query,'46')] : activeRegion === '51' ? [...searchSites(query,'42'),...searchSites(query,'51')] : activeRegion === '52' ? [...searchSites(query,'45'),...searchSites(query,'52')] : searchSites(query,region)) : [];
  const normalizedItems = useMemo(() => catalogue.data?.items.map(place => ({place,text:normalizeTravel(`${place.title} ${place.address}`)})) ?? [],[catalogue.data]);
  const matched = normalizedItems.filter(({place,text}) => (!activeRegion || place.region === activeRegion || (activeRegion === '42' && place.region === '51') || (activeRegion === '45' && place.region === '52')) && (!selected[3].length || (selected[3] as readonly string[]).includes(place.type)) && text.includes(normalizedQuery)).map(({place})=>place);
  const curatedIds = new Set(curated.map(site => site.id));
  const fullOfficialBySite = useMemo(()=>new Map(catalogue.data?.items.filter(place=>place.siteId).map(place=>[place.siteId,place]) ?? []),[catalogue.data]);
  const official = selected[0] === 'guides' ? [] : matched.filter(place => !place.siteId || !curatedIds.has(place.siteId));
  const count = curated.length + official.length;
  const curatedEntries = curated.map(site=>({site,place:undefined}));
  const officialEntries = official.map(place=>({place,site:undefined}));
  const ordered: (typeof curatedEntries[number] | typeof officialEntries[number])[] = [];
  let c=0, o=0;
  while(c<curatedEntries.length || o<officialEntries.length) {
    if(c>=curatedEntries.length) {ordered.push(...officialEntries.slice(o));break;}
    if(o>=officialEntries.length) {ordered.push(...curatedEntries.slice(c));break;}
    ordered.push(...curatedEntries.slice(c,c+6),...officialEntries.slice(o,o+6));c+=6;o+=6;
  }
  const page = Math.min(requestedPage, Math.max(0,Math.ceil(count/12)-1));
  const shown = ordered.slice(page*12,page*12+12);
  const resultsRef = useRef<HTMLDivElement>(null);
  const focusPage = useRef(false);
  useEffect(()=>{if(focusPage.current){focusPage.current=false;resultsRef.current?.focus({preventScroll:true});resultsRef.current?.scrollIntoView?.({block:'start'});}},[page]);
  const movePage = (value:number) => {focusPage.current=true;const next = new URLSearchParams(params);next.delete('limit');next.set('page',String(value));setParams(next);};
  const labelRegion = (code:string) => {if(code === '12') return ja ? '光州・全羅南道' : '光州与全罗南道';const value = regionLabel(code,lang); return value === code || /^\d*$/.test(value) ? (ja ? '韓国' : '韩国') : value;};
  return <section aria-label={ja ? '韓国全国の観光情報' : '韩国全国旅游信息'}>
    <form className="travel-search" onSubmit={event => {event.preventDefault(); update('q',String(new FormData(event.currentTarget).get('q') ?? '').trim());}}>
      <div className="travel-query-field"><label htmlFor="travel-query">{ja ? '行きたい場所を探す' : '查找目的地'}</label><div><input id="travel-query" name="q" type="search" defaultValue={query} key={query} placeholder={ja ? 'スポット名・住所' : '景点名称、地址'} /><button type="submit">{ja ? '検索' : '搜索'}</button></div></div>
      <div><label htmlFor="travel-region">{ja ? '地域' : '地区'}</label><select id="travel-region" value={activeRegion} onChange={event => update('region',event.target.value)}><option value="">{ja ? '韓国全域' : '韩国全境'}</option>{regions.map(code => <option key={code} value={code}>{code === '12' ? (ja ? '光州・全羅南道' : '光州与全罗南道') : regionLabel(code,lang)}</option>)}</select></div>
    </form>
    <SeasonDiscovery lang={lang} region={activeRegion} />
    <div className="travel-categories" role="group" aria-label={ja ? 'カテゴリー' : '分类'}>{categories.map(item => <button key={item[0]} type="button" aria-pressed={selected[0] === item[0]} onClick={() => update('category',item[0])}>{item[ja ? 1 : 2]}</button>)}</div>
    {catalogue.isPending && <p role="status">{ja ? '全国の観光情報を読み込み中…' : '正在加载全国旅游信息…'}</p>}
    {catalogue.isError && <p role="alert">{ja ? '全国の観光情報を読み込めませんでした。' : '无法加载全国旅游信息。'} <button onClick={() => void catalogue.refetch()}>{ja ? '再試行' : '重试'}</button></p>}
    <p role="status">{catalogue.data ? (ja ? `${count.toLocaleString('ja')}件` : `${count.toLocaleString('zh-CN')}个结果`) : ja ? '3Dガイドのあるスポット' : '提供3D导览的景点'}</p>
    {catalogue.data && count === 0 && <p>{ja ? '該当する場所がありません。名前や地域、カテゴリーを変えてお試しください。' : '未找到匹配地点，请尝试其他名称、地区或分类。'}</p>}
    <div className="travel-results" ref={resultsRef} tabIndex={-1} aria-label={ja ? '検索結果' : '搜索结果'}>{shown.map(({site,place})=>site ? <article key={site.id}><span className="travel-result-tag">3D</span><p>{labelRegion(site.sidoCode)}</p><h2><Link to={`${base}/attractions/${site.id}${params.size ? `?${params}` : ''}`}>{siteTitle(site,lang)}</Link></h2><p lang="ko">{site.title}</p>{fullOfficialBySite.get(site.id) && <Link to={`${base}/attractions/kto-${fullOfficialBySite.get(site.id)!.id}?${params}`}>{ja ? '公式の観光情報' : '官方旅游信息'}</Link>}</article> : place && <article key={`kto-${place.id}`}><p>{labelRegion(place.region)}</p><h2><Link to={`${base}/attractions/kto-${place.id}?${params}`}>{plainNational(place.title)}</Link></h2><p>{place.address}</p></article>)}</div>
    {count > 12 && <nav className="travel-pagination" aria-label={ja ? '検索結果のページ' : '搜索结果分页'}>{page > 0 && <button onClick={()=>movePage(page-1)}>{ja ? '前へ' : '上一页'}</button>}<span>{page+1} / {Math.ceil(count/12)}</span>{(page+1)*12 < count && <button onClick={()=>movePage(page+1)}>{ja ? '次へ' : '下一页'}</button>}</nav>}
    <p className="travel-provenance">{ja ? '観光情報：韓国観光公社' : '旅游信息：韩国旅游发展局'}{catalogue.data?.asOf && ` · ${catalogue.data.asOf}`}</p>
    <details className="travel-english-alternative"><summary>{ja ? '英語でも探す' : '使用英语查找'}</summary><Link to="/en/place">{ja ? '英語の観光カタログへ' : '前往英语旅游目录'}</Link></details>
  </section>;
}
