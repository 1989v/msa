import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import type { CafeDrink } from '../../api/rankingApi';
import CafeSheet from './CafeSheet';
import CafeComparisonSummary from './CafeComparisonSummary';
import { cafeComparison, cafeTradeoffGroups, compareCafeMetric, comparisonMetrics } from './cafeComparison';
import { cafeMetric, cafeMetricValue, metricNames, volumeLabel } from './cafeView';
import { useCafeFavorites } from './cafeFavorites';
import { cafeMilkAvailabilityLabel } from './cafeMilkOptions';
import { useCafeComparisonSelection, toggleCafeComparisonSelection, clearCafeComparisonSelection, useCafeComparisonSelectionBasis, setCafeComparisonSelectionBasis } from './cafeCompareSelectionStore';
import './CafeCompareSelection.css';

export function CafeCompareToggle({ drink, basis = "serving" }: { drink: CafeDrink; basis?: 'serving' | '100ml' }) {
  const rows = useCafeComparisonSelection();
  const active = rows.some(row => row.drinkKey === drink.drinkKey);
  return <button type="button" className="cafe-compare-toggle" aria-pressed={active} disabled={!active && rows.length >= 4} aria-label={`${drink.brandName} ${drink.menuName} ${drink.temperature ?? ''} ${drink.sizeLabel ?? ''} 비교${active ? ' 해제' : ' 선택'}`} onClick={() => toggleCafeComparisonSelection(drink, basis)}>{active ? '비교 선택됨' : rows.length >= 4 ? '최대 4개 선택됨' : '비교 담기'}</button>;
}
export function CafeComparisonTray() {
  const rows = useCafeComparisonSelection();
  const basis = useCafeComparisonSelectionBasis();
  const [showMax, setShowMax] = useState(false);
  if (!rows.length) return null;
  return <NonemptyCafeComparisonTray rows={rows} basis={basis} showMax={showMax} onShowMax={setShowMax} />;
}

function NonemptyCafeComparisonTray({ rows, basis, showMax, onShowMax }: {
  rows: CafeDrink[];
  basis: 'serving' | '100ml';
  showMax: boolean;
  onShowMax: (value: boolean) => void;
}) {
  const location = useLocation();
  const [open, setOpen] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const favorites = useCafeFavorites();
  const comparison = cafeComparison(rows, basis);
  const fronts = open ? cafeTradeoffGroups(rows, basis, comparisonMetrics) : null;
  return <><aside className={`cafe-compare-tray${expanded ? '' : ' cafe-compare-tray--compact'}`} aria-label="음료 비교함">
    <span role="status">비교 {rows.length}/4개{rows.length < 2 ? ' · 1개 더 골라주세요' : ''}</span>
    {expanded && <ul className="cafe-compare-tray-picks" aria-label="비교할 음료">
      {rows.map(drink => <li key={drink.drinkKey}>
        <span><strong>{drink.brandName} · {drink.menuName}</strong><small>{drink.temperature ?? '온도 미표시'} · {volumeLabel(drink)}</small></span>
        <button type="button" aria-label={`${drink.brandName} ${drink.menuName} ${drink.temperature ?? '온도 미표시'} ${volumeLabel(drink)} 비교함에서 빼기`} onClick={() => toggleCafeComparisonSelection(drink)}>빼기</button>
      </li>)}
    </ul>}
    <button type="button" disabled={rows.length < 2} onClick={() => { setOpen(true); }}>선택 음료 비교</button>
    <button type="button" aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>{expanded ? '접기' : '담은 음료 보기'}</button>
    {expanded && <button type="button" onClick={() => { clearCafeComparisonSelection(); setOpen(false); }}>선택 비우기</button>}
  </aside>
    {open && <CafeSheet className="cafe-comparison-sheet" title="선택 음료 비교" close={() => setOpen(false)}>
      <label className="cafe-pick-basis">비교 기준<select aria-label="선택 음료 비교 기준" value={basis} onChange={event => setCafeComparisonSelectionBasis(event.target.value as typeof basis)}><option value="serving">1회 제공량</option><option value="100ml">100ml</option></select></label>
      <table className="cafe-pick-nutrition" aria-label="선택 음료 영양소별 비교">
        <thead><tr><th scope="col">영양소</th>{rows.map(drink => <th scope="col" key={drink.drinkKey}>{drink.brandName} · {drink.menuName}<small>{drink.temperature ?? '온도 미표시'} · {volumeLabel(drink)}</small></th>)}</tr></thead>
        <tbody>{comparisonMetrics.map(metric => <tr key={metric}><th scope="row">{metricNames[metric]}</th>{rows.map(drink => { const value = cafeMetric(drink, metric, basis); return <td key={drink.drinkKey}>{value.amount}{value.unit}{value.status && <small>{value.status}</small>}</td>; })}</tr>)}</tbody>
      </table>
      <CafeComparisonSummary comparison={comparison} basis={basis} showMax={showMax} onShowMax={onShowMax} scope="직접 선택한 레시피만 비교 · 검색·페이지와 별도" total={rows.length} />
      <div className="cafe-pick-list">{rows.map(drink => <article className="cafe-pick-row" key={drink.drinkKey}>
        <h3>{drink.brandName} · {drink.menuName}</h3><p>{drink.temperature ?? '온도 미표시'} · {volumeLabel(drink)}</p>
        <dl>{comparisonMetrics.map(metric => {
          const value = cafeMetric(drink, metric, basis);
          const known = comparison.metrics[metric].known;
          const numeric = cafeMetricValue(drink, metric, basis);
          const rank = numeric === null || known < 2 ? null : 1 + rows.filter(other => cafeMetricValue(other, metric, basis) !== null && compareCafeMetric(other, drink, metric, basis) < 0).length;
          const ties = rank === null ? 0 : rows.filter(other => cafeMetricValue(other, metric, basis) !== null && compareCafeMetric(other, drink, metric, basis) === 0).length;
          return <div key={metric}><dt>{metricNames[metric]}</dt><dd>{value.amount}{value.unit} {value.status}<small>{rank === null ? '순위 없음' : `선택 ${known}개 중 ${ties > 1 ? '공동 ' : ''}${rank}위 · 낮은 순`}</small></dd></div>;
        })}<div><dt>공식 대체 우유 옵션</dt><dd>{cafeMilkAvailabilityLabel(drink)}<small>기본 레시피 수치 · 옵션 변경값 아님</small><small>소스·토핑 등에 우유가 포함될 수 있습니다.</small></dd></div><div><dt>가격</dt><dd>{drink.priceKrw == null ? '미공개' : `${drink.priceKrw.toLocaleString('ko-KR')}원`}{drink.priceNote && <small>{drink.priceNote}</small>}</dd></div></dl>
        <div className="cafe-pick-actions"><CafeCompareToggle drink={drink} /><button type="button" aria-pressed={favorites.saved.includes(drink.drinkKey)} onClick={() => favorites.toggle(drink.drinkKey)}>{favorites.saved.includes(drink.drinkKey) ? '찜 해제' : '찜하기'}</button><Link to={`/cafe/drinks/${drink.drinkKey}?basis=${basis}`} state={{ returnTo: location.pathname + location.search }} onClick={() => setOpen(false)}>상세 · 공식 출처</Link></div>
      </article>)}</div>
      <details className="cafe-tradeoff"><summary>세 영양소 함께 비교</summary><p className="cafe-note">선택한 레시피 중 세 수치가 모두 확인된 항목만 비교합니다. 다른 항목보다 세 수치 모두 낮거나 같고 하나 이상 더 낮은 레시피가 있으면 다음 그룹입니다. 그룹 안에서는 우열을 정하지 않습니다.</p>{fronts?.groups.map((group, index) => <p key={index}>공동 후보 그룹 {index + 1} · {group.map(row => `${row.brandName} ${row.menuName} ${row.temperature ?? ''}`).join(' / ')}</p>)}{!!fronts?.incomplete.length && <p>자료 부족 · 그룹 제외 {fronts.incomplete.length}개</p>}</details>
      <p className="cafe-note">순위와 최저·최고는 이 비교함 안의 공식 레시피 수치 기준입니다. 우유·시럽 등 주문 변경값은 포함하지 않습니다. {rows.length < 2 ? '비교할 음료를 한 개 더 선택해 주세요.' : ''}</p>
    </CafeSheet>}
  </>;
}
