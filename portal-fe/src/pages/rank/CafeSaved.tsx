import { useQueries } from '@tanstack/react-query';
import { fetchCafeDrink, type CafeDrink } from '../../api/rankingApi';
import { useCafeFavorites } from './cafeFavorites';
import CafeCompactRows from './CafeCompactRows';
export default function CafeSaved() {
  const { saved } = useCafeFavorites();
  const results = useQueries({ queries: saved.map(drinkKey=>({queryKey:['cafe','drink',drinkKey],queryFn:()=>fetchCafeDrink(drinkKey),retry:false})) });
  const drinks = results.flatMap(result=>result.data?[result.data]:[]);
  // Each saved recipe retains its own stable key, even within one brand.
  return <section className="cafe-saved" aria-label="찜한 음료"><h2>찜한 음료</h2><p className="cafe-note">찜은 이 기기에만 저장됩니다. 저장소를 사용할 수 없으면 현재 세션 동안 유지됩니다.</p>{!saved.length?<p>비교 카드의 ☆ 찜을 눌러 음료를 모아보세요.</p>:<>{results.some(result=>result.isPending)&&<p role="status">찜한 음료를 불러오는 중…</p>}{results.some(result=>result.isError)&&<p role="alert">일부 찜한 음료를 불러오지 못했습니다. <button onClick={()=>results.filter(result=>result.isError).forEach(result=>void result.refetch())}>다시 시도</button></p>}<CafeCompactRows rows={drinks} basis="serving" entries={drinks.map((drink:CafeDrink)=>({brandSlug:drink.drinkKey,brandName:drink.brandName,drink}))} /></>}</section>;
}
