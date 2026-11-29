import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';
import type { CafeDrink } from '../../api/rankingApi';
import { CafeBrandBadge, CafeCup } from './CafeArt';
import { CafeSources } from './CafeSources';
import { cafeMetric, metricNames, volumeLabel, type CafeMetric } from './cafeView';

interface CafeResultCardProps {
  drink: CafeDrink | null;
  brandSlug: string;
  brandName: string;
  metric: CafeMetric;
  basis: 'serving' | '100ml';
  rank?: number;
  fallbackMenuName?: string;
  children?: ReactNode;
}

/** One visual hierarchy for a brand recipe and its optional nearby branch context. */
export default function CafeResultCard({ drink, brandSlug, brandName, metric, basis, rank, fallbackMenuName, children }: CafeResultCardProps) {
  const primary = drink ? cafeMetric(drink, metric, basis) : null;
  return <article className="cafe-result-card cafe-ranking-card">
    <div className="cafe-card-art">
      {rank !== undefined && <span className="cafe-ranking-number" aria-label={`순위 ${rank}`}>{rank}</span>}
      <CafeCup name={drink?.menuName ?? fallbackMenuName ?? ''} group={drink?.drinkGroup} />
    </div>
    <div className="cafe-card-content">
      <div className="cafe-card-heading"><CafeBrandBadge slug={brandSlug} name={brandName} /><div><span>{brandName}</span><h3>{drink ? <Link to={`/cafe/drinks/${drink.drinkKey}?basis=${basis}`}>{drink.menuName}</Link> : '음료 선택 필요'}</h3></div></div>
      {drink && <p className="cafe-card-size">{drink.temperature ?? '온도 미표시'} · {volumeLabel(drink)}{drink.caffeineStatus === 'DECAF' ? ' · 디카페인' : ''}</p>}
      <div className={`cafe-ranking-primary cafe-ranking-primary--${metric}`} aria-label={`${metricNames[metric]} ${primary?.amount ?? '선택 필요'}${primary?.unit ?? ''}${basis === '100ml' ? ' / 100ml' : ''}`}>
        <span>{metricNames[metric]}<small>{basis === '100ml' ? '100ml당' : '1회 제공량'}</small></span>
        <div><strong>{primary?.amount ?? '선택 필요'}</strong>{primary?.unit && <small>{primary.unit}</small>}{primary?.status && <small>{primary.status}</small>}</div>
      </div>
    </div>
    {children && <div className="cafe-ranking-context">{children}</div>}
    {drink && <details className="cafe-ranking-details"><summary>상세 영양정보 · 출처</summary>
      <dl className="cafe-ranking-nutrition">{(['sugar', 'caffeine', 'kcal'] as const).map(key => { const value = cafeMetric(drink, key, basis); return <div key={key}><dt>{metricNames[key]}</dt><dd>{value.amount}{value.unit && ` ${value.unit}`}{value.status && ` · ${value.status}`}</dd></div>; })}</dl>
      <p className="cafe-note">{basis === '100ml' ? '100ml당' : '공식 1회 제공량'} 기준 · 기본 레시피 · 매장 판매 미확인</p>
      <CafeSources drink={drink} />
    </details>}
  </article>;
}
