import type { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import type { CafeDrink } from '../../api/rankingApi';
import { CafeBrandBadge } from './CafeArt';
import { cafeMinimumRows, cafeResultPositions } from './cafeComparison';
import { cafeMetric, metricNames, metricUnits, type CafeMetric } from './cafeView';

const metrics: CafeMetric[] = ['sugar', 'caffeine', 'kcal'];
export interface CafeCompactEntry { brandSlug: string; brandName: string; drink: CafeDrink | null }
const variantLabel = (drink: CafeDrink) => [drink.temperature, drink.sizeLabel?.replace(/\([^)]*\)/g, '').trim(), drink.cupVolumeMl != null && Number.isFinite(drink.cupVolumeMl) && drink.cupVolumeMl > 0 ? `${drink.volumeSource === 'WEIGHT_ESTIMATE' ? '≈' : ''}${drink.cupVolumeMl}ml` : undefined, drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined].filter(Boolean).join(' · ') || '기본 · 용량 미표시';

/** The named comparison and nearby comparison share this exact table presentation. */
export default function CafeCompactRows({ rows, basis, identity, entries, minimumRows = rows, renderDetails, onOpen }: { rows: CafeDrink[]; basis: 'serving' | '100ml'; identity?: string; entries?: CafeCompactEntry[]; minimumRows?: CafeDrink[]; renderDetails?: (entry: CafeCompactEntry) => ReactNode; onOpen?: () => void }) {
  const location = useLocation();
  const returnTo = identity ?? location.pathname + location.search;
  const brands = entries ?? rows.map(drink => ({ brandSlug: drink.brandSlug, brandName: drink.brandName, drink }));
  return <div className="cafe-compact-table" role="table" aria-label={`카페별 영양정보 비교 · ${basis === 'serving' ? '1회 제공량' : '100ml당'} 기준`}>
    <div role="row" className="cafe-compact-head"><span role="columnheader">카페 / 메뉴<small>{basis === 'serving' ? '1회 제공량' : '100ml당'} 기준 · <span className="cafe-compact-min-legend" aria-hidden="true" />최저</small></span>{metrics.map(metric => <span role="columnheader" key={metric}>{metricNames[metric]}<small>({metricUnits[metric]})</small></span>)}</div>
    {brands.map(entry => { const drink = entry.drink; const details = renderDetails?.(entry); return <div role="rowgroup" className="cafe-compact-brand" key={entry.brandSlug}>
      <div role="row" className="cafe-compact-row">
        <span role="rowheader" className="cafe-compact-identity">{drink ? <Link className="cafe-compact-name" id={`drink-${drink.drinkKey}`} to={`/cafe/drinks/${drink.drinkKey}?basis=${basis}`} state={{ returnTo }} onClick={() => { onOpen?.(); cafeResultPositions.set(returnTo, { scroll: window.scrollY, focus: `drink-${drink.drinkKey}` }); }}><CafeBrandBadge slug={entry.brandSlug} name={entry.brandName} /><span><strong>{entry.brandName}</strong><span>{drink.drinkName || drink.menuName}</span><small>{variantLabel(drink)}</small></span></Link> : <span className="cafe-compact-name"><CafeBrandBadge slug={entry.brandSlug} name={entry.brandName} /><span><strong>{entry.brandName}</strong><span>음료 선택 필요</span></span></span>}</span>
        {metrics.map(metric => { const value = drink ? cafeMetric(drink, metric, basis) : null; return <span role="cell" key={metric} className={`cafe-compact-metric cafe-metric-cell--${metric}`}><span className="cafe-metric" aria-label={`${metricNames[metric]} ${value?.amount ?? '선택 필요'}${value?.unit ?? ''}${basis === '100ml' ? ' / 100ml' : ''} ${value?.status ?? ''}`}><b>{value?.amount ?? '선택 필요'}</b>{value?.unit && <small>{value.unit}</small>}{value?.status && <small className="cafe-caffeine-state">{value.status}</small>}</span>{drink && cafeMinimumRows(minimumRows, metric, basis).some(row => row.drinkKey === drink.drinkKey) && <span className="cafe-compact-min" role="img" aria-label={`${metricNames[metric]} 최저`} />}</span>; })}
      </div>
      {details && <div role="row" className="cafe-compact-secondary"><div role="cell" aria-colspan={4}>{details}</div></div>}
    </div>; })}
  </div>;
}
