import { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeDrinks, searchCafeNearby, type CafeLocation, type CafeDrink, type CafeFilters } from '../../api/rankingApi';
import { CafeBrandBadge } from './CafeArt';
import { cafeMetric, cafeMetricValue, metricNames, volumeLabel } from './cafeView';
import { cafeMilkLabels, isCafeAlternativeMilk } from './cafeMilkOptions';
import { cafeResultPositions, loadCafeCatalogue } from './cafeComparison';
import './CafeNativeMilkResults.css';

const recipeChoices = new Map<string, string>();

/** Fail closed when an older API ignores nativeMilkOnly. Substitution rows never qualify. */
function nativeMilkMatches(row: CafeDrink, filters: CafeFilters) {
  const milk = row.milkOptions;
  if (milk?.status !== 'native' || !milk.sourceUrl || !milk.checkedAt || !isCafeAlternativeMilk(milk.nativeMilk ?? null)) return false;
  if (filters.milkOption && milk.nativeMilk !== filters.milkOption) return false;
  if (filters.brand?.length && !filters.brand.includes(row.brandSlug)) return false;
  if (filters.temperature && row.temperature !== filters.temperature || filters.sizeLabel && row.sizeLabel !== filters.sizeLabel) return false;
  if (filters.group && !(Array.isArray(filters.group) ? filters.group : [filters.group]).includes(row.drinkGroup)) return false;
  if (filters.caffeineStatus?.length && !filters.caffeineStatus.includes(row.caffeineStatus)) return false;
  if (filters.caffeine && !(filters.caffeine === 'none' ? ['ZERO', 'DECAF'].includes(row.caffeineStatus) : filters.caffeine === 'zero' ? row.caffeineStatus === 'ZERO' : filters.caffeine === 'decaf' ? row.caffeineStatus === 'DECAF' : row.caffeineStatus !== 'UNDISCLOSED' && (row.caffeineMg ?? 0) > 0)) return false;
  return (['sugar', 'caffeine', 'kcal'] as const).every(metric => {
    const limit = { sugar: filters.maxSugar, caffeine: filters.maxCaffeine, kcal: filters.maxKcal }[metric];
    // API nutrient limits apply to one serving; basis changes the displayed quantities.
    const value = cafeMetricValue(row, metric, 'serving');
    return limit == null || value !== null && value <= limit;
  });
}

function NativeMenu({ recipes, basis, onOpen }: { recipes: CafeDrink[]; basis: 'serving' | '100ml'; onOpen?: () => void }) {
  const location = useLocation();
  const choiceKey = JSON.stringify([location.pathname, location.search, recipes[0].brandSlug, recipes[0].menuName, recipes[0].milkOptions?.nativeMilk]);
  const [selected, select] = useState(() => recipeChoices.get(choiceKey) ?? '');
  const row = recipes.find(recipe => recipe.drinkKey === selected) ?? recipes[0];
  const milk = row.milkOptions!;
  const returnTo = location.pathname + location.search;
  return <article className="cafe-official-drink-card cafe-native-menu">
    <h4>{row.menuName}</h4>
    <p>{cafeMilkLabels[milk.nativeMilk as keyof typeof cafeMilkLabels]} 기본 레시피</p>
    {recipes.length > 1 ? <label>크기·온도<select aria-label={`${row.brandName} ${row.menuName} 기본 우유 레시피 선택`} value={row.drinkKey} onChange={event => { recipeChoices.set(choiceKey, event.target.value); select(event.target.value); }}>
      {recipes.map(recipe => <option key={recipe.drinkKey} value={recipe.drinkKey}>{recipe.temperature ?? '온도 미표시'} · {volumeLabel(recipe)}{recipe.caffeineStatus === 'DECAF' ? ' · 디카페인' : ''}</option>)}
    </select></label> : <p>{row.temperature ?? '온도 미표시'} · {volumeLabel(row)}</p>}
    <p>{basis === '100ml' ? '100ml당' : '1회 제공량'} 기준</p>
    <dl>{(['sugar', 'caffeine', 'kcal'] as const).map(metric => { const value = cafeMetric(row, metric, basis); return <div key={metric}><dt>{metricNames[metric]}</dt><dd>{value.amount}{value.unit} {value.status}</dd></div>; })}</dl>
    <p className="cafe-native-allergens">{row.allergens ? `공식 알레르기 표시: ${row.allergens}` : '공식 알레르기 표시 자료가 없습니다.'}</p>
    {(row.officialSourceUrl ?? row.sourceUrl) !== milk.sourceUrl && <p><a href={row.officialSourceUrl ?? row.sourceUrl} target="_blank" rel="noreferrer">영양·알레르기 출처</a></p>}
    <p><a href={milk.sourceUrl} target="_blank" rel="noreferrer">{(row.officialSourceUrl ?? row.sourceUrl) === milk.sourceUrl ? '공식 출처' : '기본 우유 공식 출처'}</a> · 확인 {milk.checkedAt.slice(0, 10)}</p>
    <Link id={`native-${row.drinkKey}`} to={`/cafe/drinks/${encodeURIComponent(row.drinkKey)}?basis=${basis}`} state={{ returnTo }} onClick={() => { cafeResultPositions.set(returnTo, { scroll: window.scrollY, focus: `native-${row.drinkKey}` }); onOpen?.(); }}>{row.menuName} 레시피 상세 ›</Link>
  </article>;
}

/** Separate from substitution rankings. nearbyBrands is an exhaustive radius-scoped store facet, never a recipe facet. */
export default function CafeNativeMilkResults({ filters, nearby = false, nearbyBrands, nearbyStatus = 'pending', onOpen }: {
  filters: CafeFilters; nearby?: boolean; nearbyBrands?: string[]; nearbyStatus?: 'pending' | 'error' | 'success' | 'no-location'; onOpen?: () => void;
}) {
  const brands = nearby ? (nearbyBrands ?? []).filter(slug => !filters.brand?.length || filters.brand.includes(slug)).sort() : filters.brand;
  const request: CafeFilters = { ...filters, brand: brands, nativeMilkOnly: true, verifiedAlternativeMilk: undefined, grouped: true, page: 0, size: 200 };
  const ready = !nearby || nearbyStatus === 'success' && !!brands?.length;
  const query = useQuery({ queryKey: ['cafe', 'native-milk', request], queryFn: () => loadCafeCatalogue(request, fetchCafeDrinks), enabled: ready, staleTime: 300000, retry: false });
  const [shown, show] = useState({ identity: '', brand: '', menus: {} as Record<string, number> });
  const identity = JSON.stringify(request);
  const visible = shown.identity === identity ? shown : { identity, brand: '', menus: {} as Record<string, number> };
  const rows = [...new Map((ready ? query.data?.brandGroups?.flatMap(brand => brand.menus.flatMap(menu => menu.variants)) ?? query.data?.content ?? [] : []).filter(row => nativeMilkMatches(row, request)).map(row => [row.drinkKey, row])).values()];
  const groups = new Map<string, Map<string, CafeDrink[]>>();
  rows.forEach(row => { if (!groups.has(row.brandSlug)) groups.set(row.brandSlug, new Map()); const menus = groups.get(row.brandSlug)!; const key = JSON.stringify([row.menuName, row.milkOptions?.nativeMilk]); menus.set(key, [...(menus.get(key) ?? []), row]); });
  const count = [...groups.values()].reduce((sum, menus) => sum + menus.size, 0);
  return <section className="cafe-native-results" aria-label="기본 우유 음료" data-testid="cafe-native-milk-results">
    <h2 id="cafe-native-milk-heading" className="cafe-milk-destination" tabIndex={-1}>기본 대체유 음료</h2>
    <p className="cafe-note">기본 레시피에 해당 우유를 쓰는 메뉴입니다. 우유 변경 가능 음료와 따로 보여드립니다. 다른 재료에 우유가 포함될 수 있으니 알레르기 표시를 확인해 주세요.</p>
    {nearby && <p className="cafe-note">선택한 반경 안에 매장이 있는 브랜드의 공식 메뉴입니다. 매장별 판매 여부와 재고는 확인되지 않았습니다.</p>}
    {nearby && nearbyStatus === 'no-location' ? <p role="status">지역을 선택하면 주변 브랜드의 음료를 볼 수 있습니다.</p> : nearby && nearbyStatus === 'error' ? <p role="status">주변 브랜드를 불러오지 못했습니다.</p> : nearby && nearbyStatus === 'pending' || ready && query.isPending ? <p role="status">기본 우유 음료를 불러오는 중입니다.</p> : ready && query.isError ? <p role="status">기본 우유 음료를 불러오지 못했습니다.</p> : <>
      <p className="cafe-note">전체 {groups.size}개 브랜드 · 메뉴 {count}개 · 온도·크기별 레시피 {rows.length}개</p>
      {!rows.length && <p role="status">현재 조건에 맞는 기본 우유 음료 자료가 없습니다.</p>}
      {groups.size > 1 && <label className="cafe-native-brand-selector">브랜드<select aria-label="기본 대체유 음료 브랜드" value={groups.has(visible.brand) ? visible.brand : groups.keys().next().value ?? ''} onChange={event => show({ ...visible, brand: event.target.value })}>{[...groups].map(([slug, menus]) => <option key={slug} value={slug}>{[...menus.values()][0][0].brandName} · 메뉴 {menus.size}개</option>)}</select></label>}
      {[...groups].filter(([slug]) => slug === (groups.has(visible.brand) ? visible.brand : groups.keys().next().value)).map(([slug, menus]) => <section key={slug} className="cafe-native-brand" aria-label={`${[...menus.values()][0][0].brandName} 기본 우유 음료`}>
        <h3><CafeBrandBadge slug={slug} name={[...menus.values()][0][0].brandName} />{[...menus.values()][0][0].brandName}</h3>
        <div className="cafe-native-grid">{[...menus].slice(0, visible.menus[slug] ?? 3).map(([key, recipes]) => <NativeMenu key={key} recipes={recipes} basis={filters.basis ?? 'serving'} onOpen={onOpen} />)}</div>
        {menus.size > (visible.menus[slug] ?? 3) && <button type="button" onClick={() => show({ ...visible, menus: { ...visible.menus, [slug]: (visible.menus[slug] ?? 3) + 3 } })}>{[...menus.values()][0][0].brandName} 메뉴 더 보기</button>}
      </section>)}
    </>}
  </section>;
}

/** Store browsing deliberately omits drink/milk criteria and keeps the location out of query caches and URLs. */
export function CafeNearbyNativeMilkResults({ position, radiusKm, ...props }: {
  position: CafeLocation | null; radiusKm: number; filters: CafeFilters; onOpen?: () => void;
}) {
  const identity = JSON.stringify([position, radiusKm]);
  const [scope, setScope] = useState<{ identity: string; brands: string[]; status: 'success' | 'error' }>();
  useEffect(() => {
    if (!position) return;
    const abort = new AbortController();
    void searchCafeNearby({ location: position, radiusKm, browseStores: true, groupByBrand: true, page: 0, size: 50, basis: 'serving', sort: 'distance', direction: 'asc' }, abort.signal)
      .then(result => { if (!abort.signal.aborted) setScope({ identity, brands: result.brandCounts?.map(brand => brand.brandSlug) ?? [], status: 'success' }); })
      .catch(() => { if (!abort.signal.aborted) setScope({ identity, brands: [], status: 'error' }); });
    return () => abort.abort();
  }, [position, radiusKm, identity]);
  return <CafeNativeMilkResults {...props} nearby nearbyBrands={scope?.identity === identity ? scope.brands : undefined} nearbyStatus={!position ? 'no-location' : scope?.identity === identity ? scope.status : 'pending'} />;
}
