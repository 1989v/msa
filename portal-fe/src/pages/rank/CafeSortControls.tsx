import type { CafeFilters } from '../../api/rankingApi';
import { metricNames } from './cafeView';

const nutrientOptions = (['sugar', 'caffeine', 'kcal'] as const).flatMap(metric =>
  (['asc', 'desc'] as const).map(direction => ({
    value: `${metric}:${direction}`,
    label: `${metricNames[metric]} ${direction === 'asc' ? '낮은' : '높은'} 순`,
  })),
);

/** URL-backed lexicographic order; distance is available only in nearby scope. */
export default function CafeSortControls({ filters, nearby, onChange }: {
  filters: CafeFilters;
  nearby: boolean;
  onChange: (patch: Partial<CafeFilters>) => void;
}) {
  const priorities = (filters.priorities ?? []).filter(value => nearby || !value.startsWith('distance:'));
  const defaultSort = filters.sort === 'sugarPer100ml' ? 'sugar' : filters.sort;
  const defaultPriority = defaultSort ? `${defaultSort}:${filters.direction ?? 'asc'}` : nearby ? 'distance:asc' : '';
  const selected = priorities.length ? priorities : defaultPriority ? [defaultPriority] : [];
  const options = nearby ? [{ value: 'distance:asc', label: '가까운 매장 순' }, ...nutrientOptions] : nutrientOptions;

  function apply(values: string[]) {
    const compact = values.filter(Boolean);
    const unique = compact.filter((value, index) => compact.findIndex(item => item.split(':')[0] === value.split(':')[0]) === index);
    const [metric, direction] = unique[0]?.split(':') ?? [];
    onChange({
      priorities: unique,
      nearbySort: metric === 'distance' ? 'distance' : undefined,
      sort: metric && metric !== 'distance' ? metric as CafeFilters['sort'] : undefined,
      direction: direction === 'desc' ? 'desc' : 'asc',
    });
  }
  function chooseFirst(value: string) {
    if (value === 'relevance') { apply([]); return; }
    const priority = value === 'distance' ? 'distance:asc' : value;
    apply([priority, ...selected.filter(item => item.split(':')[0] !== priority.split(':')[0])]);
  }
  function choosePriority(index: number, value: string) {
    const next = [...selected];
    if (value) next[Math.min(index, next.length)] = value;
    else next.splice(index, 1);
    apply(next);
  }
  const first = selected[0] === 'distance:asc' ? 'distance' : selected[0] ?? 'relevance';
  return <>
    <label>정렬<select aria-label="정렬" value={first} onChange={event => chooseFirst(event.target.value)}>
      {!nearby && <option value="relevance">검색 관련도 순</option>}
      {nearby && <option value="distance">가까운 매장 순</option>}
      {nutrientOptions.map(option => <option key={option.value} value={option.value}>{option.label}</option>)}
    </select></label>
    <details className="cafe-priority-controls"><summary>정렬 우선순위</summary>
      <p className="cafe-note">우선순위 1부터 비교하고 같은 수치일 때 다음 조건을 적용합니다. 미공개는 각 조건에서 마지막입니다. 모든 조건이 같으면 {nearby ? '거리·브랜드·지점' : '브랜드·레시피'} 순입니다.</p>
      {Array.from({ length: nearby ? 4 : 3 }, (_, index) => <label key={index}>
        우선순위 {index + 1}<select aria-label={`정렬 우선순위 ${index + 1}`} value={selected[index] ?? ''} onChange={event => choosePriority(index, event.target.value)}>
          <option value="">조건 없음</option>
          {options.map(option => <option key={option.value} value={option.value} disabled={selected.some((value, position) => position !== index && value.split(':')[0] === option.value.split(':')[0])}>{option.label}</option>)}
        </select>
      </label>)}
    </details>
  </>;
}
