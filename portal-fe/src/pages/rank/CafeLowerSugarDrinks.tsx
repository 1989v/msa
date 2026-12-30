import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { fetchCafeDrinks, type CafeDrink } from '../../api/rankingApi';
import { cafeCategories } from './cafeCategories';
import { cafeMenuName, cafeMetricValue, formatCafeNumber, verifiedCafeVolume, volumeLabel } from './cafeView';

/** 훨씬 작은 컵을 「당류가 낮은 대안」으로 내밀지 않도록, 용량을 아는 음료끼리는 이 비율 이상일 때만 고른다. */
const MIN_VOLUME_RATIO = 0.8;

/**
 * 상세에서 같은 브랜드 · 같은 종류 묶음(커피 라떼, 티 등) 가운데 당류가 더 낮은 음료를 세 개까지 잇는다.
 * 당류를 비교할 수 없는 음료(미공개 · 확인 필요 · 여러 잔 분량)와 종류 묶음이 없는 음료에는 그리지 않는다.
 */
export default function CafeLowerSugarDrinks({ drink, basis }: { drink: CafeDrink; basis: 'serving' | '100ml' }) {
  const sugar = cafeMetricValue(drink, 'sugar', 'serving');
  const kind = cafeCategories.find(category => category.slug !== 'etc' && [category.filters.group ?? []].flat().includes(drink.drinkGroup));
  const comparable = sugar !== null && sugar > 0 && !!kind;
  const candidates = useQuery({
    queryKey: ['cafe', 'lower-sugar', drink.brandSlug, kind?.slug],
    queryFn: () => fetchCafeDrinks({ brand: [drink.brandSlug], group: kind!.filters.group, sort: 'sugar', direction: 'asc', page: 0, size: 200 }),
    staleTime: 300000,
    retry: false,
    enabled: comparable,
  });
  if (!comparable) return null;
  const seen = new Set([drink.drinkName ?? drink.menuName]);
  const lower: { row: CafeDrink; sugar: number }[] = [];
  for (const row of candidates.data?.content ?? []) {
    const value = cafeMetricValue(row, 'sugar', 'serving');
    const name = row.drinkName ?? row.menuName;
    if (value === null || value >= sugar || seen.has(name)) continue;
    if (drink.temperature && row.temperature && row.temperature !== drink.temperature) continue;
    // 디카페인을 보던 사람에게는 디카페인을, 아니면 일반 음료를 내민다.
    if ((row.caffeineStatus === 'DECAF') !== (drink.caffeineStatus === 'DECAF')) continue;
    if (verifiedCafeVolume(drink) && verifiedCafeVolume(row) && row.cupVolumeMl! < drink.cupVolumeMl! * MIN_VOLUME_RATIO) continue;
    seen.add(name);
    lower.push({ row, sugar: value });
    if (lower.length === 3) break;
  }
  if (!lower.length) return null;
  return <section className="cafe-lower-sugar" aria-labelledby="cafe-lower-sugar-title">
    <h2 id="cafe-lower-sugar-title">당류가 더 낮은 {drink.brandName} 음료</h2>
    <p className="cafe-note">같은 종류({kind!.label})에서 1회 제공량 기준으로 골랐습니다.</p>
    <ul>{lower.map(({ row, sugar: value }) => <li key={row.drinkKey}>
      <Link to={`/cafe/drinks/${row.drinkKey}?basis=${basis}`}>
        <span>{cafeMenuName(row)}<small>{[row.temperature, volumeLabel(row)].filter(Boolean).join(' · ')}</small></span>
        <strong>당류 {formatCafeNumber(value)}g</strong>
      </Link>
    </li>)}</ul>
  </section>;
}
