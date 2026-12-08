import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import type { CafeCollectionOption, CafeDrink } from '../../api/rankingApi';
import { CafeCollectionEvidence } from './CafeCollection';
import { cafeMetric, metricNames, volumeLabel } from './cafeView';
import { cafeResultPositions } from './cafeComparison';

const choices = new Map<string, string>();

/** Base recipes deliberately stay outside recipe rankings, extrema and comparison counts. */
export default function CafeOfficialMenu({ brandSlug, option, recipes, basis, onOpen, status }: {
  brandSlug: string; option: CafeCollectionOption; recipes: CafeDrink[];
  basis: 'serving' | '100ml'; onOpen?: () => void; status?: 'pending' | 'error' | 'success';
}) {
  const location = useLocation();
  const identity = JSON.stringify([location.pathname, location.search, brandSlug, option.menuName]);
  const [selected, select] = useState(() => choices.get(identity) ?? '');
  const row = recipes.find(recipe => recipe.drinkKey === selected) ?? recipes[0];
  const returnTo = location.pathname + location.search;
  return <article className="cafe-official-drink-card">
    <p className="cafe-note">메뉴 이름으로 확인된 우유 변경</p>
    <CafeCollectionEvidence brandSlug={brandSlug} option={option} namedResult />
    {row && <>
      <h3>기본 레시피</h3>
      {recipes.length > 1 ? <label>크기·온도
        <select aria-label={`${row.brandName} ${option.menuName} 기본 레시피 선택`} value={row.drinkKey} onChange={event => { choices.set(identity, event.target.value); select(event.target.value); }}>
          {recipes.map(recipe => <option key={recipe.drinkKey} value={recipe.drinkKey}>{recipe.temperature ?? '온도 미표시'} · {volumeLabel(recipe)}</option>)}
        </select>
      </label> : <p>{row.temperature ?? '온도 미표시'} · {volumeLabel(row)}</p>}
      <p>{basis === '100ml' ? '100ml당' : '1회 제공량'} 기준 · 기본 레시피 영양정보</p>
      <dl>{(['sugar', 'caffeine', 'kcal'] as const).map(metric => {
        const value = cafeMetric(row, metric, basis);
        return <div key={metric}><dt>{metricNames[metric]}</dt><dd>{value.amount}{value.unit} {value.status}</dd></div>;
      })}</dl>
      <Link id={`official-${row.drinkKey}`} to={`/cafe/drinks/${row.drinkKey}?basis=${basis}`} state={{ returnTo }} onClick={() => {
        cafeResultPositions.set(returnTo, { scroll: window.scrollY, focus: `official-${row.drinkKey}` }); onOpen?.();
      }}>{row.menuName} {row.temperature} 기본 레시피 상세 ›</Link>
    </>}
    {!row && <p className="cafe-note">{status === 'pending' ? '기본 레시피 영양정보를 불러오는 중입니다.' : status === 'error' ? '기본 레시피 영양정보를 불러오지 못했습니다.' : '정확히 일치하는 기본 레시피 자료가 없습니다.'}</p>}
    <p className="cafe-note">우유 변경 후 영양정보와 온도·크기별 변경 가능 여부는 확인되지 않았습니다. 비교 순위와 최저값 집계에서 제외합니다.</p>
  </article>;
}
