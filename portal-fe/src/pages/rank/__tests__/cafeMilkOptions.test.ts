import { describe, expect, it } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import { hasVerifiedAlternativeMilk, unavailableMilkRecipe } from '../cafeMilkOptions';
import { cafeMetricValue } from '../cafeView';
const drink = { kcal: 0, sugarG: 0, caffeineMg: 0, caffeineStatus: 'ZERO', sodiumMg: 0, priceKrw: 4500, cupVolumeMl: 360, volumeMl: 360, volumeSource: 'ROW', milkOptions: { status: 'verified', options: ['oat'], sourceUrl: 'https://example.com', checkedAt: '2026-12-06' } } as CafeDrink;
describe('official milk evidence', () => {
  it('requires a verified alternative rather than a native milk name, allergen or unknown recipe', () => {
    expect(hasVerifiedAlternativeMilk(drink)).toBe(true);
    expect(hasVerifiedAlternativeMilk({ ...drink, milkOptions: undefined, menuName: '오트라떼', allergens: '우유' })).toBe(false);
    expect(hasVerifiedAlternativeMilk({ ...drink, milkOptions: { ...drink.milkOptions!, status: 'native' } })).toBe(false);
    expect(hasVerifiedAlternativeMilk({ ...drink, milkOptions: { ...drink.milkOptions!, status: 'unavailable' } })).toBe(false);
  });
  it('never carries base zero nutrition or price into an unknown substitution', () => {
    const custom = unavailableMilkRecipe(drink);
    expect(custom.priceKrw).toBeNull();
    expect(custom.sodiumMg).toBeNull();
    for (const metric of ['sugar', 'caffeine', 'kcal'] as const) {
      expect(cafeMetricValue(custom, metric, 'serving')).toBeNull();
      expect(cafeMetricValue(custom, metric, '100ml')).toBeNull();
    }
  });
});
