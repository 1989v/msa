import type { CafeFilters, CaffeineStatus } from '../../api/rankingApi';
import { isCafeAlternativeMilk } from './cafeMilkOptions';
import { activeCafeCategory, cafeCategory } from './cafeCategories';

export function readCafeFilters(params: URLSearchParams): CafeFilters {
  const number = (key: string, max: number) => {
    const value = params.get(key);
    return value !== null && value.trim() !== '' && Number.isFinite(Number(value)) && Number(value) >= 0 ? Math.min(max, Number(value)) : undefined;
  };
  const sort = params.get('sort');
  const milkOption = params.get('milkOption');
  const category = cafeCategory(params.get('category'));
  const priorities = [...new Map(params.getAll('priorities').filter(value => /^((sugar|caffeine|kcal):(asc|desc)|distance:asc)$/.test(value)).map(value => [value.split(':')[0], value])).values()].slice(0,4);
  const [firstMetric, firstDirection] = priorities[0]?.split(':') ?? [];
  return {
    priorities,
    milkOption: isCafeAlternativeMilk(milkOption) ? milkOption : undefined,
    verifiedAlternativeMilk: params.get('verifiedAlternativeMilk') === 'true' || undefined,
    nearbySort: firstMetric === 'distance' || !firstMetric && params.get('nearbySort') === 'distance' ? 'distance' : undefined,
    match: ['exact', 'similar', 'related'].includes(params.get('match') ?? '') ? params.get('match') as CafeFilters['match'] : 'all',
    includeRelated: params.get('includeRelated') === 'true',
    direction: (firstDirection ?? params.get('direction')) === 'desc' ? 'desc' : 'asc',
    drinkName: params.get('drinkName')?.slice(0,120) || undefined,
    q: params.get('q')?.slice(0, 120) || undefined,
    brand: params.getAll('brand').filter(value => /^[a-z0-9-]+$/.test(value)),
    group: params.getAll('group').filter(Boolean).length > 1 ? params.getAll('group').filter(Boolean) : params.get('group') || undefined,
    temperature: ['HOT', 'ICE'].includes(params.get('temperature') ?? '') ? params.get('temperature')! : undefined,
    maxSugar: number('maxSugar', 1000), maxCaffeine: number('maxCaffeine', 10000), maxKcal: number('maxKcal', 10000),
    sizeLabel: params.get('sizeLabel')?.slice(0, 120) || undefined,
    caffeine: ['none', 'zero', 'decaf', 'positive'].includes(params.get('caffeine') ?? '') ? params.get('caffeine') as CafeFilters['caffeine'] : undefined,
    caffeineStatus: params.getAll('caffeineStatus').filter((value): value is CaffeineStatus => ['ZERO', 'DECAF', 'DISCLOSED', 'UNDISCLOSED'].includes(value)),
    basis: params.get('basis') === '100ml' || sort === 'sugarPer100ml' ? '100ml' : 'serving',
    sort: firstMetric && firstMetric !== 'distance' ? firstMetric as CafeFilters['sort'] : ['sugar', 'caffeine', 'kcal', 'sugarPer100ml'].includes(sort ?? '') ? sort as CafeFilters['sort'] : undefined,
    ...(category ? { category: category.slug, group: undefined, ...category.filters } : {}),
    page: Math.floor(number('page', 10000) ?? 0), size: Math.max(1, Math.floor(number('size', 200) ?? 20)),
  };
}
// 주소에 없을 때 readCafeFilters 가 채우는 값. 주소에 적지 않아도 같은 조건으로 읽힌다.
const defaults: Partial<Record<keyof CafeFilters, unknown>> = { match: 'all', includeRelated: false, direction: 'asc', basis: 'serving', page: 0, size: 20 };
export function writeCafeFilters(filters: CafeFilters): URLSearchParams {
  const params = new URLSearchParams();
  const category = cafeCategory(filters.category);
  const selected = category && activeCafeCategory(filters) === category.slug ? category : undefined;
  Object.entries(filters).forEach(([key, value]) => {
    if (key === 'category') { if (selected) params.set(key, selected.slug); return; }
    if ((selected?.filters.group && key === 'group') || (selected?.slug === 'decaf' && key === 'caffeine')) return;
    if (defaults[key as keyof CafeFilters] === value) return;
    if (Array.isArray(value)) value.forEach(item => params.append(key, item));
    else if (value !== undefined && value !== '') params.set(key, String(value));
  });
  return params;
}
