import { expect, it } from 'vitest';
import { surveyOnlyCoverage, withheldCafeBrand } from '../cafeWithheldBrands';

const PUBLIC = 'https://www.data.go.kr/data/15127578/openapi.do';
const brand = (brandSlug: string, brandName = brandSlug, sourceUrls: string[] = []) => ({ brandSlug, brandName, count: 1, sourceUrls, checkedAt: '2026-01-01' });

it('names a withheld brand from the query or the brand filter', () => {
  expect(withheldCafeBrand('스타벅스 아메리카노', undefined, [brand('mega')])).toBe('스타벅스');
  expect(withheldCafeBrand(undefined, ['yogerpresso'], [brand('mega')])).toBe('요거프레소');
  expect(withheldCafeBrand('아메리카노', undefined, [brand('mega')])).toBeUndefined();
});
it('stays quiet when the brand is published or the brand list is unknown', () => {
  expect(withheldCafeBrand('스타벅스', undefined, [brand('starbucks')])).toBeUndefined();
  expect(withheldCafeBrand('스타벅스', undefined, undefined)).toBeUndefined();
});
it('tells a visitor asking for a survey-only brand how old the public survey is', () => {
  const rows = [{ brandSlug: 'starbucks', notes: '자료 기준일 2022-06-24' }, { brandSlug: 'hollys', notes: '자료 기준일 2025-03-10' }, { brandSlug: 'mega', notes: null }];
  const published = [brand('starbucks', '스타벅스', [PUBLIC]), brand('hollys', '할리스', [PUBLIC]), brand('mega', '메가MGC커피', ['https://www.mega-mgccoffee.com/menu/'])];
  expect(surveyOnlyCoverage('스벅 라떼', undefined, published, rows)).toBe('스타벅스 메뉴는 식약처가 공개한 2022년 6월 자료만 보여 드립니다. 신메뉴나 최근에 바뀐 영양정보는 스타벅스 홈페이지에서 확인해 주세요.');
  expect(surveyOnlyCoverage('할리스 바닐라라떼', undefined, published, rows)).toContain('할리스 메뉴는 식약처가 공개한 2025년 3월 자료만');
  expect(surveyOnlyCoverage(undefined, ['starbucks'], published, [])).toContain('식약처가 공개한 자료만');
  expect(surveyOnlyCoverage(undefined, ['starbucks', 'hollys', 'mega'], published, rows)).toBe('스타벅스, 할리스 메뉴는 식약처가 공개한 자료만 보여 드립니다. 신메뉴나 최근에 바뀐 영양정보는 각 브랜드 홈페이지에서 확인해 주세요.');
});
it('stays quiet for brands with their own source and for searches that name no brand', () => {
  const rows = [{ brandSlug: 'starbucks', notes: '자료 기준일 2022-06-24' }];
  const published = [brand('starbucks', '스타벅스', [PUBLIC]), brand('mega', '메가MGC커피', ['https://www.mega-mgccoffee.com/menu/'])];
  expect(surveyOnlyCoverage('라떼', undefined, published, rows)).toBeUndefined();
  expect(surveyOnlyCoverage(undefined, ['mega'], published, rows)).toBeUndefined();
  expect(surveyOnlyCoverage('스타벅스', undefined, [brand('mega', '메가MGC커피', ['https://www.mega-mgccoffee.com/menu/'])], rows)).toBeUndefined();
  expect(surveyOnlyCoverage('스타벅스', undefined, [brand('starbucks', '스타벅스', [PUBLIC, 'https://www.starbucks.co.kr/menu/'])], rows)).toBeUndefined();
});
