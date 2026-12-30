import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import CafeSheet from './CafeSheet';
import { cafeMenuName, recipeSize } from './cafeView';
import { comparisonMetrics, type cafeComparison } from './cafeComparison';
import { formatCafeNumber, metricNames, metricUnits } from './cafeView';

export default function CafeComparisonSummary({ hideBrand = false, comparison, basis, showMax, onShowMax, scope, total, temperatureRows, countLabel = '메뉴' }: { hideBrand?: boolean; countLabel?: '메뉴' | '레시피'; temperatureRows?: ReturnType<typeof cafeComparison>['rows']; comparison: ReturnType<typeof cafeComparison>; basis: 'serving' | '100ml'; showMax: boolean; onShowMax: (value: boolean) => void; scope: string; total: number }) {
  const location = useLocation();
  const [selected, setSelected] = useState<{ label: string; rows: ReturnType<typeof cafeComparison>['rows'] } | null>(null);
  const recipeName = (row: ReturnType<typeof cafeComparison>['rows'][number]) => [hideBrand ? undefined : row.brandName, cafeMenuName(row), row.temperature ?? '온도 미표시', recipeSize({ ...row, servingBasis: null })].filter(Boolean).join(' · ');
  const names = (rows: ReturnType<typeof cafeComparison>['rows']) => `${rows[0] ? recipeName(rows[0]) : ''}${rows.length > 1 ? ` 외 ${rows.length - 1}개 레시피` : ''}`;
  const optionRows = temperatureRows ?? comparison.rows;
  const temperatures = ['ICE', 'HOT'].map(temperature => `${temperature} ${optionRows.filter(row => row.temperature === temperature).length}개`);
  const other = optionRows.filter(row => row.temperature !== 'ICE' && row.temperature !== 'HOT').length;
  return <section className="cafe-comparison-summary" aria-label="선택 레시피 영양 요약">
    <header className="cafe-summary-heading"><h2>영양정보 한눈에 보기</h2><small>현재 조건의 {countLabel} {total}개</small></header>
    <p className="cafe-note cafe-comparison-scope">{scope} · {basis === '100ml' ? '100ml' : '1회 제공량'} 기준<br />{temperatureRows && `온도 옵션 ${optionRows.length}개 · `}{temperatures.join(' · ')}{other ? ` · 기타·온도 미표시 ${other}개` : ''}</p>
    <div className="cafe-summary-grid">{comparisonMetrics.map(metric => {
      const result = comparison.metrics[metric];
      return <div className={`cafe-summary-metric cafe-metric-cell--${metric}`} key={metric}><h3>{metricNames[metric]} {result.known >= 2 ? '최저' : '확인 수치'}</h3>
        {result.min === null ? <strong>공개 수치 없음</strong> : <><strong>{formatCafeNumber(result.min)} <small>{metricUnits[metric]}</small></strong><button type="button" className="cafe-extrema-recipes" onClick={() => setSelected({ label: `${metricNames[metric]} ${result.known >= 2 ? '최저' : '확인 수치'} 레시피`, rows: result.minima })}>{names(result.minima)} ›</button><small className="cafe-summary-comparison-status">{result.known === 1 ? '수치 1개 · 비교 부족' : result.minima.length > 1 ? `공동 최저 ${result.minima.length}개 레시피` : ''}</small></>}
        <small className="cafe-summary-known">수치 확인 {result.known} / {total}개</small>
        {showMax && result.known >= 2 && <div className="cafe-summary-max"><h3>{metricNames[metric]} 최고</h3><strong>{formatCafeNumber(result.max!)} <small>{metricUnits[metric]}</small></strong><button type="button" className="cafe-extrema-recipes" onClick={() => setSelected({ label: `${metricNames[metric]} 최고 레시피`, rows: result.maxima })}>{names(result.maxima)} ›</button><small>{result.maxima.length > 1 ? `공동 최고 ${result.maxima.length}개 레시피` : ''}</small></div>}
      </div>;
    })}</div>
    <details className="cafe-summary-context"><summary>비교 기준 · 최고 수치</summary><label className="cafe-summary-toggle"><input type="checkbox" checked={showMax} onChange={event => onShowMax(event.target.checked)} />최고 수치도 보기</label>
    <p className="cafe-note">{temperatureRows ? "같은 제공량과 세 수치가 확인된 HOT/ICE는 한 메뉴로 비교합니다." : "온도·사이즈가 다른 레시피도 각각 비교합니다."} 미공개·미확정 수치는 항목별 비교에서 제외합니다. 수치가 2개 이상 확인되어야 최저·최고를 표시합니다. 100ml는 확인된 용량이 있는 레시피만 비교합니다.</p></details>
    {selected && <CafeSheet title={selected.label} close={() => setSelected(null)}><p>{selected.rows.length}개 레시피 · {basis === '100ml' ? '100ml' : '1회 제공량'} 기준</p><ul className="cafe-extrema-list">{selected.rows.map(row => <li key={row.drinkKey}><Link to={`/cafe/drinks/${row.drinkKey}?basis=${basis}`} state={{ returnTo: location.pathname + location.search }}>{recipeName(row)} ›</Link></li>)}</ul></CafeSheet>}
  </section>;
}
