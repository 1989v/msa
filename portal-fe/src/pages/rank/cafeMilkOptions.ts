import type { CafeAlternativeMilk, CafeDrink, CafeFilters } from '../../api/rankingApi';

export type CafeMilkOption = 'low-fat' | CafeAlternativeMilk;
export const cafeMilkLabels: Record<CafeMilkOption, string> = { 'low-fat': '저지방', 'lactose-free': '락토프리', soy: '두유', almond: '아몬드', oat: '오트' };
/** Availability is attached by the server from an audited source-product + exact serving allowlist. */
export const getCafeMilkAvailability = (drink: CafeDrink) => drink.milkOptions;
export const cafeAlternativeMilkTypes: readonly CafeAlternativeMilk[] = ['lactose-free', 'soy', 'almond', 'oat'];
export const isCafeAlternativeMilk = (value: string | null): value is CafeAlternativeMilk => cafeAlternativeMilkTypes.some(type => type === value);
export const hasVerifiedAlternativeMilk = (drink: CafeDrink, selected?: CafeAlternativeMilk): boolean => drink.milkOptions?.status === 'verified' && drink.milkOptions.options.some(option => isCafeAlternativeMilk(option) && (!selected || option === selected));
export const matchesCafeMilkFilter = (drink: CafeDrink, filters: CafeFilters) => !(filters.verifiedAlternativeMilk || filters.milkOption) || hasVerifiedAlternativeMilk(drink, filters.milkOption);
export function cafeMilkAvailabilityLabel(drink: CafeDrink): string {
  const milk = getCafeMilkAvailability(drink);
  if (hasVerifiedAlternativeMilk(drink)) return `${cafeAlternativeMilkTypes.filter(type => milk!.options.includes(type)).map(type => cafeMilkLabels[type]).join('·')} 변경 가능`;
  if (milk?.status === 'native') return `${cafeMilkLabels[milk.nativeMilk as CafeMilkOption] ?? '대체 우유'} 기본 레시피 · 변경 여부 미확인`;
  if (milk?.status === 'unavailable') return '대체 우유 변경 불가 확인';
  return '대체 우유 변경 여부 미확인';
}
/** The same label for result cards, left out while the official source says nothing about milk. */
export const cafeKnownMilkLabel = (drink: CafeDrink): string | null => getCafeMilkAvailability(drink) ? cafeMilkAvailabilityLabel(drink) : null;
export const cafeMilkEmptyMessage = (filters: CafeFilters, nearby = false) => `${nearby ? '선택한 주변 범위에서 ' : ''}${filters.milkOption ? cafeMilkLabels[filters.milkOption] : '대체 우유'} 변경에 대해 현재 조건의 온도·크기별 비교 자료가 없습니다.`;
/** A custom drink has no nutrition/price until an exact official recipe is fetched. */
export function unavailableMilkRecipe(drink: CafeDrink): CafeDrink {
  return { ...drink, kcal: null, sugarG: null, caffeineMg: null, caffeineStatus: 'UNDISCLOSED', sodiumMg: null, carbsG: null, fatG: null, satFatG: null, proteinG: null, priceKrw: null, kcalPer100ml: null, sugarPer100ml: null, caffeinePer100ml: null, allergens: null, correctionEvidence: {} };
}
