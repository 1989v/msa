import CafeCollection from './CafeCollection';
import type { CafeFilters } from '../../api/rankingApi';
import { cafeAlternativeMilkTypes, cafeMilkLabels, isCafeAlternativeMilk } from './cafeMilkOptions';

/** Selects evidence-backed substitutions, not the drink's recipe or branch stock. */
export default function CafeMilkFilter({ filters, update, nearby = false, grouped = false }: { grouped?: boolean; filters: CafeFilters; nearby?: boolean; update: (patch: Partial<CafeFilters>) => void }) {
  return <div className="cafe-milk-filter">
    <label>대체 우유<select aria-label="대체 우유 변경 조건" value={filters.milkOption ?? (filters.verifiedAlternativeMilk ? 'any' : '')} onChange={event => update({ milkOption: isCafeAlternativeMilk(event.target.value) ? event.target.value : undefined, verifiedAlternativeMilk: !!event.target.value || undefined })}>
      <option value="">조건 없음</option><option value="any">변경 가능한 우유 전체</option>
      {cafeAlternativeMilkTypes.map(type => <option key={type} value={type}>{cafeMilkLabels[type]}로 변경 가능</option>)}
    </select></label>
    {(filters.verifiedAlternativeMilk || filters.milkOption) && <><small>기본 레시피 영양정보입니다. 매장별 옵션과 재고는 확인되지 않았습니다.</small>{!grouped && <CafeCollection filters={filters} nearby={nearby} />}</>}
  </div>;
}
