import { useEffect, useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeComparison, fetchCafeDrinkNames } from '../../api/rankingApi';
import type { CafeFilters } from '../../api/rankingApi';
import CafeNearby from './CafeNearby';
import CafeCompactRows from './CafeCompactRows';
import CafeNearbyToggle from './CafeNearbyToggle';
import { cafeMetricValue } from './cafeView';

const rankingOptions = [
  { key: 'sugar', label: '당류 낮은 순', metric: 'sugar', basis: 'serving' },
  { key: 'caffeine', label: '카페인 낮은 순', metric: 'caffeine', basis: 'serving' },
  { key: 'kcal', label: '열량 낮은 순', metric: 'kcal', basis: 'serving' },
  { key: 'sugarPer100ml', label: '100ml당 당류', metric: 'sugar', basis: '100ml' },
] as const;

type QuickSnapshot = { scope: 'all' | 'nearby'; menu: string; menuSearch: string; ranking: typeof rankingOptions[number]['key']; temperature: string; caffeine?: CafeFilters['caffeine']; brand: string[]; page: number; selectedDrinks: Record<string, Record<string, string>> };
// A detail round trip restores only search choices; private coordinates are never cached here.
let detailReturn: QuickSnapshot | undefined;

/** The quick entry is local state: coordinates never enter shareable URLs. Legacy routes remain available. */
export default function CafeQuickCompare({ nearbyEnabled, onNearbyOpen }: { nearbyEnabled: boolean; onNearbyOpen?: () => void }) {
  const [restored] = useState(() => detailReturn);
  useEffect(() => { if (detailReturn === restored) detailReturn = undefined; }, [restored]);
  const [scope, setScope] = useState<'nearby' | 'all'>(restored?.scope ?? 'all');
  const [menu, setMenu] = useState(restored?.menu ?? '');
  const [selectedDrinks, setSelectedDrinks] = useState<Record<string, Record<string, string>>>(restored?.selectedDrinks ?? {});
  const [menuSearch, setMenuSearch] = useState(restored?.menuSearch ?? '');
  const [nameQuery, setNameQuery] = useState(restored?.menuSearch ?? '');
  const [composing, setComposing] = useState(false);
  useEffect(() => { if (composing) return; const timer = setTimeout(() => setNameQuery(menuSearch.trim()), 250); return () => clearTimeout(timer); }, [menuSearch, composing]);
  const [ranking, setRanking] = useState<typeof rankingOptions[number]['key']>(restored?.ranking ?? 'sugar');
  const [temperature, setTemperature] = useState(restored?.temperature ?? '');
  const [caffeine, setCaffeine] = useState<CafeFilters['caffeine']>(restored?.caffeine);
  const [brand, setBrand] = useState<string[]>(restored?.brand ?? []);
  const [page, setPage] = useState(restored?.page ?? 0);
  const option = rankingOptions.find(item => item.key === ranking)!;
  const filters = useMemo<CafeFilters>(() => ({ q: menu, sort: option.metric, basis: option.basis, temperature: temperature || undefined, caffeine, brand, page, size: 20, grouped: true }), [menu, option, temperature, caffeine, brand, page]);
  const names = useQuery({ queryKey: ['cafe', 'names', nameQuery], queryFn: () => fetchCafeDrinkNames(nameQuery), staleTime: 300000, enabled: !composing });
  const comparisonFilters = useMemo<CafeFilters>(() => ({ temperature: temperature || undefined, caffeine }), [temperature, caffeine]);
  const comparison = useQuery({ queryKey: ['cafe', 'quick-comparison', menu, comparisonFilters], queryFn: () => fetchCafeComparison(menu, comparisonFilters), enabled: !!menu, staleTime: 300000 });
  // Exact-name representatives follow the existing comparison policy; all variants remain selectable nearby.
  const selection = useMemo(() => Object.fromEntries((comparison.data ?? []).filter(item => !brand.length || brand.includes(item.brandSlug)).map(item => [item.brandSlug, (item.variants.find(drink => drink.drinkKey === selectedDrinks[menu]?.[item.brandSlug]) ?? item.representative).drinkKey])), [comparison.data, brand, selectedDrinks, menu]);
  const nearbyFilters = useMemo(() => ({ ...filters, q: undefined }), [filters]);
  const allRows = useMemo(() => (comparison.data ?? []).filter(item => !brand.length || brand.includes(item.brandSlug)).map(item => item.variants.find(drink => drink.drinkKey === selection[item.brandSlug]) ?? item.representative).sort((a, b) => {
    const left = cafeMetricValue(a, option.metric, option.basis); const right = cafeMetricValue(b, option.metric, option.basis);
    const order = left === null ? right === null ? 0 : 1 : right === null ? -1 : left - right;
    return order || a.brandSlug.localeCompare(b.brandSlug) || a.drinkKey.localeCompare(b.drinkKey);
  }), [comparison.data, brand, selection, option]);
  const pageRows = allRows.slice(page * 20, (page + 1) * 20);

  const rememberDetailReturn = () => { detailReturn = { scope, menu, menuSearch, ranking, temperature, caffeine, brand, page, selectedDrinks }; };
  const chooseScope = (value: 'nearby' | 'all') => { setScope(value); setPage(0); if (value === 'nearby') onNearbyOpen?.(); };
  const change = (action: () => void) => { action(); setPage(0); };
  return <section className="cafe-quick-compare" aria-label="빠른 음료 비교">
    <CafeNearbyToggle checked={scope === 'nearby'} onChange={checked => chooseScope(checked ? 'nearby' : 'all')} />
    <div className="cafe-quick-chips" role="group" aria-label="빠른 정렬">{rankingOptions.map(item => <button key={item.key} aria-pressed={ranking === item.key} onClick={() => change(() => setRanking(item.key))}>{item.label}</button>)}</div>
    <>
      <label className="cafe-quick-search">메뉴 찾기<input type="search" value={menuSearch} placeholder="다른 메뉴 이름" onCompositionStart={() => setComposing(true)} onCompositionEnd={() => setComposing(false)} onChange={event => setMenuSearch(event.target.value)} /></label>
      <nav className="cafe-quick-chips" aria-label="비교할 메뉴">{[...new Set([...(menuSearch ? [] : ['아메리카노', '카페라떼', '바닐라라떼']), ...(names.data ?? []).map(name => name.drinkName)])].slice(0, menuSearch ? 20 : 5).map(name => <button key={name} aria-pressed={menu === name} onClick={() => change(() => setMenu(name))}>{name}</button>)}</nav>
      {names.isError && <p role="alert">메뉴를 불러오지 못했습니다. <button onClick={() => void names.refetch()}>다시 시도</button></p>}
      <details className="cafe-quick-filters"><summary>추가 조건 · 온도 · 카페인 · 브랜드</summary>
        <div className="cafe-quick-chips" role="group" aria-label="빠른 온도">{['', 'ICE', 'HOT'].map(value => <button key={value} aria-pressed={temperature === value} onClick={() => change(() => setTemperature(value))}>{value || '전체 온도'}</button>)}</div>
        <div className="cafe-quick-chips" role="group" aria-label="빠른 카페인 조건">{([{ value: undefined, label: '전체 카페인' }, { value: 'zero', label: '공식 0mg' }, { value: 'decaf', label: '디카페인' }] as const).map(item => <button key={item.label} aria-pressed={caffeine === item.value} onClick={() => change(() => setCaffeine(item.value))}>{item.label}</button>)}</div>
        <p className="cafe-note">디카페인에는 카페인이 남을 수 있습니다.</p>
        <div className="cafe-quick-chips" role="group" aria-label="빠른 브랜드 보기"><button aria-pressed={!brand.length} onClick={() => change(() => setBrand([]))}>전체 브랜드</button>{comparison.data?.map(item => <button key={item.brandSlug} aria-pressed={brand.includes(item.brandSlug)} onClick={() => change(() => setBrand(brand.includes(item.brandSlug) ? [] : [item.brandSlug]))}>{item.brandName}</button>)}</div>
      </details>
      {menu && <><h2>{menu} · {option.label}</h2><p className="cafe-note">{option.basis === '100ml' ? '100ml당 농도' : '공식 1회 제공량'} 기준 · 기본 레시피 · 매장 판매 미확인</p></>}
      {scope === 'nearby' ? !nearbyEnabled ? <p role="status">주변 매장 정보를 준비하고 있습니다. <button onClick={() => chooseScope('all')}>{menu || '음료'} 전체에서 비교</button></p> : <>
        {menu && comparison.isPending && <p role="status">비교 음료를 불러오는 중…</p>}
        {comparison.isError && <p role="alert">비교 음료를 불러오지 못했습니다. <button onClick={() => void comparison.refetch()}>다시 시도</button><button onClick={() => chooseScope('all')}>선택 메뉴 전국 비교</button></p>}
        <CafeNearby embedded onOpenDrink={rememberDetailReturn} onSelectionChange={(brandSlug, key) => setSelectedDrinks(previous => ({ ...previous, [menu]: { ...previous[menu], [brandSlug]: key } }))} filters={nearbyFilters} drinkName={menu || undefined} initialSelection={selection} quickRanking={ranking} selectionReady={!!menu && comparison.isSuccess} close={() => chooseScope('all')} />
      </> : !menu ? <p role="status">비교할 메뉴를 선택해 주세요.</p> : <>
        {comparison.isPending ? <p role="status">음료를 불러오는 중…</p> : comparison.isError ? <p role="alert">음료를 불러오지 못했습니다. <button onClick={() => void comparison.refetch()}>다시 시도</button></p> : !allRows.length ? <p role="status">조건에 맞는 음료가 없습니다. <button onClick={() => change(() => { setCaffeine(undefined); setTemperature(''); setBrand([]); })}>추가 조건 초기화</button><button onClick={() => void comparison.refetch()}>다시 시도</button></p> : <>
          <p role="status">현재 {pageRows.length}브랜드 / 전체 {allRows.length}브랜드</p>
          <CafeCompactRows onOpen={rememberDetailReturn} rows={pageRows} minimumRows={allRows} basis={option.basis} />
          <nav className="cafe-pagination" aria-label="빠른 비교 페이지"><button disabled={!page} onClick={() => setPage(value => value - 1)}>이전</button><span>{page + 1} 페이지</span><button disabled={(page + 1) * 20 >= allRows.length} onClick={() => setPage(value => value + 1)}>다음</button></nav>
        </>}
      </>}
    </>
  </section>;
}
