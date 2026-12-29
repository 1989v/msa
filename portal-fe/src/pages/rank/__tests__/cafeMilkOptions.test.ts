import { describe, expect, it } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import { hasVerifiedAlternativeMilk, cafeKnownMilkLabel, cafeMilkAvailabilityLabel, unavailableMilkRecipe } from '../cafeMilkOptions';
import { cafeMetricValue } from '../cafeView';
const drink = { kcal: 0, sugarG: 0, caffeineMg: 0, caffeineStatus: 'ZERO', sodiumMg: 0, priceKrw: 4500, cupVolumeMl: 360, volumeMl: 360, volumeSource: 'ROW', milkOptions: { status: 'verified', options: ['oat'], sourceUrl: 'https://example.com', checkedAt: '2026-12-06' } } as CafeDrink;
describe('official milk evidence', () => {
  it('requires a verified alternative rather than a native milk name, allergen or unknown recipe', () => {
    expect(hasVerifiedAlternativeMilk(drink)).toBe(true);
    expect(hasVerifiedAlternativeMilk(drink, 'oat')).toBe(true);
    expect(hasVerifiedAlternativeMilk(drink, 'soy')).toBe(false);
    expect(hasVerifiedAlternativeMilk({ ...drink, milkOptions: { ...drink.milkOptions!, options: ['low-fat'] } })).toBe(false);
    expect(hasVerifiedAlternativeMilk({ ...drink, milkOptions: { ...drink.milkOptions!, options: ['low-fat', 'soy'] } }, 'soy')).toBe(true);
    expect(cafeMilkAvailabilityLabel(drink)).toBe('오트 변경 가능');
    expect(cafeMilkAvailabilityLabel({ ...drink, milkOptions: { ...drink.milkOptions!, options: ['low-fat', 'lactose-free', 'oat'] } })).toBe('락토프리·오트 변경 가능');
    expect(cafeMilkAvailabilityLabel({ ...drink, milkOptions: { ...drink.milkOptions!, status: 'native', nativeMilk: 'oat' } })).toContain('기본 레시피');
    expect(hasVerifiedAlternativeMilk({ ...drink, milkOptions: undefined, menuName: '오트라떼', allergens: '우유' })).toBe(false);
    expect(hasVerifiedAlternativeMilk({ ...drink, milkOptions: { ...drink.milkOptions!, status: 'native' } })).toBe(false);
    expect(hasVerifiedAlternativeMilk({ ...drink, milkOptions: { ...drink.milkOptions!, status: 'unavailable' } })).toBe(false);
  });
  it('leaves the milk label off a result card while the official source says nothing', () => {
    expect(cafeKnownMilkLabel({ ...drink, milkOptions: undefined })).toBeNull();
    expect(cafeKnownMilkLabel({ ...drink, milkOptions: null })).toBeNull();
    expect(cafeKnownMilkLabel(drink)).toBe('오트 변경 가능');
    expect(cafeKnownMilkLabel({ ...drink, milkOptions: { ...drink.milkOptions!, status: 'unavailable' } })).toBe('대체 우유 변경 불가 확인');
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
