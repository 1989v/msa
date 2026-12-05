import { Crown } from 'lucide-react';
import { comparisonMetrics, type cafeComparison } from './cafeComparison';
import type { CafeDrink } from '../../api/rankingApi';
import { formatCafeNumber, metricNames, metricUnits } from './cafeView';

export default function CafeComparisonSummary({ comparison, basis, showMax, onShowMax, scope, total }: { comparison: ReturnType<typeof cafeComparison>; basis: 'serving' | '100ml'; showMax: boolean; onShowMax: (value: boolean) => void; scope: string; total: number }) {
  const names = (rows: CafeDrink[]) => `${rows[0]?.brandName} · ${rows[0]?.menuName}${rows.length > 1 ? ` 외 ${rows.length - 1}개` : ''}`;
  return <section className="cafe-comparison-summary" aria-label="선택 레시피 영양 요약">
    <header className="cafe-summary-heading"><Crown size={20} aria-hidden="true" /><h3>최저 영양정보 한눈에 보기</h3><small>현재 조건의 메뉴 {total}개</small></header>
    <div className="cafe-summary-grid">{comparisonMetrics.map(metric => {
      const result = comparison.metrics[metric];
      return <div className={`cafe-summary-metric cafe-metric-cell--${metric}`} key={metric}><h4>{metricNames[metric]} 최저</h4>
        {result.min === null ? <strong>공개 수치 없음</strong> : <><strong>{formatCafeNumber(result.min)} <small>{metricUnits[metric]}</small></strong><p title={names(result.minima)}>{result.minima[0]?.brandName}{result.minima.length > 1 ? ` 외 ${result.minima.length - 1}개` : ''}</p><small>{result.known === 1 ? '확인된 수치 1개 · 단독 비교' : result.minima.length > 1 ? `공동 최저 ${result.minima.length}개` : ''}</small></>}
        <small>수치 확인 {result.known} / {total}개</small>
        {showMax && <div className="cafe-summary-max"><h4>{metricNames[metric]} 최고</h4>{result.max === null ? <strong>공개 수치 없음</strong> : <><strong>{formatCafeNumber(result.max)} <small>{metricUnits[metric]}</small></strong><p>{names(result.maxima)}</p><small>{result.known === 1 ? '확인된 수치 1개 · 단독 비교' : result.maxima.length > 1 ? `공동 최고 ${result.maxima.length}개` : ''}</small></>}</div>}
      </div>;
    })}</div>
    <details className="cafe-summary-context"><summary>비교 기준 · 최고 수치</summary><p className="cafe-note">{scope} · {basis === '100ml' ? '100ml' : '1회 제공량'} 기준</p><label className="cafe-summary-toggle"><input type="checkbox" checked={showMax} onChange={event => onShowMax(event.target.checked)} />최고 수치도 보기</label>
    <p className="cafe-note">미공개·미확정 수치는 항목별 비교에서 제외합니다. 100ml는 확인된 용량이 있는 레시피만 비교합니다.</p></details>
  </section>;
}
