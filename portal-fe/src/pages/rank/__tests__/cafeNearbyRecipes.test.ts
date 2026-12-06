import { expect, it } from 'vitest';
import type { CafeDrink, CafeNearbyBranch } from '../../../api/rankingApi';
import { cafeNearbyRecipes } from '../cafeNearbyRecipes';
const drink = (drinkKey: string, brandSlug: string, sugarG = 10, kcal = 100) => ({ drinkKey, brandSlug, brandName: brandSlug, menuName: drinkKey, sugarG, kcal, caffeineMg: 30, caffeineStatus: 'DISCLOSED', cupVolumeMl: 300, volumeMl: 300, volumeSource: 'ROW' } as CafeDrink);
const branch = (brandSlug: string, distanceM: number) => ({ storeKey: brandSlug, brandSlug, distanceM } as CafeNearbyBranch);
const response = (rows: CafeDrink[], branches: CafeNearbyBranch[]) => ({ comparisonMetrics: rows, mapStores: branches, comparisonDrinks: rows.slice(0, 1), brandGroups: [{ brandSlug: 'a', brandName: 'A', selectedDrink: rows[0] ?? null, variants: rows.slice(0, 1), branches }] });
it('hydrates exact full nearby keys from canonical rows, preserving identity/order and omitting brands without branches', () => {
  const first = drink('first', 'a'), second = drink('second', 'a'), absent = drink('absent', 'b');
  const result = cafeNearbyRecipes([first, second, first, absent, drink('not-eligible', 'a')], response([first, second, absent], [branch('a', 20)]));
  expect(result.rows).toEqual([first, second]);
  expect(result.rows[1]).toBe(second);
});
it('uses full metrics beyond the capped full-drink payload and default brand variants', () => {
  const rows = Array.from({ length: 2003 }, (_, i) => drink(`key-${i}`, 'a'));
  const result = cafeNearbyRecipes(rows, response(rows, [branch('a', 20)]));
  expect(result.rows).toHaveLength(2003);
  expect(result.rows.at(-1)).toBe(rows.at(-1));
});
it('only applies distance when explicitly requested, including second and third priority positions', () => {
  const far = drink('far', 'far', 10, 50), near = drink('near', 'near', 10, 100), sugar = drink('sugar', 'far', 1, 200);
  const state = response([far, near, sugar], [branch('far', 100), branch('near', 10)]);
  expect(cafeNearbyRecipes([far, near, sugar], state).rows).toEqual([far, near, sugar]);
  expect(cafeNearbyRecipes([far, near, sugar], state, { nearbySort: 'distance' }).rows).toEqual([near, far, sugar]);
  expect(cafeNearbyRecipes([far, near, sugar], state, { priorities: ['sugar:asc', 'distance:asc', 'kcal:asc'] }).rows).toEqual([sugar, near, far]);
  expect(cafeNearbyRecipes([far, near, sugar], state, { priorities: ['sugar:asc', 'kcal:asc', 'distance:asc'] }).rows).toEqual([sugar, far, near]);
  const tiedFar = drink('tied-far', 'far', 10, 100);
  expect(cafeNearbyRecipes([tiedFar, near], response([tiedFar, near], [branch('far', 100), branch('near', 10)]), { priorities: ['sugar:asc', 'kcal:asc', 'distance:asc'] }).rows).toEqual([near, tiedFar]);
});
