import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import CafeSheet from './CafeSheet';
import { cafeMenuName, recipeSize } from './cafeView';
import { cafeExtremaMarkLimit, comparisonMetrics, type cafeComparison } from './cafeComparison';
import { formatCafeNumber, metricNames, metricUnits } from './cafeView';

export default function CafeComparisonSummary({ collapsible = false, hideBrand = false, comparison, basis, showMax, onShowMax, scope, total, temperatureRows, countLabel = '메뉴' }: { /** 목록 위에 놓일 때는 세 수치만 보이고, 누르면 레시피 이름과 비교 기준이 펼쳐진다. */ collapsible?: boolean; hideBrand?: boolean; countLabel?: '메뉴' | '레시피'; temperatureRows?: ReturnType<typeof cafeComparison>['rows']; comparison: ReturnType<typeof cafeComparison>; basis: 'serving' | '100ml'; showMax: boolean; onShowMax: (value: boolean) => void; scope: string; total: number }) {
  const location = useLocation();
  // 펼쳐 둔 것은 쪽을 넘기거나 기준을 바꿔 목록이 다시 그려져도 이 탭에서는 유지한다.
  const [expanded, setExpandedState] = useState(() => { if (!collapsible) return true; try { return sessionStorage.getItem('cafe:summary-open') === 'true'; } catch { return false; } });
  const setExpanded = (value: boolean) => { setExpandedState(value); try { sessionStorage.setItem('cafe:summary-open', String(value)); } catch { /* 보관하지 못해도 화면은 그대로 동작한다. */ } };
  const [selected, setSelected] = useState<{ label: string; rows: ReturnType<typeof cafeComparison>['rows'] } | null>(null);
  const recipeName = (row: ReturnType<typeof cafeComparison>['rows'][number]) => [hideBrand ? undefined : row.brandName, cafeMenuName(row), row.temperature ?? '온도 미표시', recipeSize({ ...row, servingBasis: null })].filter(Boolean).join(' · ');
  const names = (rows: ReturnType<typeof cafeComparison>['rows']) => `${rows[0] ? recipeName(rows[0]) : ''}${rows.length > 1 ? ` 외 ${rows.length - 1}개 레시피` : ''}`;
  const optionRows = temperatureRows ?? comparison.rows;
  const temperatures = ['ICE', 'HOT'].map(temperature => `${temperature} ${optionRows.filter(row => row.temperature === temperature).length}개`);
  const other = optionRows.filter(row => row.temperature !== 'ICE' && row.temperature !== 'HOT').length;
  return <section className={`cafe-comparison-summary${expanded ? '' : ' cafe-comparison-summary--compact'}`} aria-label="선택 레시피 영양 요약">
    <header className="cafe-summary-heading"><h2>영양정보 한눈에 보기</h2><small>현재 조건의 {countLabel} {total}개</small>{collapsible && <button type="button" className="cafe-summary-expand" aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>{expanded ? '접기' : '자세히'}</button>}</header>
    {expanded && <p className="cafe-note cafe-comparison-scope">{scope} · {basis === '100ml' ? '100ml' : '1회 제공량'} 기준<br />{temperatureRows && `온도 옵션 ${optionRows.length}개 · `}{temperatures.join(' · ')}{other ? ` · 기타·온도 미표시 ${other}개` : ''}</p>}
    <div className="cafe-summary-grid">{comparisonMetrics.map(metric => {
      const result = comparison.metrics[metric];
      return <div className={`cafe-summary-metric cafe-metric-cell--${metric}`} key={metric}><h3>{metricNames[metric]} {result.known >= 2 ? '최저' : '확인 수치'}</h3>
        {result.min === null ? <strong>공개 수치 없음</strong> : <><strong>{formatCafeNumber(result.min)} <small>{metricUnits[metric]}</small></strong>{expanded && <><button type="button" className="cafe-extrema-recipes" onClick={() => setSelected({ label: `${metricNames[metric]} ${result.known >= 2 ? '최저' : '확인 수치'} 레시피`, rows: result.minima })}>{names(result.minima)} ›</button><small className="cafe-summary-comparison-status">{result.known === 1 ? '수치가 1개뿐이라 비교하지 않음' : result.minima.length > 1 ? `공동 최저 ${result.minima.length}개 레시피` : ''}</small></>}</>}
        {expanded && <small className="cafe-summary-known">수치 확인 {result.known} / {total}개</small>}
        {expanded && showMax && result.known >= 2 && <div className="cafe-summary-max"><h3>{metricNames[metric]} 최고</h3><strong>{formatCafeNumber(result.max!)} <small>{metricUnits[metric]}</small></strong><button type="button" className="cafe-extrema-recipes" onClick={() => setSelected({ label: `${metricNames[metric]} 최고 레시피`, rows: result.maxima })}>{names(result.maxima)} ›</button><small>{result.maxima.length > 1 ? `공동 최고 ${result.maxima.length}개 레시피` : ''}</small></div>}
      </div>;
    })}</div>
    {expanded && <details className="cafe-summary-context"><summary>비교 기준 · 최고 수치</summary><label className="cafe-summary-toggle"><input type="checkbox" checked={showMax} onChange={event => onShowMax(event.target.checked)} />최고 수치도 보기</label>
    <p className="cafe-note">{temperatureRows ? "같은 제공량과 세 수치가 확인된 HOT/ICE는 한 메뉴로 비교합니다." : "온도·사이즈가 다른 레시피도 각각 비교합니다."} 미공개·미확정 수치는 항목별 비교에서 제외합니다. 수치가 2개 이상 확인되어야 최저·최고를 표시합니다. 공동 최저·최고가 {cafeExtremaMarkLimit}개를 넘거나 수치가 모두 같으면 카드에는 표시하지 않고 여기에만 적습니다. 100ml는 확인된 용량이 있는 레시피만 비교합니다.</p></details>}
    {selected && <CafeSheet title={selected.label} close={() => setSelected(null)}><p>{selected.rows.length}개 레시피 · {basis === '100ml' ? '100ml' : '1회 제공량'} 기준</p><ul className="cafe-extrema-list">{selected.rows.map(row => <li key={row.drinkKey}><Link to={`/cafe/drinks/${row.drinkKey}?basis=${basis}`} state={{ returnTo: location.pathname + location.search }}>{recipeName(row)} ›</Link></li>)}</ul></CafeSheet>}
  </section>;
}
