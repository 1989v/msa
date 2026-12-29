import { useQuery } from '@tanstack/react-query';
import { fetchCafeSharedDrinkNames } from '../../api/rankingApi';
import { CAFE_INDEX_MIN_BRANDS, cafeRelatedDrinkNames } from '../../seo/copy.mjs';

/** 음료 비교 화면 아래에서 다른 음료의 비교 주소로 잇는다. 여러 카페가 함께 파는 음료만 주소가 있다. */
export default function CafeRelatedDrinks({ drinkName }: { drinkName: string }) {
  const names = useQuery({ queryKey: ['cafe', 'shared-names', CAFE_INDEX_MIN_BRANDS], queryFn: () => fetchCafeSharedDrinkNames(CAFE_INDEX_MIN_BRANDS), staleTime: 300000, retry: false });
  const related = cafeRelatedDrinkNames(drinkName, names.data ?? []);
  if (!related.length) return null;
  return <section className="cafe-related-drinks" aria-labelledby="cafe-related-drinks-title">
    <h2 id="cafe-related-drinks-title">다른 음료 비교</h2>
    <nav aria-labelledby="cafe-related-drinks-title">{related.map(name => <a key={name} href={`/cafe/drink/${encodeURIComponent(name)}`}>{name}</a>)}</nav>
  </section>;
}
