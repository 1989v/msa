import CafeCollection from './CafeCollection';
import type { CafeFilters } from '../../api/rankingApi';
import { cafeAlternativeMilkTypes, cafeMilkLabels, isCafeAlternativeMilk } from './cafeMilkOptions';

/** Filters the separately sourced native-milk and verified substitution sections. */
export default function CafeMilkFilter({ filters, update, nearby = false, grouped = false }: { grouped?: boolean; filters: CafeFilters; nearby?: boolean; update: (patch: Partial<CafeFilters>) => void }) {
  return <div className="cafe-milk-filter">
    <label>우유 종류<select aria-label="우유 종류" value={filters.milkOption ?? (filters.verifiedAlternativeMilk ? 'any' : '')} onChange={event => update({ milkOption: isCafeAlternativeMilk(event.target.value) ? event.target.value : undefined, verifiedAlternativeMilk: !!event.target.value || undefined })}>
      <option value="">조건 없음</option><option value="any">전체</option>
      {cafeAlternativeMilkTypes.map(type => <option key={type} value={type}>{cafeMilkLabels[type]}</option>)}
    </select></label>
    {(filters.verifiedAlternativeMilk || filters.milkOption) && <><small>기본 대체유 음료와 우유 변경 음료를 나눠 보여드립니다.</small><small>기본 레시피 영양정보입니다. 매장별 옵션과 재고는 확인되지 않았습니다.</small>{!grouped && <CafeCollection filters={filters} nearby={nearby} />}</>}
  </div>;
}
