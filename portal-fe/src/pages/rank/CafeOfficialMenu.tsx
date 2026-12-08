import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Heart } from 'lucide-react';
import type { CafeCollectionOption, CafeDrink } from '../../api/rankingApi';
import { CafeCollectionEvidence } from './CafeCollection';
import { volumeLabel } from './cafeView';
import { cafeResultPositions } from './cafeComparison';
import CafeCompactCard, { CafeCompactMenuMetrics } from './CafeCompactCard';
import { CafeCompareToggle } from './CafeCompareSelection';
import { useCafeFavorites } from './cafeFavorites';
import { CafeSources } from './CafeSources';

const choices = new Map<string, string>();

/** Base recipes deliberately stay outside substitution rankings and extrema. */
export default function CafeOfficialMenu({ brandSlug, brandName, option, recipes, basis, onOpen, status }: {
  brandSlug: string; brandName: string; option: CafeCollectionOption; recipes: CafeDrink[];
  basis: 'serving' | '100ml'; onOpen?: () => void; status?: 'pending' | 'error' | 'success';
}) {
  const location = useLocation();
  const identity = JSON.stringify([location.pathname, location.search, 'changed', brandSlug, option.menuName]);
  const [selected, select] = useState(() => choices.get(identity) ?? '');
  const row = recipes.find(recipe => recipe.drinkKey === selected) ?? recipes[0];
  const returnTo = location.pathname + location.search;
  const favorites = useCafeFavorites();
  const controls = row && recipes.length > 1 ? <label>크기·온도
    <select aria-label={`${row.brandName} ${option.menuName} 기본 레시피 선택`} value={row.drinkKey} onChange={event => { choices.set(identity, event.target.value); select(event.target.value); }}>
      {recipes.map(recipe => <option key={recipe.drinkKey} value={recipe.drinkKey}>{recipe.temperature ?? '온도 미표시'} · {volumeLabel(recipe)}</option>)}
    </select>
  </label> : null;
  return <CafeCompactCard article drink={row} menuName={option.menuName ?? undefined}
    before={row && <button className="cafe-card-favorite" type="button" aria-pressed={favorites.saved.includes(row.drinkKey)} aria-label={`${brandName} ${option.menuName} 찜${favorites.saved.includes(row.drinkKey) ? ' 해제' : ''}`} onClick={() => favorites.toggle(row.drinkKey)}><Heart size={23} fill={favorites.saved.includes(row.drinkKey) ? 'currentColor' : 'none'} /></button>}
    identity={<span role="rowheader" className="cafe-compact-identity"><span className="cafe-compact-name"><span><strong>{brandName}</strong><span>{option.menuName}</span>{row && <small>{row.temperature ?? '온도 미표시'} · {volumeLabel(row)}</small>}<small>메뉴 이름으로 확인된 우유 변경</small></span></span></span>}
    controls={controls} metrics={<CafeCompactMenuMetrics drink={row} basis={basis} />}>
    <div className="cafe-card-footer">
      {row && <>
        <p className="cafe-card-scope">{basis === '100ml' ? '100ml당' : '1회 제공량'} 기준 · 기본 레시피 영양정보</p>
        <CafeCompareToggle drink={row} basis={basis} />
        <div className="cafe-compact-actions"><details><summary>출처 · {row.checkedAt}</summary><CafeSources drink={row} /></details></div>
        <p className="cafe-card-scope">{row.allergens ? `공식 알레르기 표시: ${row.allergens}` : '공식 알레르기 표시 자료가 없습니다.'}</p>
        <Link id={`official-${row.drinkKey}`} to={`/cafe/drinks/${row.drinkKey}?basis=${basis}`} state={{ returnTo }} onClick={() => {
          cafeResultPositions.set(returnTo, { scroll: window.scrollY, focus: `official-${row.drinkKey}` }); onOpen?.();
        }}>{row.menuName} {row.temperature} 기본 레시피 상세 ›</Link>
      </>}
      {!row && <p className="cafe-card-scope">{status === 'pending' ? '기본 레시피 영양정보를 불러오는 중입니다.' : status === 'error' ? '기본 레시피 영양정보를 불러오지 못했습니다.' : '정확히 일치하는 기본 레시피 자료가 없습니다.'}</p>}
      <div className="cafe-card-scope"><CafeCollectionEvidence brandSlug={brandSlug} option={option} namedResult hideMenuName /></div>
      <p className="cafe-card-scope">우유 변경 후 영양정보와 온도·크기별 변경 가능 여부는 확인되지 않았습니다. 비교 순위와 최저값 집계에서 제외합니다.</p>
    </div>
  </CafeCompactCard>;
}
