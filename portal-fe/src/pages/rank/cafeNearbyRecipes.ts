import type { CafeDrink, CafeFilters, CafeNearbyBranch, CafeNearbyResult } from '../../api/rankingApi';
import { compareCafeMetric } from './cafeComparison';
import { cafeMetricValue, type CafeMetric } from './cafeView';

/** Hydrate the full nearby key set from the same canonical rows as national search.
 * comparisonDrinks is capped and filter-only group variants may contain just defaults. */
export function cafeNearbyRecipes(catalogue: CafeDrink[], result: Pick<CafeNearbyResult, 'mapStores' | 'comparisonMetrics' | 'comparisonDrinks' | 'brandGroups'> | null, filters: CafeFilters = {}) {
  const nearest = new Map<string, CafeNearbyBranch>();
  for (const store of result?.mapStores ?? []) {
    const previous = nearest.get(store.brandSlug);
    if (!previous || store.distanceM < previous.distanceM || store.distanceM === previous.distanceM && store.storeKey.localeCompare(previous.storeKey) < 0) nearest.set(store.brandSlug, store);
  }
  const evidence = result?.comparisonMetrics ?? result?.comparisonDrinks ?? result?.brandGroups?.flatMap(group => group.variants) ?? [];
  const eligible = new Map(evidence.map(row => [row.drinkKey, row.brandSlug]));
  const seen = new Set<string>();
  const rows = catalogue.filter(row => {
    if (seen.has(row.drinkKey) || eligible.get(row.drinkKey) !== row.brandSlug || !nearest.has(row.brandSlug)) return false;
    seen.add(row.drinkKey); return true;
  });
  const priorities = filters.priorities?.length ? filters.priorities : filters.nearbySort === 'distance' ? ['distance:asc'] : [];
  // Only an explicit distance criterion changes national ordering. At every priority
  // position it uses the nearest branch; final ties retain canonical national order.
  if (priorities.some(priority => priority.startsWith('distance:'))) rows.sort((a, b) => {
    for (const priority of priorities) {
      const [metric, direction] = priority.split(':');
      if (metric === 'distance') {
        const order = nearest.get(a.brandSlug)!.distanceM - nearest.get(b.brandSlug)!.distanceM;
        if (order) return order;
      } else {
        const left = cafeMetricValue(a, metric as CafeMetric, filters.basis ?? 'serving');
        const right = cafeMetricValue(b, metric as CafeMetric, filters.basis ?? 'serving');
        const order = left === null ? right === null ? 0 : 1 : right === null ? -1 : compareCafeMetric(a, b, metric as CafeMetric, filters.basis ?? 'serving') * (direction === 'desc' ? -1 : 1);
        if (order) return order;
      }
    }
    return 0;
  });
  return { rows, nearest };
}
