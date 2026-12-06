import { describe, expect, it } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import { cafeTemperatureCards } from '../cafeTemperatureCards';
const row = (drinkKey: string, temperature: 'HOT' | 'ICE', patch: Partial<CafeDrink> = {}) => ({ drinkKey, temperature, brandSlug: 'hollys', brandName: '할리스', menuName: '아메리카노', menuNameEn: 'Americano', sizeLabel: 'Regular', volumeMl: 354, cupVolumeMl: 354, volumeSource: 'ROW', kcal: 12, sugarG: 0, caffeineMg: 114, caffeineStatus: 'DISCLOSED', sourceUrl: `https://example.com/${drinkKey}`, ...patch } as CafeDrink);
const hot = row('hot', 'HOT'), ice = row('ice', 'ICE');
const groups = (a: CafeDrink, b: CafeDrink) => cafeTemperatureCards([a, b]);
describe('verified equivalent HOT/ICE result cards', () => {
  it('joins a non-adjacent pair before paging at its first sorted position, preserving each actual recipe and source', () => {
    const other = row('other', 'HOT', { brandSlug: 'other' });
    const cards = cafeTemperatureCards([hot, other, ice, hot]);
    expect(cards.map(card => card.representative.drinkKey)).toEqual(['hot', 'other']);
    expect(cards.slice(0, 1)[0].recipes).toEqual([hot, ice]);
    expect(cards[0].recipes[1]).toBe(ice);
    expect(groups(ice, hot)[0].key).toBe(cards[0].key);
    expect(cards[0].recipes[0].sourceUrl).not.toBe(cards[0].recipes[1].sourceUrl);
  });
  it('normalizes explicit size-prefixed and suffix temperature labels without merging aliases or ice cream ingredients', () => {
    for (const [a, b, size] of [
      ['아메리카노', '아이스 아메리카노', 'L'],
      ['(L) HOT 루이보스', '(L) ICED 루이보스', 'L'],
      ['(L) HOT 제로슈가 달달커피', '(L) ICED 제로슈가 달달커피', 'L'],
      ['아메리카노 HOT', '아메리카노 ICE', 'R'],
      ['아메리카노(HOT)', '아메리카노(ICED)', 'R'],
    ]) expect(groups(row('hot', 'HOT', { menuName: a, sizeLabel: size }), row('ice', 'ICE', { menuName: b, sizeLabel: size }))).toHaveLength(1);
    expect(groups(hot, { ...ice, menuName: '아이스크림 아메리카노' })).toHaveLength(2);
    expect(groups({ ...hot, menuName: 'Cream Latte' }, { ...ice, menuName: 'Ice Cream Latte' })).toHaveLength(2);
    expect(groups({ ...hot, menuName: '(L) Cream Latte', sizeLabel: 'L' }, { ...ice, menuName: '(L) Ice Cream Latte', sizeLabel: 'L' })).toHaveLength(2);
    expect(groups({ ...hot, menuName: '크림 라떼' }, { ...ice, menuName: '아이스 크림 라떼' })).toHaveLength(2);
    expect(groups(hot, { ...ice, menuName: '아메', drinkName: '아메리카노' })).toHaveLength(2);
    expect(groups(hot, { ...ice, menuName: '바닐라 아메리카노' })).toHaveLength(2);
  });
  it('retains identical raw multi-temperature serving text and safely normalizes Twosome published names and category', () => {
    const servingBasis = '음료 용량(컵사이즈) : (HOT) Regular - 355ml, Large - 473ml / (ICE) Regular - 414ml, Large - 473ml';
    expect(groups(row('hot', 'HOT', { sizeLabel: 'L', menuName: '아메리카노', menuNameEn: 'Americano', sourceCategory: 'COFFEE(HOT)', servingBasis }), row('ice', 'ICE', { sizeLabel: 'L', menuName: '아이스 아메리카노', menuNameEn: 'Iced Americano', sourceCategory: 'COFFEE(ICED)', servingBasis }))).toHaveLength(1);
  });
  it('accepts valid zero and matching verified servings when both size labels are absent, without requiring optional disclosures', () => {
    expect(groups(row('hot', 'HOT', { sizeLabel: null, kcal: 0, caffeineMg: 0, caffeineStatus: 'ZERO' }), row('ice', 'ICE', { sizeLabel: null, kcal: 0, caffeineMg: 0, caffeineStatus: 'ZERO' }))).toHaveLength(1);
    expect(groups(hot, { ...ice, menuNameEn: null })).toHaveLength(1);
  });
  it.each([
    { kcal: 12.00001 }, { sugarG: .00001 }, { caffeineMg: 114.00001 },
    { kcal: null }, { sugarG: null }, { caffeineMg: null }, { caffeineStatus: 'UNDISCLOSED' },
    { sodiumMg: 5 }, { carbsG: 1 }, { proteinG: 1 }, { fatG: 1 }, { satFatG: 1 },
    { volumeMl: 355, cupVolumeMl: 355 }, { volumeSource: 'BRAND_SIZE_TABLE' }, { volumeSource: 'WEIGHT_ESTIMATE' },
    { volumeMl: null }, { volumeMl: 0, cupVolumeMl: 0 }, { sizeLabel: 'L' },
    { notes: '바닐라 시럽 포함' }, { allergens: '우유' }, { priceNote: '옵션 포함' },
    { matchType: 'RELATED' }, { sourceCategory: 'LATTE' },
  ] as Partial<CafeDrink>[])('does not merge a conflicting, unverified or incomplete fact %j', patch => {
    const a = { ...hot, sourceCategory: 'COFFEE', matchType: 'EXACT' as const };
    expect(groups(a, { ...ice, sourceCategory: 'COFFEE', matchType: 'EXACT', ...patch })).toHaveLength(2);
  });
  it('rejects conflicting published prices and ingredient/milk options, duplicate temperatures and ambiguous groups', () => {
    expect(groups({ ...hot, priceKrw: 1000 }, { ...ice, priceKrw: 2000 })).toHaveLength(2);
    expect(groups(hot, { ...ice, milkOptions: { status: 'native', options: [], nativeMilk: 'oat', sourceUrl: 'https://example.com', checkedAt: '2026-12-07' } })).toHaveLength(2);
    expect(cafeTemperatureCards([hot, { ...hot, drinkKey: 'hot-second' }, ice])).toHaveLength(3);
    expect(cafeTemperatureCards([hot, { ...hot, drinkKey: 'hot-related', matchType: 'RELATED' }, ice])).toHaveLength(3);
    expect(groups(hot, { ...ice, temperature: 'HOT' })).toHaveLength(2);
    expect(cafeTemperatureCards([hot])).toHaveLength(1);
    expect(cafeTemperatureCards([ice])[0].recipes).toEqual([ice]);
  });
});
