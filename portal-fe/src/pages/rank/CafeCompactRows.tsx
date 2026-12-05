import { useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import type { CafeDrink } from '../../api/rankingApi';
import { CafeSources } from './CafeSources';
import { useCafeFavorites } from './cafeFavorites';
import { CafeBrandBadge } from './CafeArt';
import { cafeMinimumRows, cafeResultPositions } from './cafeComparison';
import { cafeMetric, volumeLabel, metricNames, type CafeMetric } from './cafeView';

const metrics: CafeMetric[] = ['sugar', 'caffeine', 'kcal'];
export interface CafeCompactEntry { brandSlug: string; brandName: string; drink: CafeDrink | null }
const variantLabel = (drink: CafeDrink) => [drink.temperature, volumeLabel(drink), drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined].filter(Boolean).join(' · ');

/** The named comparison and nearby comparison share this exact table presentation. */
export default function CafeCompactRows({ rows, basis, identity, entries, minimumRows = rows, renderDetails, onOpen }: { rows: CafeDrink[]; basis: 'serving' | '100ml'; identity?: string; entries?: CafeCompactEntry[]; minimumRows?: CafeDrink[]; renderDetails?: (entry: CafeCompactEntry) => ReactNode; onOpen?: () => void }) {
  const location = useLocation();
  const favorites = useCafeFavorites();
  const [sources, setSources] = useState<Record<string,boolean>>({});
  const returnTo = identity ?? location.pathname + location.search;
  const brands = entries ?? rows.map(drink => ({ brandSlug: drink.brandSlug, brandName: drink.brandName, drink }));
  return <div className="cafe-compact-table" role="table" aria-label={`카페별 영양정보 비교 · ${basis === 'serving' ? '1회 제공량' : '100ml당'} 기준`}>
    {brands.map(entry => { const drink = entry.drink; const details = renderDetails?.(entry); return <div role="rowgroup" className="cafe-compact-brand" key={entry.brandSlug}>
      <div role="row" className="cafe-compact-row">
        <span role="rowheader" className="cafe-compact-identity">{drink ? <Link className="cafe-compact-name" id={`drink-${drink.drinkKey}`} to={`/cafe/drinks/${drink.drinkKey}?basis=${basis}`} state={{ returnTo }} onClick={() => { onOpen?.(); cafeResultPositions.set(returnTo, { scroll: window.scrollY, focus: `drink-${drink.drinkKey}` }); }}><CafeBrandBadge slug={drink?.brandSlug ?? entry.brandSlug} name={entry.brandName} /><span><strong>{entry.brandName}</strong><span>{drink.menuName}</span><small>{variantLabel(drink)}</small>{drink.matchType && <small>{drink.matchType==='EXACT'?'정확히 일치':drink.matchType==='SIMILAR'?'유사':'연관'}</small>}</span></Link> : <span className="cafe-compact-name"><CafeBrandBadge slug={entry.brandSlug} name={entry.brandName} /><span><strong>{entry.brandName}</strong><span>음료 선택 필요</span></span></span>}</span>
        {metrics.map(metric => { const value = drink ? cafeMetric(drink, metric, basis) : null; return <span role="cell" key={metric} className={`cafe-compact-metric cafe-metric-cell--${metric}`}><span className="cafe-metric-label">{metricNames[metric]}</span><span className="cafe-metric" aria-label={`${metricNames[metric]} ${value?.amount ?? '선택 필요'}${value?.unit ?? ''}${basis === '100ml' ? ' / 100ml' : ''} ${value?.status ?? ''}`}><b>{value?.amount ?? '선택 필요'}</b>{value?.unit && <small>{value.unit}</small>}{value?.status && <small className="cafe-caffeine-state">{value.status}</small>}</span>{drink && cafeMinimumRows(minimumRows, metric, basis).some(row => row.drinkKey === drink.drinkKey) && <span className="cafe-compact-min" role="img" aria-label={`${metricNames[metric]} 최저`}>최저</span>}</span>; })}
      </div>
      {drink && <div className="cafe-compact-actions" role="row"><div role="cell" aria-colspan={4}><button type="button" aria-pressed={favorites.saved.includes(drink.drinkKey)} aria-label={`${entry.brandName} ${drink.menuName} 찜${favorites.saved.includes(drink.drinkKey)?' 해제':''}`} onClick={()=>favorites.toggle(drink.drinkKey)}>{favorites.saved.includes(drink.drinkKey)?'★ 찜한 음료':'☆ 찜'}</button><details open={!!sources[drink.drinkKey]} onToggle={event=>{const open=event.currentTarget.open;setSources(previous=>({...previous,[drink.drinkKey]:open}));}}><summary>출처 · {drink.checkedAt}</summary>{sources[drink.drinkKey] && <CafeSources drink={drink} />}</details></div></div>}
      {details && <div role="row" className="cafe-compact-secondary"><div role="cell" aria-colspan={4}>{details}</div></div>}
    </div>; })}
  </div>;
}
