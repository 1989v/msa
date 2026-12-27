import { expect, it } from 'vitest';
import { withheldCafeBrand } from '../cafeWithheldBrands';

const brand = (brandSlug: string) => ({ brandSlug, brandName: brandSlug, count: 1, sourceUrls: [], checkedAt: '2026-01-01' });

it('names a withheld brand from the query or the brand filter', () => {
  expect(withheldCafeBrand('스타벅스 아메리카노', undefined, [brand('mega')])).toBe('스타벅스');
  expect(withheldCafeBrand(undefined, ['yogerpresso'], [brand('mega')])).toBe('요거프레소');
  expect(withheldCafeBrand('아메리카노', undefined, [brand('mega')])).toBeUndefined();
});
it('stays quiet when the brand is published or the brand list is unknown', () => {
  expect(withheldCafeBrand('스타벅스', undefined, [brand('starbucks')])).toBeUndefined();
  expect(withheldCafeBrand('스타벅스', undefined, undefined)).toBeUndefined();
});
