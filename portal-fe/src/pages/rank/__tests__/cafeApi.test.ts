import { afterEach, expect, it, vi } from 'vitest';
const { get } = vi.hoisted(() => ({ get: vi.fn() }));
vi.mock('axios', () => ({ default: { create: () => ({ get }) } }));
import { fetchCafeBrands, fetchCafeDrinks } from '../../../api/rankingApi';
import { readCafeFilters } from '../cafeUrl';

afterEach(() => get.mockReset());
it.each([
  ['coffee', ['아메리카노', '에스프레소', '콜드브루', '커피'], null],
  ['blended', ['스무디·프라페'], null],
  ['decaf', [], 'decaf'],
])('sends expanded %s API filters without UI category metadata', async (slug, groups, caffeine) => {
  get.mockResolvedValue({ data: { data: { content: [], totalElements: 0 } } });
  await fetchCafeDrinks(readCafeFilters(new URLSearchParams(`category=${slug}&maxSugar=10`)));
  // 조건은 주소에 실려 간다. 요청 도구에 따로 넘기는 조건 객체는 없다.
  expect(get.mock.calls[0][1]).toBeUndefined();
  const params = new URL(get.mock.calls[0][0] as string, 'https://example.test').searchParams;
  expect(params.has('category')).toBe(false);
  expect(params.getAll('group')).toEqual(groups);
  expect(params.get('caffeine')).toBe(caffeine);
  expect(params.get('maxSugar')).toBe('10');
});

it('lists brands by Korean name order whatever order the server sends', async () => {
  get.mockResolvedValue({ data: { data: [{ brandSlug: 'twosome', brandName: '투썸플레이스' }, { brandSlug: 'gongcha', brandName: '공차' }, { brandSlug: 'mega', brandName: '메가MGC커피' }] } });
  expect((await fetchCafeBrands()).map(brand => brand.brandName)).toEqual(['공차', '메가MGC커피', '투썸플레이스']);
});
