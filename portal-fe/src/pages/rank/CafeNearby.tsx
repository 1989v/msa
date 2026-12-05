import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeAreas, fetchCafeDrinkNames, searchCafeNearby } from '../../api/rankingApi';
import type { CafeFilters, CafeLocation, CafeNearbyResult, CafeNearbyBrandGroup } from '../../api/rankingApi';
import { googleMapsDirectionsUrl } from '../place/googleMaps';
import { nearbyFingerprint, readNearbyBrands, saveNearbyBrands } from './cafeNearbyPreferences';
import { metricNames } from './cafeView';
import { CafeBrandBadge } from './CafeArt';
import CafeSortControls from './CafeSortControls';
import CafeCompactRows from './CafeCompactRows';
import './CafeNearby.css';

import CafeNearbyMap from './CafeNearbyMap';

export default function CafeNearby({ filters, drinkName, close, initialSelection, quickRanking, selectionReady = true, embedded = false, onSelectionChange, onOpenDrink, onFiltersChange, comparisonControls, autoLocate = true, selectionError = false }: { filters: CafeFilters; drinkName?: string; close: () => void; initialSelection?: Record<string, string>; quickRanking?: string; selectionReady?: boolean; embedded?: boolean; onSelectionChange?: (brandSlug: string, drinkKey: string) => void; onOpenDrink?: () => void; onFiltersChange?: (patch: Partial<CafeFilters>) => void; comparisonControls?: ReactNode; autoLocate?: boolean; selectionError?: boolean }) {
  const [visibleBranches, setVisibleBranches] = useState(5);
  const [selectedStoreKey, setSelectedStoreKey] = useState<string>();
  const [focusStoreKey, setFocusStoreKey] = useState<string>();
  const mapSection = useRef<HTMLDivElement>(null);
  const branchButtons = useRef(new Map<string, HTMLButtonElement>());
  const [chosenName, setChosenName] = useState('');
  const [drinkQuery, setDrinkQuery] = useState('');
  const [suggestion, setSuggestion] = useState('');
  const [composing, setComposing] = useState(false);
  const needsDrink = !embedded && !quickRanking && !drinkName && !filters.drinkName && !filters.group && !filters.q;
  const activeDrinkName = drinkName ?? filters.drinkName ?? (chosenName || undefined);
  const hasQuery = !!(filters.group || filters.q || activeDrinkName || filters.brand?.length || filters.temperature || filters.caffeine || filters.caffeineStatus?.length || filters.maxSugar !== undefined || filters.maxCaffeine !== undefined || filters.maxKcal !== undefined || filters.sizeLabel);
  useEffect(() => { if (composing) return; const timer = setTimeout(() => setSuggestion(drinkQuery.trim()), 250); return () => clearTimeout(timer); }, [drinkQuery, composing]);
  const names = useQuery({ queryKey: ['cafe', 'names', suggestion], queryFn: () => fetchCafeDrinkNames(suggestion), enabled: needsDrink && !composing, staleTime: 300000 });
  const [position, setPosition] = useState<CafeLocation | null>(null);
  const [message, setMessage] = useState('');
  const [locating, setLocating] = useState(false);
  const [province, setProvince] = useState('');
  const [radiusKm, setRadius] = useState(0.5);
  const [chosenSort, setSort] = useState('distance');
  const sort = quickRanking ? quickRanking.replace(/Per100ml$/, '') : chosenSort;
  const [chosenDirection, setDirection] = useState<'asc' | 'desc'>('asc');
  const direction = embedded ? filters.direction ?? 'asc' : chosenDirection;
  const [page, setPage] = useState(0);
  const quickMode = !!quickRanking;
  const context = JSON.stringify({ quickRanking, activeDrinkName, filters });
  const [previousContext, setPreviousContext] = useState(context);
  if (quickMode && previousContext !== context) { setPreviousContext(context); setPage(0); }
  const [storeBrands, setStoreBrands] = useState<string[]>([]);
  const [fingerprint, setFingerprint] = useState<string | null>(null);
  const [preferencesReady, setPreferencesReady] = useState(false);
  useEffect(() => {
    let cancelled = false;
    if (position) void nearbyFingerprint(position).then(key => { if (cancelled) return; setFingerprint(embedded ? null : key); setStoreBrands(!embedded && key ? readNearbyBrands(key) : []); if (!quickMode) setSort('distance'); setDirection('asc'); setPage(0); setPreferencesReady(true); });
    return () => { cancelled = true; };
  }, [position, quickMode, embedded]);
  const chooseBrands = (brands: string[]) => { setStoreBrands(brands); setPage(0); if (!quickMode) setSort('distance'); setDirection('asc'); if (fingerprint) saveNearbyBrands(fingerprint, brands); };
  const [selected, setSelected] = useState<Record<string, string>>(initialSelection ?? {});
  const [quickSelections, setQuickSelections] = useState<Record<string, Record<string, string>>>({});
  const [selectionBase, setSelectionBase] = useState(initialSelection);
  // A shared variant control is authoritative, including reselecting its current default.
  if (embedded && selectionBase !== initialSelection) { setSelectionBase(initialSelection); setQuickSelections({}); }
  const quickSelectionKey = JSON.stringify({ activeDrinkName, q: filters.q, group: filters.group, brand: filters.brand, temperature: filters.temperature, caffeine: filters.caffeine, caffeineStatus: filters.caffeineStatus, match: filters.match, includeRelated: filters.includeRelated, maxSugar: filters.maxSugar, maxCaffeine: filters.maxCaffeine, maxKcal: filters.maxKcal, sizeLabel: filters.sizeLabel });
  const requestSelection = useMemo(() => quickRanking ? { ...initialSelection, ...quickSelections[quickSelectionKey] } : selected, [quickRanking, initialSelection, quickSelections, quickSelectionKey, selected]);
  const [changingLocation, setChangingLocation] = useState(true);
  const [resultState, setResult] = useState<CafeNearbyResult | null>(null);
  const [completedRequest, setCompletedRequest] = useState('');
  const [pending, setPending] = useState(false);
  const [error, setError] = useState(false);
  const requestIdentity = JSON.stringify({ filters, activeDrinkName, sort, direction, radiusKm, storeBrands, requestSelection, page, position });
  const currentResult = selectionReady && completedRequest === requestIdentity;
  const result = currentResult ? resultState : null;
  const alive = useRef(true);
  const locationGeneration = useRef(0);
  const requestAbort = useRef<AbortController | null>(null);
  const provinces = useQuery({ queryKey: ['cafe', 'areas'], queryFn: () => fetchCafeAreas(), staleTime: 300000 });
  const districts = useQuery({ queryKey: ['cafe', 'areas', province], queryFn: () => fetchCafeAreas(province), enabled: !!province, staleTime: 300000 });
  useEffect(() => { alive.current = true; return () => { alive.current = false; locationGeneration.current++; }; }, []);
  const clearPosition = () => { locationGeneration.current++; requestAbort.current?.abort(); setLocating(false); setPreferencesReady(false); setPosition(null); setResult(null); setPending(false); setError(false); };
  const locate = useCallback(() => {
    const generation = ++locationGeneration.current;
    if (!navigator.geolocation) { setMessage('이 환경에서는 위치를 사용할 수 없습니다. 지역을 선택해 주세요.'); return; }
    setLocating(true); setMessage('');
    navigator.geolocation.getCurrentPosition(value => {
      if (!alive.current || generation !== locationGeneration.current) return;
      setLocating(false); setChangingLocation(false); setPage(0); setPreferencesReady(false); setPosition({ kind: 'CURRENT', lat: value.coords.latitude, lng: value.coords.longitude });
      if (value.coords.accuracy > 1000) setMessage('위치가 넓게 추정되었습니다. 지역 선택을 권합니다.');
    }, failure => {
      if (!alive.current || generation !== locationGeneration.current) return;
      setLocating(false); setMessage(failure.code === 1 ? '위치 권한이 거부되었습니다. 지역을 선택해 주세요.' : failure.code === 3 ? '위치 확인 시간이 초과되었습니다. 지역을 선택해 주세요.' : '위치를 확인하지 못했습니다. 지역을 선택해 주세요.');
    }, { enableHighAccuracy: false, timeout: 10000, maximumAge: 60000 });
  }, []);
  useEffect(() => { if (!quickMode || !autoLocate) return; const timer = setTimeout(locate, 0); return () => clearTimeout(timer); }, [locate, quickMode, autoLocate]);
  useEffect(() => {
    const discard = () => { locationGeneration.current++; requestAbort.current?.abort(); setPosition(null); setResult(null); setPending(false); setError(false); };
    window.addEventListener('pagehide', discard);
    return () => window.removeEventListener('pagehide', discard);
  }, []);
  useEffect(() => {
    if (!position || !preferencesReady || !selectionReady || !hasQuery) return;
    const abort = new AbortController();
    requestAbort.current = abort;
    void Promise.resolve().then(() => { if (!abort.signal.aborted) { setPending(true); setError(false); setResult(null); } });
    void searchCafeNearby({ location: position, radiusKm, group: Array.isArray(filters.group) ? undefined : filters.group, groups: Array.isArray(filters.group) ? filters.group : undefined, q: filters.q, drinkName: activeDrinkName,
      brands: filters.brand ?? [], temperature: filters.temperature, caffeineStatus: filters.caffeineStatus ?? [], caffeine: filters.caffeine,
      match: filters.match, includeRelated: filters.includeRelated, maxSugar: filters.maxSugar, maxCaffeine: filters.maxCaffeine, maxKcal: filters.maxKcal, sizeLabel: filters.sizeLabel, basis: filters.basis ?? 'serving', sort, direction, priorities: filters.priorities ?? [], storeBrands: embedded ? [] : storeBrands,
      selectedDrinkKeys: Object.values(requestSelection), page, size: 20, groupByBrand: true,
    }, abort.signal).then(data => { if (!abort.signal.aborted) { setResult(data); setCompletedRequest(requestIdentity); } }).catch(() => { if (!abort.signal.aborted) { setError(true); setCompletedRequest(requestIdentity); } }).finally(() => { if (!abort.signal.aborted) setPending(false); });
    return () => abort.abort();
  }, [position, preferencesReady, radiusKm, filters, activeDrinkName, sort, direction, storeBrands, requestSelection, page, selectionReady, requestIdentity, hasQuery, embedded]);
  const groups: CafeNearbyBrandGroup[] = result?.brandGroups ?? Object.values((result?.items ?? []).reduce<Record<string, CafeNearbyBrandGroup>>((all, store) => {
    const group = all[store.brandSlug] ??= { brandSlug: store.brandSlug, brandName: store.brandName, selectedDrink: store.selectedDrink, variants: store.variants, branches: [] };
    group.branches.push({ storeKey: store.storeKey, brandSlug: store.brandSlug, brandName: store.brandName, displayName: store.displayName ?? [store.storeName, store.branchName].filter(Boolean).join(' '), address: store.address, latitude: store.latitude, longitude: store.longitude, distanceM: store.distanceM, supplementSource: store.supplementSource, sourceRecordKey: store.sourceRecordKey });
    return all;
  }, {}));
  const sourceMapStores = result?.mapStores ?? groups.flatMap(group => group.branches);
  const mapStores = sort === 'distance' ? [...sourceMapStores].sort((a,b) => a.distanceM - b.distanceM || a.storeKey.localeCompare(b.storeKey)) : sourceMapStores;
  // Server mapStores preserves the full sorted brand order, including off-page branches.
  const mapNumbers = new Map(mapStores.map((store, index) => [store.storeKey, index + 1]));
  const selectPin = (store: (typeof mapStores)[number]) => {
    setSelectedStoreKey(store.storeKey); setFocusStoreKey(store.storeKey);
    const brandIndex = [...new Set(sourceMapStores.map(item => item.brandSlug))].indexOf(store.brandSlug);
    if (brandIndex >= 0) setPage(Math.floor(brandIndex / (result?.size ?? 20)));
  };
  useEffect(() => {
    if (!focusStoreKey || !currentResult) return;
    const button = branchButtons.current.get(focusStoreKey);
    if (button) { button.focus({ preventScroll: true }); button.scrollIntoView?.({ block: 'center', behavior: 'auto' }); setFocusStoreKey(undefined); }
  }, [focusStoreKey, currentResult, result]);
  const selectedArea = position?.kind === 'AREA' ? districts.data?.find(area => area.code === position.areaCode) : undefined;
  const sortLabel = sort === 'distance' ? '가까운 순' : `${metricNames[sort as 'sugar' | 'caffeine' | 'kcal']} ${direction === 'asc' ? '낮은 순' : '높은 순'}`;
  return <section className={embedded ? "cafe-nearby-inline" : "cafe-nearby-panel"} aria-label={embedded ? "주변 검색 결과" : undefined} aria-labelledby={embedded ? undefined : "cafe-nearby-title"}>
    {!embedded && <header><button type="button" onClick={() => { clearPosition(); close(); }}>전국 음료 비교로 돌아가기</button><p>{activeDrinkName ?? (Array.isArray(filters.group) ? filters.group.join(' · ') : filters.group) ?? filters.q ?? '음료 선택'} · 반경 {radiusKm === 0.5 ? '500m' : `${radiusKm}km`}</p></header>}
    <header className="cafe-nearby-heading"><strong>검색 위치</strong><span>{result?.areaLabel ?? (position?.kind === 'CURRENT' ? '현재 위치' : '위치 선택')} · {radiusKm === 0.5 ? '500m' : `${radiusKm}km`}</span></header>
    <nav className="cafe-map-list-jump" aria-label="지도와 목록 이동"><button onClick={() => { mapSection.current?.focus(); mapSection.current?.scrollIntoView?.({block:'center'}); }}>지도</button><button onClick={() => document.getElementById('cafe-nearby-branch-list')?.scrollIntoView?.({block:'start'})}>목록</button></nav>
    <div className="cafe-nearby-map-pair" ref={mapSection} tabIndex={-1}><CafeNearbyMap stores={mapStores} selectedStoreKey={selectedStoreKey} onSelect={selectPin} onRecenter={() => setSelectedStoreKey(undefined)} limited={result?.coverage.status === 'LIMITED'} status={locating ? '위치 확인 중…' : !position ? '현재 위치를 사용하거나 지역을 선택하면 주변 매장이 표시됩니다.' : !hasQuery ? '메뉴를 검색하면 지도에 매장이 표시됩니다.' : selectionError ? '비교 자료를 불러오지 못했습니다. 다시 시도해 주세요.' : !selectionReady || pending || !currentResult ? '주변 매장을 찾는 중…' : error ? '매장을 불러오지 못했습니다. 다시 시도해 주세요.' : !mapStores.length ? '조건에 맞는 주변 매장이 없습니다.' : undefined} /></div>
    {onFiltersChange && <div className="cafe-nearby-quick-sort" role="group" aria-label="주변 빠른 정렬">{([{value:'distance',label:'가까운 순'},{value:'sugar',label:'당류 낮은 순'},{value:'caffeine',label:'카페인 낮은 순'},{value:'kcal',label:'칼로리 낮은 순'}] as const).map(option => <button key={option.value} aria-pressed={sort===option.value && direction==='asc'} onClick={() => onFiltersChange({nearbySort:option.value==='distance'?'distance':undefined,sort:option.value==='distance'?undefined:option.value,direction:'asc',priorities:[`${option.value}:asc`]})}>{option.label}</button>)}</div>}
    <ol className="cafe-nearby-branch-list" id="cafe-nearby-branch-list" aria-label="주변 매장 목록">{mapStores.slice(0,visibleBranches).map(branch => <li key={branch.storeKey}><button aria-pressed={selectedStoreKey===branch.storeKey} onClick={() => { setSelectedStoreKey(branch.storeKey); mapSection.current?.focus({preventScroll:true}); mapSection.current?.scrollIntoView?.({block:'center'}); }}><span className="cafe-branch-number">{mapNumbers.get(branch.storeKey)}</span><CafeBrandBadge slug={branch.brandSlug} name={branch.brandName} /><span><strong>{branch.displayName}</strong><small>{branch.distanceM}m · {branch.address}</small></span><span aria-hidden="true">›</span></button></li>)}</ol>{mapStores.length > visibleBranches && <button onClick={() => setVisibleBranches(value => value + 5)}>매장 더 보기 ({mapStores.length - visibleBranches}곳)</button>}
    {comparisonControls}
    {needsDrink && <section aria-label="주변에서 찾을 음료"><label htmlFor="cafe-nearby-drink">주변에서 찾을 음료</label><input id="cafe-nearby-drink" type="search" placeholder="음료 이름 검색" value={drinkQuery} onCompositionStart={() => setComposing(true)} onCompositionEnd={() => setComposing(false)} onChange={event => setDrinkQuery(event.target.value)} />{activeDrinkName && <p>선택한 음료: {activeDrinkName}</p>}<div className="cafe-variant-picker" role="group" aria-label="주변 검색 음료 선택">{names.data?.map(name => <button type="button" key={name.drinkName} aria-pressed={chosenName === name.drinkName} onClick={() => { setChosenName(name.drinkName); setSelected({}); setPage(0); }}>{name.drinkName} · {name.brandCount}개 브랜드</button>)}</div>{names.isError && <p role="alert">음료 이름을 불러오지 못했습니다. <button onClick={() => void names.refetch()}>다시 시도</button></p>}</section>}
    {embedded && locating && <p role="status">위치 확인 중…</p>}
    <div className="cafe-nearby-controls"><button type="button" onClick={locate} disabled={locating}>{locating ? '위치 확인 중…' : position ? '현재 위치 다시 확인' : '현재 위치 사용'}</button>{locating && <button type="button" onClick={clearPosition}>위치 요청 취소</button>}</div>
    {(changingLocation || !position) && <section className="cafe-nearby-location cafe-location-selects" aria-label="검색 위치 선택">
      <p className="cafe-note">지역 선택 · 선택 지역 중심 기준</p>
      <label>시도<select value={province} onChange={event => { clearPosition(); setProvince(event.target.value); }}><option value="">시도 선택</option>{provinces.data?.map(area => <option key={area.code} value={area.code}>{area.name}</option>)}</select></label>
      <label>시군구<select disabled={!province || districts.isFetching} value={position?.kind === 'AREA' ? position.areaCode : ''} onChange={event => { const code = event.target.value; if (!code) { clearPosition(); return; } clearPosition(); setPage(0); setPreferencesReady(false); setPosition({ kind: 'AREA', areaCode: code }); setMessage(''); setChangingLocation(false); }}><option value="">시군구 선택</option>{districts.data?.map(area => <option key={area.code} value={area.code}>{area.name}</option>)}</select></label>
      {(provinces.isError || districts.isError) && <p role="alert">지역 정보를 불러오지 못했습니다.</p>}{provinces.data?.length === 0 && <p>검증된 지역 중심점이 아직 없습니다. 현재 위치를 이용하거나 전국 음료를 비교해 주세요.</p>}
    </section>}
    {message && <p role="status">{message} <button onClick={close}>선택 메뉴 전국 비교</button></p>}
    <div className={embedded ? undefined : "cafe-nearby-sheet"}>{!embedded && <h2 id="cafe-nearby-title">{result ? `매장 ${result.totalStores ?? '상한 도달'}곳 · 브랜드 ${result.matchedBrands}개` : '주변 카페에서 음료 찾기'}{result && <small> · {result.locationKind === 'AREA' ? `${result.areaLabel} 중심` : '현재 위치 기준'}</small>}</h2>}
    {embedded && result && <p role="status">매장 {result.totalStores ?? '상한 도달'}곳 · 브랜드 {result.matchedBrands}개 · {result.locationKind === 'AREA' ? `${result.areaLabel} 중심` : '현재 위치 기준'}</p>}
    <p className="cafe-nearby-radius-status">검색 반경 <strong>{radiusKm === 0.5 ? '500m' : `${radiusKm}km`}</strong> · {!position ? '위치 선택 전' : position.kind === 'AREA' ? '선택 지역 중심' : '현재 위치 기준'}</p>
    <div className="cafe-nearby-options">
    {<div className="cafe-nearby-controls" role="group" aria-label="주변 검색 조건">
      <div className="cafe-radius" role="group" aria-label="반경">{[0.5, 1, 3].map(radius => <button type="button" key={radius} aria-pressed={radiusKm === radius} onClick={() => { setRadius(radius); setPage(0); }}>{radius === 0.5 ? '500m' : `${radius}km`}</button>)}</div>
      {!quickMode && <details className="cafe-choice"><summary>정렬: {sortLabel}</summary><button type="button" aria-pressed={sort === 'distance'} onClick={() => { setSort('distance'); setDirection('asc'); setPage(0); }}>가까운 순</button>{(['sugar', 'caffeine', 'kcal'] as const).flatMap(metric => (['asc', 'desc'] as const).map(order => <button type="button" key={metric + order} aria-pressed={sort === metric && direction === order} onClick={() => { setSort(metric); setDirection(order); setPage(0); }}>{metricNames[metric]} {order === 'asc' ? '낮은 순' : '높은 순'}</button>))}</details>}
      <button type="button" onClick={() => setChangingLocation(value => !value)}>위치 변경</button>
    </div>}
    {!embedded && result && <details open={!quickMode} className="cafe-quick-brands"><summary>브랜드별 보기</summary><div className="cafe-brand-tabs" role="group" aria-label="주변 카페 브랜드"><button type="button" aria-pressed={!storeBrands.length} onClick={() => chooseBrands([])}>전체 보기</button>{[...new Set([...(result.brandCounts ?? result.items.map(store => ({ brandSlug: store.brandSlug, brandName: store.brandName, count: 1 }))).map(brand => brand.brandSlug), ...storeBrands])].map(slug => { const brand = result.brandCounts?.find(brand => brand.brandSlug === slug); const store = result.items.find(store => store.brandSlug === slug); return <button type="button" key={slug} aria-pressed={storeBrands.includes(slug)} onClick={() => chooseBrands(storeBrands.includes(slug) ? storeBrands.filter(value => value !== slug) : [...storeBrands, slug])}>{brand?.brandName ?? store?.brandName ?? slug} {brand?.count ?? result.items.filter(store => store.brandSlug === slug).length}</button>; })}</div></details>}
    </div>
    <div className="cafe-nearby-layout"><div className="cafe-nearby-results">{onFiltersChange && <div className="cafe-result-sort"><CafeSortControls filters={filters} nearby onChange={onFiltersChange} /></div>}
    {result && storeBrands.length > 0 && !groups.length && <p role="status">선택한 브랜드의 매장이 없습니다. <button type="button" onClick={() => chooseBrands([])}>전체 보기</button></p>}
    {!hasQuery ? <p>{embedded ? '메뉴 또는 검색 조건을 선택해 주세요.' : '위에서 음료를 고르고 현재 위치 또는 지역을 선택해 주세요.'}</p> : <>
      {pending && <p role="status">주변 매장 검색 중…</p>}{currentResult && error && <p role="alert">주변 정보를 조회하지 못했습니다. <button onClick={close}>선택 메뉴 전국 비교</button> <button onClick={() => setPosition(value => value ? { ...value } : null)}>다시 시도</button></p>}
      {result && <>
      {result.coverage.status !== 'SUPPORTED' && <p role="status">{({ STALE: '45일 넘게 지난 자료입니다.', LIMITED: '후보 상한에 도달해 일부 결과만 표시합니다.', UNSUPPORTED: '지원하지 않는 지역입니다.' } as Record<string,string>)[result.coverage.status]}</p>}
      {(result.nearbyStoresWithoutNutrition ?? 0) > 0 && <p role="status">{groups.length ? `이외 주변 매장 ${result.nearbyStoresWithoutNutrition}곳은 현재 조건의 비교 자료가 없습니다.` : `매장은 있으나 비교할 영양 자료가 없습니다 (${result.nearbyStoresWithoutNutrition}개). 음료명·유형 조건을 바꾸거나 전국 음료 비교를 이용해 주세요.`}</p>}
      {!groups.length && !result.nearbyStoresWithoutNutrition && <p>현재 조건에 맞는 매장이 없습니다. 반경이나 음료 조건을 바꿔 보세요. <button onClick={() => setPosition(value => value ? { ...value } : null)}>다시 시도</button><button onClick={close}>선택 메뉴 전국 비교</button></p>}
      <p className="cafe-note">현재 {groups.length}브랜드 / 전체 {result.matchedBrands}브랜드 · 영양정보는 브랜드당 한 번 표시합니다.</p>
      <CafeCompactRows rankOffset={page * (result.size ?? 20)} scope={`${result.comparisonDrinks ? "브랜드당 선택 메뉴 1개 · 전체 페이지" : "현재 페이지에서 불러온 레시피만 비교"} · 반경 ${radiusKm === 0.5 ? "500m" : `${radiusKm}km`}${result.coverage.status === "LIMITED" ? " · 수집 후보 상한 내" : ""}`} total={new Set((result.comparisonDrinks ?? groups.flatMap(group => group.selectedDrink ? [group.selectedDrink] : [])).map(drink => drink.drinkKey)).size} onOpen={onOpenDrink} rows={groups.flatMap(group => group.selectedDrink ? [group.selectedDrink] : [])} entries={groups.map(group => ({ brandSlug: group.brandSlug, brandName: group.brandName, drink: group.selectedDrink }))} minimumRows={result.comparisonDrinks ?? groups.flatMap(group => group.selectedDrink ? [group.selectedDrink] : [])} basis={result.basis} renderDetails={entry => {
        const group = groups.find(group => group.brandSlug === entry.brandSlug)!;
        const picker = <div className="cafe-variant-picker" role="group" aria-label={group.selectedDrink ? '비교 음료' : '음료 선택 필요'}>{group.variants.map(drink => <button type="button" key={drink.drinkKey} aria-pressed={group.selectedDrink?.drinkKey === drink.drinkKey} onClick={() => { onSelectionChange?.(group.brandSlug, drink.drinkKey); if (quickRanking) setQuickSelections(value => ({ ...value, [quickSelectionKey]: { ...value[quickSelectionKey], [group.brandSlug]: drink.drinkKey } })); else setSelected(value => ({ ...value, [group.brandSlug]: drink.drinkKey })); setPage(0); }}>{drink.menuName} · {drink.temperature ?? '온도 미표시'} · {drink.sizeLabel ?? '사이즈 미표시'}</button>)}</div>;
        return <>
          <section className="cafe-brand-branches"><h3>주변 지점 {group.branches.length}곳 · 가장 가까운 곳 {group.branches[0]?.distanceM ?? '—'}m</h3><ol aria-label={`${group.brandName} 주변 지점`}>{group.branches.map(branch => <li key={branch.storeKey} className={selectedStoreKey === branch.storeKey ? 'cafe-branch--selected' : undefined}><button type="button" className="cafe-branch-map-button" ref={node => { if (node) branchButtons.current.set(branch.storeKey, node); else branchButtons.current.delete(branch.storeKey); }} aria-pressed={selectedStoreKey === branch.storeKey} onClick={() => { setSelectedStoreKey(branch.storeKey); mapSection.current?.focus({ preventScroll: true }); mapSection.current?.scrollIntoView?.({ block: 'center', behavior: 'auto' }); }}><span className="cafe-branch-number">{mapNumbers.get(branch.storeKey) ?? '—'}</span><strong>{branch.displayName}</strong><span>지도에서 보기</span></button><p>직선 {branch.distanceM >= 1000 ? `${(branch.distanceM / 1000).toFixed(1)}km` : `${branch.distanceM}m`} · {branch.address}</p><div className="cafe-store-links"><a href={`https://map.naver.com/p/search/${encodeURIComponent(branch.displayName)}`} target="_blank" rel="noopener noreferrer">네이버 메뉴·가격 ↗</a><a href={googleMapsDirectionsUrl({ title: branch.displayName, latitude: branch.latitude, longitude: branch.longitude })} target="_blank" rel="noopener noreferrer">길찾기 ↗</a></div>{branch.supplementSource && <p className="cafe-branch-source"><a href={branch.supplementSource.url} target="_blank" rel="noopener noreferrer">{branch.supplementSource.label} ↗</a> · 자료 기준일 {branch.supplementSource.sourceAsOf} · 수집일 {branch.supplementSource.fetchedAt.slice(0,10)} · 허가번호 {branch.sourceRecordKey}{branch.supplementSource.state !== 'CURRENT' && ' · 이전 확인자료 (갱신 지연)'}</p>}</li>)}</ol></section>
          {!group.selectedDrink ? picker : <div className="cafe-store-more">{group.variants.length > 1 && <details><summary>다른 옵션 {group.variants.length - 1}개</summary>{picker}</details>}</div>}
        </>;
      }} />
      <nav className="cafe-pagination" aria-label="주변 매장 페이지"><button disabled={page === 0} onClick={() => setPage(value => value-1)}>이전</button><span>{page+1}페이지 · 브랜드 기준</span><button disabled={!result.hasNext} onClick={() => setPage(value => value+1)}>다음</button></nav>
      <p className="cafe-note">수치는 브랜드 기본 레시피이며 매장 메뉴 판매 미확인 상태입니다. 매장까지 직선거리이고, 위치는 저장하지 않습니다. 수치 정렬에서 미확정·음료 선택 필요는 마지막입니다.</p>
      <p className="cafe-note">전국 기본자료 기준일 {result.storeSourceAsOf ?? '미제공'} · 수집일 {result.storeFetchedAt.slice(0,10)} · 전국 전량을 보장하지 않습니다. <a href="https://www.data.go.kr/data/15012005/openapi.do" target="_blank" rel="noopener noreferrer">매장 출처: {result.storeSource} ↗</a></p>
      {result.supplementSources?.map(source => <p key={source.sourceId} className="cafe-note"><a href={source.url} target="_blank" rel="noopener noreferrer">서울 보충원천: {source.label} ↗</a> · 자료 기준일 {source.sourceAsOf} · 수집일 {source.fetchedAt.slice(0,10)} · 서울 {source.districts}개 구의 적격 원천 {source.eligibleRecords.toLocaleString()}건{source.state === 'EXPIRED' ? ' · 90일 경과로 보충 지점 제외 (갱신 필요)' : source.state !== 'CURRENT' && ' · 이전 검증자료 사용'}</p>)}
      {result.locationKind === 'AREA'  && selectedArea && <p className="cafe-note"><a href={selectedArea.centerSource} target="_blank" rel="noopener noreferrer">중심점 출처: 기상청 단기예보 지역대표 위경도</a> · 기준일 {selectedArea.sourceAsOf ?? '미제공'} · <a href="https://www.kogl.or.kr/info/licenseType1.do" target="_blank" rel="noopener noreferrer">공공누리 출처표시</a></p>}
      </>}
    </>}
    </div></div>
    </div>
  </section>;
}
