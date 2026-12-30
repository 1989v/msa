import type { CafeDrink } from '../../api/rankingApi';
import { cafeMetricValue, formatCafeNumber } from './cafeView';

export const caffeineReferenceSource = 'https://www.mfds.go.kr/webzine/202406/202406.pdf#page=10';
export const sugarReferenceSource = 'https://www.kns.or.kr/fileroom/fileroom_view.asp?BoardID=Kdr&idx=167';
export default function CafeDailyReference({ drink }: { drink?: CafeDrink }) {
  const caffeine = drink ? cafeMetricValue(drink, 'caffeine', 'serving') : null;
  return <details className="cafe-daily-reference">
    <summary>{drink ? '한 잔과 하루 섭취 참고' : '하루 섭취 참고 · 공식 기준'}</summary>
    <p>성인 카페인 최대 일일섭취권고량은 400mg, 임산부는 300mg입니다. 섭취 목표가 아니며 다른 식품의 카페인도 합산합니다. <a href={caffeineReferenceSource} target="_blank" rel="noopener noreferrer">식약처 2024 자료 ↗</a></p>
    {drink && <p className="cafe-daily-caffeine">{drink.multiServing ? '여러 잔으로 나눠 마시는 제품이라 한 잔 기준 비율을 계산하지 않습니다.' : caffeine === null ? '이 선택의 카페인이 공개되지 않아 비율을 산출할 수 없습니다.' : `한 잔 전체 ${formatCafeNumber(caffeine)}mg · 성인 최대량의 ${formatCafeNumber(caffeine / 400 * 100)}% · 임산부 최대량의 ${formatCafeNumber(caffeine / 300 * 100)}%`}</p>}
    <p>2025 한국인 영양소 섭취기준은 첨가당을 총 에너지의 10% 이내로 제시합니다(2,000kcal 기준 50g). 메뉴의 ‘당류’는 총당류이므로 이 기준의 비율로 환산하지 않습니다. <a href={sugarReferenceSource} target="_blank" rel="noopener noreferrer">한국영양학회 2025 기준 ↗</a></p>
  </details>;
}
