import type { CafeDrink, CafeDrinkPage, CafeFilters } from '../../api/rankingApi';
import { cafeMetricValue, type CafeMetric } from './cafeView';

export type CafeComparisonRecipe = Pick<CafeDrink, 'drinkKey' | 'brandSlug' | 'brandName' | 'menuName' | 'temperature' | 'sizeLabel' | 'cupVolumeMl' | 'volumeSource' | 'volumeMl' | 'caffeineStatus' | 'sugarG' | 'caffeineMg' | 'kcal' | 'sugarDoubtful' | 'multiServing'>;

export const cafeResultPositions = new Map<string, { scroll: number; focus: string }>();
export const comparisonMetrics: CafeMetric[] = ['sugar', 'caffeine', 'kcal'];
export type CafePriority = { metric: CafeMetric; direction: 'asc' | 'desc' };
export function cafePriorities(filters: CafeFilters): CafePriority[] {
  return (filters.priorities?.length ? filters.priorities : [`${filters.sort === 'sugarPer100ml' ? 'sugar' : filters.sort ?? 'sugar'}:${filters.direction ?? 'asc'}`]).filter(value => !value.startsWith('distance:')).map(value => {
    const [metric, direction] = value.split(':'); return { metric: metric as CafeMetric, direction: direction === 'desc' ? 'desc' : 'asc' };
  });
}
// Decimal cross-products avoid floating division making mathematically equal ratios unequal.
function decimal(value: number): [bigint, bigint] {
  const [mantissa, exponent = '0'] = value.toString().toLowerCase().split('e');
  const digits = mantissa.replace('.', '');
  const scale = (mantissa.split('.')[1]?.length ?? 0) - Number(exponent);
  return scale >= 0 ? [BigInt(digits), 10n ** BigInt(scale)] : [BigInt(digits) * 10n ** BigInt(-scale), 1n];
}
export function compareCafeMetric(a: CafeComparisonRecipe, b: CafeComparisonRecipe, metric: CafeMetric, basis: 'serving' | '100ml'): number {
  const left = cafeMetricValue(a, metric, basis), right = cafeMetricValue(b, metric, basis);
  if (left === null || right === null) return left === null ? right === null ? 0 : 1 : -1;
  const raw = (row: CafeComparisonRecipe) => ({ sugar: row.sugarG, caffeine: row.caffeineMg, kcal: row.kcal })[metric]!;
  const [an, ad] = decimal(raw(a)), [bn, bd] = decimal(raw(b));
  const [av, avd] = decimal(basis === '100ml' ? a.cupVolumeMl! : 1), [bv, bvd] = decimal(basis === '100ml' ? b.cupVolumeMl! : 1);
  const l = an * avd * bd * bv, r = bn * bvd * ad * av;
  return l < r ? -1 : l > r ? 1 : 0;
}
/** 수치가 같으면 매장이 많은 브랜드부터 놓는다. 매장 수를 모르면 브랜드 주소 이름순이다. */
export function compareCafeRows(a: CafeDrink, b: CafeDrink, basis: 'serving' | '100ml', priorities: CafePriority[], storeCounts?: ReadonlyMap<string, number>): number {
  for (const { metric, direction } of priorities) {
    const l = cafeMetricValue(a, metric, basis), r = cafeMetricValue(b, metric, basis);
    const order = l === null ? r === null ? 0 : 1 : r === null ? -1 : compareCafeMetric(a, b, metric, basis) * (direction === 'desc' ? -1 : 1);
    if (order) return order;
  }
  return (storeCounts?.get(b.brandSlug) ?? 0) - (storeCounts?.get(a.brandSlug) ?? 0) || a.brandSlug.localeCompare(b.brandSlug) || a.drinkKey.localeCompare(b.drinkKey);
}
/** Raw numeric extrema and all ties, once over the deduplicated selected recipe scope. */
export function cafeComparison<T extends CafeComparisonRecipe>(rows: T[], basis: 'serving' | '100ml') {
  const unique = [...new Map(rows.map(row => [row.drinkKey, row])).values()];
  const metrics = Object.fromEntries(comparisonMetrics.map(metric => {
    const known = unique.map(row => ({ row, value: cafeMetricValue(row, metric, basis) })).filter((item): item is { row: T; value: number } => item.value !== null);
    known.sort((a,b) => compareCafeMetric(a.row,b.row,metric,basis));
    const min = known[0]?.value ?? null, max = known.at(-1)?.value ?? null;
    return [metric, { known: known.length, min, max, minima: known.filter(item => compareCafeMetric(item.row, known[0].row, metric, basis) === 0).map(item => item.row), maxima: known.filter(item => compareCafeMetric(item.row, known.at(-1)!.row, metric, basis) === 0).map(item => item.row) }];
  })) as Record<CafeMetric, { known: number; min: number | null; max: number | null; minima: T[]; maxima: T[] }>;
  return { rows: unique, metrics };
}
export function cafeMinimumRows(rows: CafeDrink[], metric: CafeMetric, basis: 'serving' | '100ml'): CafeDrink[] {
  return cafeComparison(rows, basis).metrics[metric].minima.sort((a,b) => a.brandSlug.localeCompare(b.brandSlug) || a.drinkKey.localeCompare(b.drinkKey));
}
/** Non-dominated fronts: lower is preferred for every selected nutrient, without weights. */
export function cafeTradeoffGroups(rows: CafeDrink[], basis: 'serving' | '100ml', metrics: CafeMetric[]) {
  const unique = cafeComparison(rows, basis).rows;
  const complete = unique.filter(row => metrics.every(metric => cafeMetricValue(row, metric, basis) !== null));
  // Lexicographic sorting places every possible dominator before its target.
  // Assign each row once, rather than rescanning shrinking fronts (cubic worst case).
  const ordered = [...complete].sort((a, b) => {
    for (const metric of metrics) { const order = compareCafeMetric(a, b, metric, basis); if (order) return order; }
    return 0;
  });
  const levels = new Map<string, number>();
  for (let index = 0; index < ordered.length; index++) {
    const row = ordered[index];
    let level = 0;
    for (let previous = 0; previous < index; previous++) {
      const other = ordered[previous];
      const orders = metrics.map(metric => compareCafeMetric(other, row, metric, basis));
      if (orders.every(order => order <= 0) && orders.some(order => order < 0)) level = Math.max(level, levels.get(other.drinkKey)! + 1);
    }
    levels.set(row.drinkKey, level);
  }
  const groups: CafeDrink[][] = [];
  for (const row of complete) (groups[levels.get(row.drinkKey)!] ??= []).push(row);
  return { groups, incomplete: unique.filter(row => !complete.includes(row)) };
}

/** 같은 수치의 레시피가 이보다 많으면 카드에 최저·최고를 붙이지 않는다. */
export const cafeExtremaMarkLimit = 5;
/**
 * 카드에 붙이는 최저·최고 표시. 수치가 2개 이상 확인되어야 하고 0 도 유효한 수치다.
 * 수치가 모두 같거나 같은 수치가 많으면 표시가 거의 모든 카드에 붙어 고르는 데 쓸 수 없으므로 붙이지 않는다. 개수는 요약이 알려 준다.
 */
export function cafeExtremaKeys(comparison: ReturnType<typeof cafeComparison>) {
  const marked = (rows: { drinkKey: string }[], known: number) => new Set(known >= 2 && rows.length < known && rows.length <= cafeExtremaMarkLimit ? rows.map(row => row.drinkKey) : []);
  return Object.fromEntries(comparisonMetrics.map(metric => [metric, {
    min: marked(comparison.metrics[metric].minima, comparison.metrics[metric].known),
    max: marked(comparison.metrics[metric].maxima, comparison.metrics[metric].known),
  }])) as Record<CafeMetric, { min: Set<string>; max: Set<string> }>;
}

/** Grouped APIs count brands. Older ungrouped responses remain explicitly partial. */
export async function loadCafeCatalogue(filters: CafeFilters, load: (filters: CafeFilters) => Promise<CafeDrinkPage>): Promise<CafeDrinkPage> {
  const first = await load(filters);
  if (!first.brandGroups || first.totalElements <= first.brandGroups.length) return first;
  const groups = [...first.brandGroups];
  const content = [...first.content];
  const pageSize = filters.size ?? 200;
  for (let page = 1; page * pageSize < first.totalElements; page++) {
    const next = await load({ ...filters, page });
    if (!next.brandGroups) break;
    groups.push(...next.brandGroups);
    content.push(...next.content);
  }
  return { ...first, brandGroups: groups, content };
}
