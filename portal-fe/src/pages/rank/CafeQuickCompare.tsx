import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeComparison, fetchCafeDrinks, fetchCafeDrinkNames } from '../../api/rankingApi';
import type { CafeFilters } from '../../api/rankingApi';
import { cafeMetric, volumeLabel } from './cafeView';
import CafeNearby from './CafeNearby';
import { CafeSources } from './CafeSources';

const rankingOptions = [
  { key: 'sugar', label: '당류 낮은 순', metric: 'sugar', basis: 'serving' },
  { key: 'caffeine', label: '카페인 낮은 순', metric: 'caffeine', basis: 'serving' },
  { key: 'kcal', label: '열량 낮은 순', metric: 'kcal', basis: 'serving' },
  { key: 'sugarPer100ml', label: '100ml당 당류', metric: 'sugar', basis: '100ml' },
] as const;

/** The quick entry is local state: coordinates never enter shareable URLs. Legacy routes remain available. */
export default function CafeQuickCompare({ nearbyEnabled, onActive }: { nearbyEnabled: boolean; onActive: (active: boolean) => void }) {
  const [scope, setScope] = useState<'nearby' | 'all' | null>(null);
  const [menu, setMenu] = useState('');
  const [menuSearch, setMenuSearch] = useState('');
  const [ranking, setRanking] = useState<typeof rankingOptions[number]['key']>('sugar');
  const [temperature, setTemperature] = useState('');
  const [caffeine, setCaffeine] = useState<CafeFilters['caffeine']>();
  const [brand, setBrand] = useState<string[]>([]);
  const [page, setPage] = useState(0);
  const option = rankingOptions.find(item => item.key === ranking)!;
  const filters = useMemo<CafeFilters>(() => ({ q: menu, sort: option.metric, basis: option.basis, temperature: temperature || undefined, caffeine, brand, page, size: 20, grouped: false }), [menu, option, temperature, caffeine, brand, page]);
  const names = useQuery({ queryKey: ['cafe', 'names', menuSearch], queryFn: () => fetchCafeDrinkNames(menuSearch), staleTime: 300000, enabled: !!scope });
  const comparisonFilters = useMemo<CafeFilters>(() => ({ temperature: temperature || undefined, caffeine }), [temperature, caffeine]);
  const comparison = useQuery({ queryKey: ['cafe', 'quick-comparison', menu, comparisonFilters], queryFn: () => fetchCafeComparison(menu, comparisonFilters), enabled: !!menu, staleTime: 300000 });
  // Exact-name representatives follow the existing comparison policy; all variants remain selectable nearby.
  const selection = useMemo(() => Object.fromEntries((comparison.data ?? []).filter(item => !brand.length || brand.includes(item.brandSlug)).map(item => [item.brandSlug, item.representative.drinkKey])), [comparison.data, brand]);
  const nearbyFilters = useMemo(() => ({ ...filters, q: undefined }), [filters]);
  const drinks = useQuery({ queryKey: ['cafe', 'quick-drinks', menu, filters], queryFn: () => fetchCafeDrinks({ ...filters, q: undefined, drinkName: menu }), enabled: scope === 'all' && !!menu, staleTime: 300000 });
  const chooseScope = (value: 'nearby' | 'all') => { setScope(value); setPage(0); onActive(true); };
  const change = (action: () => void) => { action(); setPage(0); };
  return <section className="cafe-quick-compare" aria-label="빠른 음료 비교">
    <div className="cafe-quick-chips" role="group" aria-label="비교 범위">
      <button aria-pressed={scope === 'nearby'} onClick={() => chooseScope('nearby')}>내 주변</button>
      <button aria-pressed={scope === 'all'} onClick={() => chooseScope('all')}>전체</button>
    </div>
    <div className="cafe-quick-chips" role="group" aria-label="빠른 정렬">{rankingOptions.map(item => <button key={item.key} aria-pressed={ranking === item.key} onClick={() => change(() => setRanking(item.key))}>{item.label}</button>)}</div>
    {!scope ? <p className="cafe-note">내 주변 또는 전체를 선택하고, 마실 메뉴를 눌러 비교하세요.</p> : <>
      <label className="cafe-quick-search">메뉴 찾기<input type="search" value={menuSearch} placeholder="다른 메뉴 이름" onChange={event => setMenuSearch(event.target.value)} /></label>
      <nav className="cafe-quick-chips" aria-label="비교할 메뉴">{[...new Set([...(menuSearch ? [] : ['아메리카노', '카페라떼', '바닐라라떼']), ...(names.data ?? []).map(name => name.drinkName)])].slice(0, menuSearch ? 20 : 5).map(name => <button key={name} aria-pressed={menu === name} onClick={() => change(() => setMenu(name))}>{name}</button>)}</nav>
      {names.isError && <p role="alert">메뉴를 불러오지 못했습니다. <button onClick={() => void names.refetch()}>다시 시도</button></p>}
      <details className="cafe-quick-filters"><summary>추가 조건 · 온도 · 카페인 · 브랜드</summary>
        <div className="cafe-quick-chips" role="group" aria-label="빠른 온도">{['', 'ICE', 'HOT'].map(value => <button key={value} aria-pressed={temperature === value} onClick={() => change(() => setTemperature(value))}>{value || '전체 온도'}</button>)}</div>
        <div className="cafe-quick-chips" role="group" aria-label="빠른 카페인 조건">{([{ value: undefined, label: '전체 카페인' }, { value: 'zero', label: '공식 0mg' }, { value: 'decaf', label: '디카페인' }] as const).map(item => <button key={item.label} aria-pressed={caffeine === item.value} onClick={() => change(() => setCaffeine(item.value))}>{item.label}</button>)}</div>
        <p className="cafe-note">디카페인에는 카페인이 남을 수 있습니다.</p>
        <div className="cafe-quick-chips" role="group" aria-label="빠른 브랜드 보기"><button aria-pressed={!brand.length} onClick={() => change(() => setBrand([]))}>전체 브랜드</button>{comparison.data?.map(item => <button key={item.brandSlug} aria-pressed={brand.includes(item.brandSlug)} onClick={() => change(() => setBrand(brand.includes(item.brandSlug) ? [] : [item.brandSlug]))}>{item.brandName}</button>)}</div>
      </details>
      {scope === 'nearby' ? !nearbyEnabled ? <p role="status">주변 매장 정보를 준비하고 있습니다. <button onClick={() => chooseScope('all')}>{menu || '음료'} 전체에서 비교</button></p> : <>
        {menu && comparison.isPending && <p role="status">비교 음료를 불러오는 중…</p>}
        {comparison.isError && <p role="alert">비교 음료를 불러오지 못했습니다. <button onClick={() => void comparison.refetch()}>다시 시도</button><button onClick={() => chooseScope('all')}>선택 메뉴 전국 비교</button></p>}
        <CafeNearby filters={nearbyFilters} drinkName={menu || undefined} initialSelection={selection} quickRanking={ranking} selectionReady={!!menu && comparison.isSuccess} close={() => chooseScope('all')} />
      </> : !menu ? <p role="status">비교할 메뉴를 선택해 주세요.</p> : <>
        <h2>{menu} · {option.label}</h2><p className="cafe-note">{option.basis === '100ml' ? '100ml당 농도' : '공식 1회 제공량'} 기준 · 기본 레시피 · 매장 판매 미확인</p>
        {drinks.isPending ? <p role="status">음료를 불러오는 중…</p> : drinks.isError ? <p role="alert">음료를 불러오지 못했습니다. <button onClick={() => void drinks.refetch()}>다시 시도</button></p> : !drinks.data?.content.length ? <p role="status">조건에 맞는 음료가 없습니다. <button onClick={() => change(() => { setCaffeine(undefined); setTemperature(''); setBrand([]); })}>추가 조건 초기화</button><button onClick={() => void drinks.refetch()}>다시 시도</button></p> : <>
          <p role="status">현재 {drinks.data.content.length}행 / 전체 {drinks.data.totalElements}행</p>
          <ol className="cafe-quick-rows" aria-label="빠른 음료 순위">{drinks.data.content.map((drink, index) => { const metric = cafeMetric(drink, option.metric, option.basis); return <li key={drink.drinkKey}>
            <div className="cafe-quick-row"><span>{page * 20 + index + 1}</span><div><strong>{drink.brandName}</strong><p>{drink.menuName}</p><small>{drink.temperature ?? '온도 미표시'} · {volumeLabel(drink)}</small></div><div className="cafe-quick-value"><strong>{metric.amount}</strong><small>{metric.unit} {metric.status}</small></div></div>
            <details><summary>상세 영양정보 · 출처</summary><p>{(['sugar', 'caffeine', 'kcal'] as const).map(key => { const value = cafeMetric(drink, key, option.basis); return `${({ sugar: '당류', caffeine: '카페인', kcal: '열량' })[key]} ${value.amount}${value.unit ?? ''} ${value.status ?? ''}`; }).join(' · ')}</p><CafeSources drink={drink} /><Link to={`/cafe/drinks/${drink.drinkKey}?basis=${option.basis}`}>음료 상세</Link></details>
          </li>; })}</ol>
          <nav className="cafe-pagination" aria-label="빠른 비교 페이지"><button disabled={!page} onClick={() => setPage(value => value - 1)}>이전</button><span>{page + 1} 페이지</span><button disabled={(page + 1) * 20 >= drinks.data.totalElements} onClick={() => setPage(value => value + 1)}>다음</button></nav>
        </>}
      </>}
    </>}
  </section>;
}
