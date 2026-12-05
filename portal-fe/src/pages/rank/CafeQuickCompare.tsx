import { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeDrinks, fetchCafeDrinkNames, fetchCafeShortcuts } from '../../api/rankingApi';
import type { CafeDrink, CafeFilters } from '../../api/rankingApi';
import CafeNearby from './CafeNearby';
import CafeCompactRows from './CafeCompactRows';
import CafeNearbyToggle from './CafeNearbyToggle';
import { readNearbyOptIn, saveNearbyOptIn } from './cafeNearbyPreferences';
import { readCafeFilters, writeCafeFilters } from './cafeUrl';
import { compareCafeRows, cafePriorities, loadCafeCatalogue } from './cafeComparison';
import CafePopover from './CafePopover';
import CafeSortControls from './CafeSortControls';
import CafeHomeCuration from './CafeHomeCuration';
import { cafeShortcutFallback, resolveCafeShortcut, countCommittedCafeShortcut, millisecondsUntilNextCafeDay } from './cafeShortcuts';
import { cafeResultPositions } from './cafeComparison';


// Private coordinates never enter URLs, persistent storage, or this detail-return state.
let detailReturn: { context: string; choices: Record<string, string> } | undefined;

/** One URL-backed catalogue search; nearby replaces only the result presentation. */
export default function CafeQuickCompare({ nearbyEnabled, onNearbyOpen }: { nearbyEnabled: boolean; onNearbyOpen?: () => void }) {
  const [params, setParams] = useSearchParams();
  const location = useLocation();
  const identity = location.pathname + location.search;
  const filters = useMemo(() => readCafeFilters(params), [params]);
  const [scope, setScope] = useState(readNearbyOptIn);
  const [requestedLocation, setRequestedLocation] = useState(false);
  const [text, setText] = useState(filters.q ?? '');
  const [nameQuery, setNameQuery] = useState(filters.q ?? '');
  const composing = useRef(false);
  const typingHistory = useRef({editing:false,pushed:false});
  const resultsRef=useRef<HTMLElement>(null);
  const scrollSelection=useRef<string|null>(null);
  const [ime, setIme] = useState(false);
  const context = JSON.stringify({ ...filters, page: 0, sort: undefined, priorities: undefined, nearbySort: undefined, basis: undefined, direction: undefined });
  const [choiceState, setChoices] = useState(() => detailReturn?.context === context ? detailReturn : { context, choices: {} as Record<string, string> });
  const choices = useMemo(() => choiceState.context === context ? choiceState.choices : {}, [choiceState, context]);
  const update = (patch: Partial<CafeFilters>, replace = false) => setParams(writeCafeFilters({ ...filters, ...patch, page: 0 }), { replace });
  const latest = useRef({ filters, setParams }); latest.current = { filters, setParams };
  // URL changes from chips/back navigation restore the input. Ordinary typing stays uninterrupted.
  useEffect(() => { setText(filters.q ?? ''); }, [filters.q]);
  useEffect(() => {
    if (ime) return;
    const timer = setTimeout(() => {
      const q = text.trim(); setNameQuery(q);
      if (q !== (latest.current.filters.q ?? '')) latest.current.setParams(writeCafeFilters({ ...latest.current.filters, q: q || undefined, drinkName: undefined, page: 0 }), { replace: typingHistory.current.pushed });
      if (q !== (latest.current.filters.q ?? '')) typingHistory.current.pushed = true;
    }, 250);
    return () => clearTimeout(timer);
  }, [text, ime]);
  const shortcuts = useQuery({ queryKey:['cafe','shortcuts'], queryFn:fetchCafeShortcuts, staleTime:60000, retry:false, refetchInterval:()=>millisecondsUntilNextCafeDay() });
  const shortcutEntries = shortcuts.data?.entries ?? cafeShortcutFallback;
  const [commit, setCommit] = useState<{query:string;action:'SEARCH'|'SHORTCUT'} | null>(null);
  const names = useQuery({ queryKey: ['cafe', 'names', nameQuery], queryFn: () => fetchCafeDrinkNames(nameQuery), staleTime: 300000, enabled: !ime });
  const hasCriteria = !!(filters.q || filters.group || filters.brand?.length || filters.temperature || filters.caffeine || filters.caffeineStatus?.length || filters.maxSugar !== undefined || filters.maxCaffeine !== undefined || filters.maxKcal !== undefined || filters.sizeLabel);
  // Complete brand groups are needed before applying local serving choices and global sorting/paging.
  const catalogueFilters = useMemo(() => {
    const request = { ...filters, page: 0, size: 200, grouped: true };
    delete request.priorities;
    delete request.nearbySort;
    return request;
  }, [filters]);
  const catalogue = useQuery({ queryKey: ['cafe', 'canonical-search', catalogueFilters], queryFn: () => loadCafeCatalogue(catalogueFilters, fetchCafeDrinks), enabled: hasCriteria, staleTime: 300000 });
  const candidates = useMemo(() => catalogue.data?.brandGroups?.map(brand => ({ brandSlug: brand.brandSlug, brandName: brand.brandName, variants: brand.menus.flatMap(menu => menu.variants), menus: brand.menus, representative: brand.menus[0]?.representative })).filter((brand): brand is typeof brand & { representative: CafeDrink } => !!brand.representative)
    ?? catalogue.data?.content.map(drink => ({ brandSlug: drink.brandSlug, brandName: drink.brandName, variants: [drink], menus: [{ representative: drink, variants: [drink] }], representative: drink })) ?? [], [catalogue.data]);
  const selection = useMemo(() => Object.fromEntries(candidates.map(brand => [brand.brandSlug, (brand.variants.find(drink => drink.drinkKey === choices[brand.brandSlug]) ?? brand.representative).drinkKey])), [candidates, choices]);
  const sort = filters.sort === 'sugarPer100ml' ? 'sugar' : filters.sort ?? 'sugar';
  const basis = filters.basis ?? 'serving';
  const priorities = useMemo(() => cafePriorities(filters), [filters]);
  const allRows = useMemo(() => {
    const rows = candidates.map(brand => brand.variants.find(drink => drink.drinkKey === selection[brand.brandSlug]) ?? brand.representative);
    const matchOrder = { EXACT: 0, SIMILAR: 1, RELATED: 2 };
    const relevanceFirst = !filters.sort && !filters.priorities?.length;
    return rows.sort((a, b) => {
      const tier = relevanceFirst ? (a.matchType ? matchOrder[a.matchType] : 3) - (b.matchType ? matchOrder[b.matchType] : 3) : 0;
      return tier || compareCafeRows(a, b, basis, priorities);
    });
  }, [candidates, selection, basis, priorities, filters.sort, filters.priorities]);
  const page = filters.page ?? 0;
  const size = filters.size ?? 20;
  const pageRows = allRows.slice(page * size, (page + 1) * size);
  const nearbyFilters = useMemo(() => ({ ...filters, page: 0 }), [filters]);
  useEffect(() => {
    if (!catalogue.isSuccess || scope) return;
    const saved = cafeResultPositions.get(identity); if (!saved) return;
    const frame = requestAnimationFrame(() => { document.getElementById(saved.focus)?.focus({ preventScroll: true }); window.scrollTo(0, saved.scroll); });
    return () => cancelAnimationFrame(frame);
  }, [catalogue.isSuccess, scope, identity]);
  useEffect(() => {
    if (!commit || commit.query !== filters.q || !catalogue.isSuccess || !catalogue.data.content.length) return;
    const term = resolveCafeShortcut(commit.query, shortcutEntries);
    if (term) countCommittedCafeShortcut(term,commit.action);
    setCommit(null);
  },[commit,filters.q,catalogue.isSuccess,catalogue.data,shortcutEntries]);
  const clear = () => { scrollSelection.current=null;setText('');setNameQuery('');setCommit(null);setParams(new URLSearchParams()); };
  useEffect(()=>{if(scrollSelection.current===null||scrollSelection.current!==(filters.q??'')||(!catalogue.isSuccess&&!catalogue.isError))return;const frame=requestAnimationFrame(()=>{scrollSelection.current=null;resultsRef.current?.scrollIntoView?.({block:'start',behavior:'auto'});resultsRef.current?.focus({preventScroll:true});});return()=>cancelAnimationFrame(frame);},[commit,filters,catalogue.isSuccess,catalogue.isError]);
  const choose = (q: string, action:'SEARCH'|'SHORTCUT'='SHORTCUT') => { scrollSelection.current=q;setCommit({query:q,action}); setText(q); setNameQuery(q); update({ q, drinkName:undefined }); };
  const chooseScope = (checked: boolean) => {
    setScope(checked);
    saveNearbyOptIn(checked);
    if (!checked) {
      const next = filters.priorities?.filter(value => !value.startsWith('distance:'));
      const [metric, direction] = next?.[0]?.split(':') ?? [];
      update({ nearbySort: undefined, priorities: next, ...(metric ? { sort: metric as CafeFilters['sort'], direction: direction as 'asc' | 'desc' } : {}) });
    } else {
      setRequestedLocation(true);
      onNearbyOpen?.();
    }
  };
  const remember = () => { detailReturn = { context, choices }; };
  const chips = text.trim() ? (names.data ?? []).slice(0,3) : [];
  return <section className="cafe-quick-compare" aria-label="음료 검색">
    <div className="cafe-search-scope">
      <form role="search" className="cafe-search cafe-search--inline-scope" onSubmit={event => { event.preventDefault(); if (!composing.current) choose(text.trim(),'SEARCH'); }}>
        <CafeNearbyToggle checked={scope} onChange={chooseScope} />
        <label className="cafe-sr-only" htmlFor="cafe-canonical-search">메뉴 검색</label><input id="cafe-canonical-search" type="search" value={text} placeholder="음료 검색 · 말차, 녹차, 라떼…" onFocus={()=>{typingHistory.current={editing:true,pushed:false};}} onBlur={()=>{typingHistory.current.editing=false;}} onChange={event => { if(!typingHistory.current.editing){typingHistory.current={editing:true,pushed:false};} if(!event.target.value)clear();else setText(event.target.value); }} onCompositionStart={() => { composing.current = true; setIme(true); }} onCompositionEnd={() => { composing.current = false; setIme(false); }} onKeyDown={event => { if (event.key === 'Enter' && (event.nativeEvent.isComposing || composing.current)) event.preventDefault(); }} />{text||hasCriteria?<button type="button" aria-label="검색과 조건 지우기" onClick={clear}>×</button>:<button type="submit">검색</button>}
      </form>
    </div>
    {scope && <p className="cafe-note">{scope ? '가까운 카페를 지도에서 비교해 보세요. 기본 반경은 500m이며 위치는 저장하지 않습니다.' : '내 주변을 켜면 500m 안의 카페와 지도에서 비교할 수 있어요.'}</p>}
    {!text.trim() && <><p className="cafe-shortcut-caption">{shortcuts.data?.source==='SHARED_DAILY'?`전날 검색·메뉴 선택 순 · ${shortcuts.data.asOf} KST · 미집계 메뉴는 추천순`:'추천 바로가기 · 전날 이용 집계 준비 중'}</p>
    <nav className="cafe-shortcut-rail" aria-label="빠른 메뉴">{shortcutEntries.map(term=><button key={term.key} aria-pressed={filters.q===term.query} onClick={()=>choose(term.query)}>{term.label}</button>)}</nav></>}
    {!!chips.length && <nav className="cafe-quick-chips" aria-label="음료명 자동완성">{chips.map(name=><button key={name.drinkName} onClick={()=>{setCommit({query:text.trim(),action:'SEARCH'});update({q:text.trim(),drinkName:name.drinkName});}}>{name.drinkName}{name.matchType && <small> · {name.matchType==='EXACT'?'정확히 일치':name.matchType==='SIMILAR'?'유사':'연관'}</small>}</button>)}</nav>}
    {filters.q && <div className="cafe-match-controls" role="group" aria-label="검색 일치 범위">{([{value:'all',label:'전체 (정확+유사)'},{value:'exact',label:'정확히 일치'},{value:'similar',label:'유사'},{value:'related',label:'연관'}] as const).map(option=><button key={option.value} aria-pressed={(filters.match??'all')===option.value} onClick={()=>update({match:option.value,includeRelated:option.value==='related'})}>{option.label}</button>)}</div>}
    {filters.match==='related' && <p className="cafe-note">연관 메뉴를 별도로 보고 있습니다. 정확·유사 메뉴와 함께 합산하지 않습니다.</p>}
    {names.isError && <p role="alert">메뉴를 불러오지 못했습니다. <button onClick={()=>void names.refetch()}>다시 시도</button></p>}
    {!hasCriteria && !scope && <CafeHomeCuration entries={shortcutEntries} observed={shortcuts.data?.source==='SHARED_DAILY'} choose={choose} filter={patch=>update(patch)} />}
    <details className="cafe-home-filters" open={hasCriteria || scope}><summary>조건으로 음료 찾기</summary><div className="cafe-essential-controls" aria-label="음료 비교 조건">
      <label>온도<select aria-label="온도" value={filters.temperature??''} onChange={event=>update({temperature:event.target.value||undefined})}><option value="">전체 온도</option><option value="ICE">아이스</option><option value="HOT">따뜻하게</option></select></label>
      <label>카페인<select aria-label="카페인 조건" value={filters.caffeine??''} onChange={event=>update({caffeine:event.target.value as CafeFilters['caffeine']||undefined,caffeineStatus:[],category:undefined})}><option value="">전체 카페인</option><option value="positive">카페인 있음</option><option value="zero">공식 0mg</option><option value="decaf">디카페인</option></select></label>
      <CafeSortControls filters={filters} nearby={scope} onChange={update} />
      <div className="cafe-basis" role="group" aria-label="영양정보 기준">{(['serving','100ml'] as const).map(value=><button key={value} aria-pressed={basis===value} onClick={()=>update({basis:value})}>{value==='serving'?'1회 제공량':'100ml'}</button>)}</div>
      <details className="cafe-advanced"><summary>상세 조건</summary><div className="cafe-advanced-controls"><CafePopover label={filters.sizeLabel??'사이즈'}>{close=><>{['',...(catalogue.data?.sizeLabels??[])].map(value=><button key={value} aria-pressed={(filters.sizeLabel??'')===value} onClick={()=>{update({sizeLabel:value||undefined});close();}}>{value||'전체 사이즈'}</button>)}</>}</CafePopover>
      <CafePopover label="브랜드">{()=> <div className="cafe-quick-chips" role="group" aria-label="브랜드 보기"><button aria-pressed={!filters.brand?.length} onClick={()=>update({brand:[]})}>전체 브랜드</button>{catalogue.data?.brandCounts?.map(item=><button key={item.brandSlug} aria-pressed={filters.brand?.includes(item.brandSlug)} onClick={()=>update({brand:filters.brand?.includes(item.brandSlug)?filters.brand.filter(slug=>slug!==item.brandSlug):[...(filters.brand??[]),item.brandSlug]})}>{item.brandName}</button>)}</div>}</CafePopover>
      <Link className="cafe-more-filters" to={`/cafe/filter?${writeCafeFilters(filters)}`}>영양 수치 조건</Link><button type="button" onClick={()=>update({brand:[],sizeLabel:undefined,maxSugar:undefined,maxCaffeine:undefined,maxKcal:undefined})}>상세 조건 초기화</button></div></details>
    </div>
    </details>
    <div className="cafe-condition-chips" aria-label="적용된 조건">{([{key:'maxSugar',label:'당류',unit:'g'},{key:'maxCaffeine',label:'카페인',unit:'mg'},{key:'maxKcal',label:'칼로리',unit:'kcal'}] as const).map(chip=>filters[chip.key]!==undefined&&<button key={chip.key} onClick={()=>update({[chip.key]:undefined})}>{chip.label} ≤ {filters[chip.key]}{chip.unit}<span aria-label="조건 삭제">×</span></button>)}</div>
    {(hasCriteria || scope) && <section ref={resultsRef} tabIndex={-1} aria-label="검색 결과" className="cafe-current-results">
    {filters.q && <h2>{filters.q} · 카페별 비교</h2>}
    <p className="cafe-note">{basis === '100ml' ? '100ml당 농도' : '공식 1회 제공량'} 기준 · 기본 레시피 · 매장 판매 미확인</p>
    {scope ? <>
      {hasCriteria && catalogue.isPending && <p role="status">비교 자료를 불러오는 중…</p>}
      {hasCriteria && catalogue.isError && <p role="alert">비교 자료를 불러오지 못했습니다. <button onClick={() => void catalogue.refetch()}>비교 자료 다시 시도</button></p>}
      {!nearbyEnabled && <p role="status">주변 매장 정보를 준비하고 있습니다. <button onClick={() => chooseScope(false)}>선택 메뉴 전국 비교</button></p>}
      <CafeNearby embedded selectionError={catalogue.isError} autoLocate={requestedLocation && nearbyEnabled} onOpenDrink={remember} onSelectionChange={(brandSlug, key) => setChoices({ context, choices: { ...choices, [brandSlug]: key } })} filters={nearbyFilters} initialSelection={selection} quickRanking={filters.nearbySort==='distance'||!filters.sort&&!filters.priorities?.length?'distance':sort} selectionReady={nearbyEnabled && hasCriteria && catalogue.isSuccess} close={() => chooseScope(false)} />
    </> : !hasCriteria ? <p role="status">음료를 입력하거나 추천 메뉴를 선택해 주세요.</p> : catalogue.isPending ? <p role="status">음료를 불러오는 중…</p> : catalogue.isError ? <p role="alert">음료를 불러오지 못했습니다. <button onClick={() => void catalogue.refetch()}>다시 시도</button></p> : !allRows.length ? <p role="status">조건에 맞는 음료가 없습니다. <button onClick={() => void catalogue.refetch()}>다시 시도</button></p> : <>
      <p role="status">현재 {pageRows.length}브랜드 / 전체 {allRows.length}브랜드</p><CafeCompactRows onOpen={remember} rows={pageRows} minimumRows={allRows} scope={catalogue.data && catalogue.data.totalElements > candidates.length ? "현재 필터 · 불러온 레시피만 비교" : "브랜드당 선택 메뉴 1개 · 전체 페이지"} basis={basis} renderDetails={entry => {
        const brand = candidates.find(item => item.brandSlug === entry.brandSlug)!;
        return <>{brand.menus.length > 1 ? <label className="cafe-matching-menu">이 카페의 일치 메뉴<select aria-label={`${entry.brandName} 일치 메뉴`} value={brand.menus.find(menu => menu.variants?.some(drink => drink.drinkKey === selection[entry.brandSlug]))?.representative.drinkKey ?? brand.representative.drinkKey} onChange={event => { setChoices({ context, choices: { ...choices, [entry.brandSlug]: event.target.value } }); update({ page:0 }); }}>{brand.menus.map(menu => <option key={menu.representative.drinkKey} value={menu.representative.drinkKey}>{menu.representative.menuName}</option>)}</select></label> : null}{brand.variants.length>1 && <label className="cafe-matching-menu">레시피 선택<select aria-label={`${entry.brandName} 레시피 선택`} value={selection[entry.brandSlug]} onChange={event=>{setChoices({context,choices:{...choices,[entry.brandSlug]:event.target.value}});update({page:0});}}>{brand.variants.map(drink=><option key={drink.drinkKey} value={drink.drinkKey}>{drink.menuName} · {drink.temperature??'온도 미표시'} · {drink.sizeLabel??'사이즈 미표시'}{drink.caffeineStatus==='DECAF'?' · 디카페인':''}</option>)}</select></label>}</>;
      }} />
      <nav className="cafe-pagination" aria-label="빠른 비교 페이지"><button disabled={!page} onClick={() => setParams(writeCafeFilters({ ...filters, page: page - 1 }))}>이전</button><span>{page + 1} 페이지</span><button disabled={(page + 1) * size >= allRows.length} onClick={() => setParams(writeCafeFilters({ ...filters, page: page + 1 }))}>다음</button></nav>
    </>}
    </section>}
  </section>;
}
