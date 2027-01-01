import { renderHook } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { readCafeFilters, writeCafeFilters } from '../cafeUrl';
describe('cafe comparison URL state', () => {
  it('restores shared query, comparison group and repeated brands', () => {
    const filters = readCafeFilters(new URLSearchParams('q=아메리카노&group=AMERICANO&brand=a&brand=b&temperature=ICE&page=2'));
    expect(filters).toMatchObject({ q: '아메리카노', group: 'AMERICANO', brand: ['a', 'b'], temperature: 'ICE', page: 2 });
    expect(readCafeFilters(writeCafeFilters(filters))).toEqual(filters);
  });
  it('bounds malformed page, size and numeric filters', () => {
    expect(readCafeFilters(new URLSearchParams('page=-1&size=999&maxSugar=NaN&sort=bad'))).toMatchObject({ page: 0, size: 200, maxSugar: undefined, sort: undefined });
  });
});

it('round-trips basis, repeated caffeine states, page and legacy zero/decaf aliases', () => {
  const filters = readCafeFilters(new URLSearchParams('basis=100ml&caffeineStatus=ZERO&caffeineStatus=DECAF&page=3&size=20'));
  expect(filters).toMatchObject({ basis: '100ml', caffeineStatus: ['ZERO', 'DECAF'], page: 3, size: 20 });
  expect(readCafeFilters(writeCafeFilters(filters))).toEqual(filters);
  expect(readCafeFilters(new URLSearchParams('caffeine=zero')).caffeine).toBe('zero');
  expect(readCafeFilters(new URLSearchParams('caffeine=decaf')).caffeine).toBe('decaf');
  expect(readCafeFilters(new URLSearchParams('sort=sugarPer100ml')).basis).toBe('100ml');
  expect(readCafeFilters(new URLSearchParams()).size).toBe(20);
});


it('round trips calorie caps and exact source size labels and rejects nonfinite bounds', () => {
  const filters = readCafeFilters(new URLSearchParams('maxKcal=200&sizeLabel=Tall%28톨%29'));
  expect(filters).toMatchObject({ maxKcal: 200, sizeLabel: 'Tall(톨)' });
  expect(readCafeFilters(writeCafeFilters(filters))).toMatchObject({ maxKcal: 200, sizeLabel: 'Tall(톨)' });
  expect(readCafeFilters(new URLSearchParams('maxKcal=NaN')).maxKcal).toBeUndefined();
});

it('preserves multiple source groups as repeated URL parameters and keeps single-group links compatible', () => {
  const filters = readCafeFilters(new URLSearchParams('group=아메리카노&group=콜드브루'));
  expect(filters.group).toEqual(['아메리카노', '콜드브루']);
  expect(writeCafeFilters(filters).getAll('group')).toEqual(['아메리카노', '콜드브루']);
  expect(readCafeFilters(new URLSearchParams('group=라떼')).group).toBe('라떼');
});

it.each([
  ['coffee', ['아메리카노', '에스프레소', '콜드브루', '커피']],
  ['coffee-latte', ['라떼', '바닐라라떼', '카라멜마끼아또', '카페모카', '카푸치노']],
  ['non-coffee', ['말차·녹차라떼', '고구마라떼', '초코', '밀크티', '우유·요거트']],
  ['tea', ['티', '전통 음료']], ['ade', ['에이드', '탄산음료']], ['blended', ['스무디·프라페']], ['juice', ['주스']], ['etc', ['기타']],
])('expands category %s to exact source groups with no implicit name query', (slug, groups) => {
  const filters = readCafeFilters(new URLSearchParams(`category=${slug}&maxSugar=10`));
  expect(filters.group).toEqual(groups);
  expect(filters.q).toBeUndefined();
  const params = writeCafeFilters(filters);
  expect(params.getAll('category')).toEqual([slug]);
  expect(params.has('group')).toBe(false);
  expect(readCafeFilters(params)).toEqual(filters);
});

it('handles decaf, all, unknown categories and explicit legacy group precedence', () => {
  const decaf = readCafeFilters(new URLSearchParams('category=decaf&group=티'));
  expect(decaf).toMatchObject({ caffeine: 'decaf', group: undefined });
  expect(writeCafeFilters(decaf).has('caffeine')).toBe(false);
  expect(readCafeFilters(new URLSearchParams('category=all&group=티')).group).toBeUndefined();
  expect(readCafeFilters(new URLSearchParams('category=unknown&group=티')).group).toBe('티');
  expect(readCafeFilters(new URLSearchParams('category=tea&group=주스')).group).toEqual(['티', '전통 음료']);
  expect(writeCafeFilters({ ...decaf, caffeine: undefined }).has('category')).toBe(false);
  expect(writeCafeFilters({ ...readCafeFilters(new URLSearchParams('category=coffee')), group: undefined }).has('category')).toBe(false);
});

it('shares multiple selected brands and decaf without losing query, basis or temperature', () => {
  const filters = readCafeFilters(new URLSearchParams('q=바닐라+라떼&brand=a&brand=b&caffeine=decaf&basis=100ml&temperature=HOT'));
  const params = writeCafeFilters(filters);
  expect(params.getAll('brand')).toEqual(['a', 'b']);
  expect(readCafeFilters(params)).toMatchObject({ q: '바닐라 라떼', brand: ['a', 'b'], caffeine: 'decaf', basis: '100ml', temperature: 'HOT' });
  expect(writeCafeFilters({ ...filters, brand: [] }).has('brand')).toBe(false);
});

it('preserves the literal alias and opt-in related match through history URLs', () => {
  const filters = readCafeFilters(new URLSearchParams('q=녹차&match=related&includeRelated=true'));
  expect(filters).toMatchObject({ q: '녹차', match: 'related', includeRelated: true });
  expect(readCafeFilters(writeCafeFilters(filters))).toEqual(filters);
  expect(readCafeFilters(new URLSearchParams('match=garbage')).match).toBe('all');
});

it('retains lexicographic priorities in URL order and drops invalid or duplicate metrics', () => {
  const filters = readCafeFilters(new URLSearchParams('priorities=kcal:desc&priorities=sugar:asc&priorities=sugar:desc&priorities=distance:asc'));
  expect(filters.priorities).toEqual(['kcal:desc', 'sugar:desc', 'distance:asc']);
  expect(readCafeFilters(writeCafeFilters(filters)).priorities).toEqual(filters.priorities);
});

it('round trips typed milk filters and preserves legacy any-alternative links while rejecting low-fat and unknown types', () => {
  for (const type of ['lactose-free', 'soy', 'almond', 'oat']) {
    const typed = readCafeFilters(new URLSearchParams(`q=라떼&milkOption=${type}`));
    expect(typed.milkOption).toBe(type);
    expect(readCafeFilters(writeCafeFilters(typed)).milkOption).toBe(type);
  }
  expect(readCafeFilters(new URLSearchParams('verifiedAlternativeMilk=true'))).toMatchObject({ verifiedAlternativeMilk: true, milkOption: undefined });
  expect(readCafeFilters(new URLSearchParams('milkOption=low-fat')).milkOption).toBeUndefined();
  expect(readCafeFilters(new URLSearchParams('milkOption=brand-default')).milkOption).toBeUndefined();
});

it('leaves the values the reader fills in by itself out of the address and keeps every chosen one', () => {
  const filters = readCafeFilters(new URLSearchParams('q=초콜릿'));
  expect(writeCafeFilters(filters).toString()).toBe(new URLSearchParams({ q: '초콜릿' }).toString());
  expect(readCafeFilters(new URLSearchParams('match=all&includeRelated=false&direction=asc&q=초콜릿&basis=serving&page=0&size=20'))).toEqual(filters);
  const chosen = 'q=초콜릿&match=exact&includeRelated=true&basis=100ml&page=2&size=50&sort=sugar&direction=desc';
  expect(Object.fromEntries(writeCafeFilters(readCafeFilters(new URLSearchParams(chosen))))).toEqual(Object.fromEntries(new URLSearchParams(chosen)));
});

it('reads a search saved with the long address as the same search as the short one', async () => {
  const long = '/cafe?match=all&includeRelated=false&direction=asc&q=%EC%B4%88%EC%BD%9C%EB%A6%BF&basis=serving&page=0&size=20';
  const short = `/cafe?${writeCafeFilters(readCafeFilters(new URLSearchParams('q=초콜릿')))}`;
  localStorage.setItem('cafe.saved-searches.v1', JSON.stringify([{ query: '초콜릿', href: long }, { query: '라떼', href: '/cafe?q=latte&basis=100ml' }, { query: '초콜릿', href: short }]));
  vi.resetModules();
  try {
    const { useCafeSavedSearches } = await import('../cafeSavedSearches');
    expect(renderHook(() => useCafeSavedSearches()).result.current.saved).toEqual([{ query: '초콜릿', href: short }, { query: '라떼', href: '/cafe?q=latte&basis=100ml' }]);
  } finally { localStorage.removeItem('cafe.saved-searches.v1'); vi.resetModules(); }
});
