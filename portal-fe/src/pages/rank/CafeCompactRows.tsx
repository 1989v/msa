import { useMemo, useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import type { CafeDrink } from '../../api/rankingApi';
import { CafeSources } from './CafeSources';
import { useCafeDesktop } from './useCafeDesktop';
import { useCafeFavorites } from './cafeFavorites';
import { Heart } from 'lucide-react';
import { CafeBrandBadge, CafeCup } from './CafeArt';
import { cafeComparison, cafeExtremaKeys, cafeTradeoffGroups, cafeResultPositions } from './cafeComparison';
import CafeComparisonSummary from './CafeComparisonSummary';
import { cafeMilkAvailabilityLabel } from './cafeMilkOptions';
import { cafeSearchMatchLabel } from './cafeSearchMatch';
import { CafeCompareToggle } from './CafeCompareSelection';
import { cafeMetric, volumeLabel, metricNames, type CafeMetric } from './cafeView';

const metrics: CafeMetric[] = ['sugar', 'caffeine', 'kcal'];
export interface CafeCompactEntry { brandSlug: string; brandName: string; drink: CafeDrink | null }
const variantLabel = (drink: CafeDrink) => [drink.temperature, volumeLabel(drink), drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined].filter(Boolean).join(' · ');

/** The named comparison and nearby comparison share this exact table presentation. */
export default function CafeCompactRows({ rows, basis, identity, entries, minimumRows = rows, scope = '현재 필터의 전체 레시피 · 전체 페이지', total, renderDetails, onOpen, beforeCards, collapseDetails = false, rankOffset = 0 }: { beforeCards?: ReactNode; collapseDetails?: boolean; rankOffset?: number; rows: CafeDrink[]; basis: 'serving' | '100ml'; identity?: string; entries?: CafeCompactEntry[]; minimumRows?: CafeDrink[]; scope?: string; total?: number; renderDetails?: (entry: CafeCompactEntry) => ReactNode; onOpen?: () => void }) {
  const desktop = useCafeDesktop();
  const location = useLocation();
  const [showMax, setMax] = useState(() => { try { return sessionStorage.getItem('cafe:show-max') === 'true'; } catch { return false; } });
  const setShowMax = (value: boolean) => { setMax(value); try { sessionStorage.setItem('cafe:show-max', String(value)); } catch { /* Optional display preference; no coordinates. */ } };
  const [tradeoff, setTradeoff] = useState(false);
  const comparison = useMemo(() => cafeComparison(minimumRows, basis), [minimumRows, basis]);
  const extrema = useMemo(() => cafeExtremaKeys(comparison), [comparison]);
  const fronts = useMemo(() => tradeoff ? cafeTradeoffGroups(comparison.rows.length > 200 ? rows : comparison.rows, basis, metrics) : null, [tradeoff, comparison, basis, rows]);
  const favorites = useCafeFavorites();
  const [sources, setSources] = useState<Record<string,boolean>>({});
  const returnTo = identity ?? location.pathname + location.search;
  const brands = entries ?? rows.map(drink => ({ brandSlug: drink.brandSlug, brandName: drink.brandName, drink }));
  return <>
    <CafeComparisonSummary comparison={comparison} basis={basis} showMax={showMax} onShowMax={setShowMax} scope={scope} total={total ?? comparison.rows.length} />
    {beforeCards}
    <div className="cafe-compact-table" role="table" aria-label={`카페별 영양정보 비교 · ${basis === 'serving' ? '1회 제공량' : '100ml당'} 기준`}>
    {desktop && <div className="cafe-desktop-table-head" role="row"><span role="columnheader">음료 · 선택 레시피</span>{metrics.map(metric => <span role="columnheader" key={metric}>{metricNames[metric]}</span>)}</div>}
    {brands.map((entry, index) => { const drink = entry.drink; const details = renderDetails?.(entry); return <div role="rowgroup" className="cafe-compact-brand" key={drink?.drinkKey ?? entry.brandSlug}>
      <span className="cafe-card-rank" aria-label={`표시 순서 ${rankOffset + index + 1}`}>{rankOffset + index + 1}</span>
      {drink && <button className="cafe-card-favorite" type="button" aria-pressed={favorites.saved.includes(drink.drinkKey)} aria-label={`${entry.brandName} ${drink.menuName} 찜${favorites.saved.includes(drink.drinkKey) ? ' 해제' : ''}`} onClick={() => favorites.toggle(drink.drinkKey)}><Heart size={23} fill={favorites.saved.includes(drink.drinkKey) ? 'currentColor' : 'none'} /></button>}
      <div role="row" className="cafe-compact-row">
        <span role="rowheader" className="cafe-compact-identity">{drink ? <Link className="cafe-compact-name" id={`drink-${drink.drinkKey}`} to={`/cafe/drinks/${drink.drinkKey}?basis=${basis}`} state={{ returnTo, comparisonDrinkKey:drink.drinkKey, comparisonBasis:basis, comparisonScope:scope, extrema:metrics.flatMap(metric => [...(extrema[metric].min.has(drink.drinkKey) ? [`${metricNames[metric]} 최저`] : []), ...(showMax && extrema[metric].max.has(drink.drinkKey) ? [`${metricNames[metric]} 최고`] : [])]) }} onClick={() => { onOpen?.(); cafeResultPositions.set(returnTo, { scroll: window.scrollY, focus: `drink-${drink.drinkKey}` }); }}><CafeBrandBadge slug={drink?.brandSlug ?? entry.brandSlug} name={entry.brandName} /><span><strong>{entry.brandName}</strong><span>{drink.menuName}</span><small>{variantLabel(drink)}</small><small className="cafe-milk-availability">{cafeMilkAvailabilityLabel(drink)}</small>{cafeSearchMatchLabel(drink) && <small className="cafe-match-reason">{cafeSearchMatchLabel(drink)}</small>}</span></Link> : <span className="cafe-compact-name"><CafeBrandBadge slug={entry.brandSlug} name={entry.brandName} /><span><strong>{entry.brandName}</strong><span>음료 선택 필요</span></span></span>}</span>
        <span className="cafe-compact-art" aria-hidden="true"><CafeCup name={drink?.menuName ?? ''} group={drink?.drinkGroup} /></span>
        {metrics.map(metric => { const value = drink ? cafeMetric(drink, metric, basis) : null; return <span role="cell" key={metric} className={`cafe-compact-metric cafe-metric-cell--${metric}`}><span className="cafe-metric-label">{metricNames[metric]}</span><span className="cafe-metric" aria-label={`${metricNames[metric]} ${value?.amount ?? '선택 필요'}${value?.unit ?? ''}${basis === '100ml' ? ' / 100ml' : ''} ${value?.status ?? ''}`}><b>{value?.amount ?? '선택 필요'}</b>{value?.unit && <small>{value.unit}</small>}{value?.status && <small className="cafe-caffeine-state">{value.status}</small>}</span>{drink && extrema[metric].min.has(drink.drinkKey) && <span className="cafe-compact-min" role="img" aria-label={`${metricNames[metric]} 최저`}>최저</span>}{drink && showMax && extrema[metric].max.has(drink.drinkKey) && <span className="cafe-compact-min" role="img" aria-label={`${metricNames[metric]} 최고`}>최고</span>}</span>; })}
      </div>
      {drink && <CafeCompareToggle drink={drink} basis={basis} />}
      {drink && <div className="cafe-compact-actions" role="row"><div role="cell" aria-colspan={4}><details open={!!sources[drink.drinkKey]} onToggle={event=>{const open=event.currentTarget.open;setSources(previous=>({...previous,[drink.drinkKey]:open}));}}><summary>출처 · {drink.checkedAt}</summary>{sources[drink.drinkKey] && <CafeSources drink={drink} />}</details></div></div>}
      {details && <div role="row" className={`cafe-compact-secondary ${!collapseDetails ? 'cafe-compact-secondary--expanded' : ''}`}><div role="cell" aria-colspan={4}>{collapseDetails ? <details><summary>메뉴 · 레시피 선택</summary>{details}</details> : details}</div></div>}
    </div>; })}
  </div>
    <details className="cafe-tradeoff" onToggle={event => setTradeoff(event.currentTarget.open)}><summary>세 영양소 함께 비교</summary>{comparison.rows.length > 200 && <p className="cafe-note">계산 범위: 현재 페이지 {rows.length}개 레시피. 전체 {comparison.rows.length}개의 지표별 최저·최고는 위 요약에서 확인할 수 있습니다. 직접 고른 최대 4개는 비교함에서 함께 비교하세요.</p>}<p className="cafe-note">세 수치가 모두 확인된 레시피에서 모두 낮거나 같고 하나 이상 더 낮은 다른 레시피가 없는 공동 후보를 묶습니다. 그룹 안에서는 우열을 정하지 않으며 수치가 같은 레시피도 함께 표시합니다. 점수와 종합 우승은 없습니다.</p>{fronts?.groups.map((group,index)=><p key={index}><strong>공동 후보 그룹 {index+1}</strong> · {group.map(row=>`${row.brandName} ${row.menuName}`).join(' / ')}</p>)}{!!fronts?.incomplete.length && <p>자료 부족 · 그룹 제외: {fronts.incomplete.map(row=>`${row.brandName} ${row.menuName}`).join(' / ')}</p>}{fronts && !fronts.groups.length && <p>세 수치가 모두 확인된 레시피가 없습니다.</p>}</details>
  </>;
}
