import type { HTMLAttributes, ReactNode } from 'react';
import type { CafeDrink } from '../../api/rankingApi';
import { CafeCup } from './CafeArt';
import { cafeMetric, metricNames } from './cafeView';

/** One visual structure for verified, native and named-only menu cards. Evidence stays with its owner. */
export default function CafeCompactCard({ identity, controls, metrics, drink, menuName, before, children, article = false, className = '', ...props }: Omit<HTMLAttributes<HTMLElement>, 'children'> & {
  identity: ReactNode; controls?: ReactNode; metrics: ReactNode; drink?: CafeDrink | null; menuName?: string;
  before?: ReactNode; children: ReactNode; article?: boolean;
}) {
  const Tag = article ? 'article' : 'div';
  return <Tag {...props} className={`cafe-compact-brand ${className}`}>
    {before}
    <div role="row" className="cafe-compact-row">
      {identity}
      {controls && <span className="cafe-card-variant-control">{controls}</span>}
      <span className="cafe-compact-art" aria-hidden="true"><CafeCup name={menuName ?? drink?.menuName ?? ''} group={drink?.drinkGroup} /></span>
      {metrics}
    </div>
    {children}
  </Tag>;
}

/** Unranked menu metrics never receive substitution extrema or inferred nutrition. */
export function CafeCompactMenuMetrics({ drink, basis }: { drink?: CafeDrink; basis: 'serving' | '100ml' }) {
  return (['sugar', 'caffeine', 'kcal'] as const).map(metric => {
    const value = drink ? cafeMetric(drink, metric, basis) : null;
    return <span role="cell" key={metric} className={`cafe-compact-metric cafe-metric-cell--${metric}`}>
      <span className="cafe-metric-label">{metricNames[metric]}</span>
      <span className="cafe-metric" aria-label={`${metricNames[metric]} ${value?.amount ?? '미확인'}${value?.unit ?? ''}${basis === '100ml' ? ' / 100ml' : ''} ${value?.status ?? ''}`}>
        <span className="cafe-metric-amount"><b>{value?.amount ?? '미확인'}</b>{value?.unit && <small>{value.unit}</small>}</span>
        {value?.status && ' '}{value?.status && <small className="cafe-caffeine-state">{value.status}</small>}
      </span>
    </span>;
  });
}
