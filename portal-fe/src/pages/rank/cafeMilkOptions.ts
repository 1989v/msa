import type { CafeDrink } from '../../api/rankingApi';

export type CafeMilkOption = 'low-fat' | 'lactose-free' | 'oat';
export const cafeMilkLabels: Record<CafeMilkOption, string> = { 'low-fat': '저지방', 'lactose-free': '락토프리', oat: '오트' };
/** Availability is attached by the server from an audited source-product + exact serving allowlist. */
export const getCafeMilkAvailability = (drink: CafeDrink) => drink.milkOptions;
export const hasVerifiedAlternativeMilk = (drink: CafeDrink): boolean => drink.milkOptions?.status === 'verified' && !!drink.milkOptions.options.length;
/** A custom drink has no nutrition/price until an exact official recipe is fetched. */
export function unavailableMilkRecipe(drink: CafeDrink): CafeDrink {
  return { ...drink, kcal: null, sugarG: null, caffeineMg: null, caffeineStatus: 'UNDISCLOSED', sodiumMg: null, carbsG: null, fatG: null, satFatG: null, proteinG: null, priceKrw: null, kcalPer100ml: null, sugarPer100ml: null, caffeinePer100ml: null, allergens: null, correctionEvidence: {} };
}
