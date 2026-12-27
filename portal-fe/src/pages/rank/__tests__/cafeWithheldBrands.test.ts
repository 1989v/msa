import { expect, it } from 'vitest';
import { starbucksCoverage, withheldCafeBrand } from '../cafeWithheldBrands';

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
it('tells a visitor asking for Starbucks how old the public survey is', () => {
  const rows = [{ brandSlug: 'starbucks', notes: '자료 기준일 2022-06-24' }, { brandSlug: 'mega', notes: null }];
  expect(starbucksCoverage('스벅 라떼', undefined, [brand('starbucks')], rows)).toContain('2022년 6월 자료만');
  expect(starbucksCoverage(undefined, ['starbucks'], [brand('starbucks')], [])).toContain('식약처가 공개한 자료만');
  expect(starbucksCoverage('라떼', undefined, [brand('starbucks')], rows)).toBeUndefined();
  expect(starbucksCoverage('스타벅스', undefined, [brand('mega')], rows)).toBeUndefined();
});
