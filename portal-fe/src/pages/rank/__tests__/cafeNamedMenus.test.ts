import { expect, it } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import { namedCatalogueMatch } from '../cafeNamedMenus';

const row = { brandSlug: 'starbucks', menuName: '(Tall) ICE 제주 말차 라떼', temperature: 'ICE', sizeLabel: 'Tall', drinkGroup: '말차·녹차라떼' } as CafeDrink;
it('removes only declared temperature and size decorations while retaining the exact menu identity', () => {
  expect(namedCatalogueMatch(row, 'starbucks', '제주말차라떼', {})).toBe(true);
  expect(namedCatalogueMatch({ ...row, menuName: '아이스 제주 말차 라떼' }, 'starbucks', '제주말차라떼', {})).toBe(true);
  for (const menuName of ['제주 바닐라 말차 라떼', '제주 말차 초코 라떼', '제주 녹차 라떼', '(Grande) ICE 제주 말차 라떼']) {
    expect(namedCatalogueMatch({ ...row, menuName }, 'starbucks', '제주 말차 라떼', {})).toBe(false);
  }
  expect(namedCatalogueMatch({ ...row, brandSlug: 'other' }, 'starbucks', '제주 말차 라떼', {})).toBe(false);
  expect(namedCatalogueMatch({ ...row, menuName: 'Ice Cream Latte' }, 'starbucks', 'Cream Latte', {})).toBe(false);
});
it('requires base temperature, size and group constraints to match and rejects customized nutrient constraints', () => {
  expect(namedCatalogueMatch(row, 'starbucks', '제주 말차 라떼', { temperature: 'ICE', sizeLabel: 'Tall', group: ['말차·녹차라떼'] })).toBe(true);
  for (const filters of [{ temperature: 'HOT' }, { sizeLabel: 'Grande' }, { group: '초코' }, { maxSugar: 0 }, { maxKcal: 0 }, { maxCaffeine: 0 }, { caffeine: 'zero' as const }, { caffeineStatus: ['ZERO' as const] }]) {
    expect(namedCatalogueMatch(row, 'starbucks', '제주 말차 라떼', filters)).toBe(false);
  }
});
