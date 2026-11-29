import type { CafeDrink } from '../../api/rankingApi';
import { cafeMetricValue, type CafeMetric } from './cafeView';

export const cafeResultPositions = new Map<string, { scroll: number; focus: string }>();

/** Tied minima use original numeric values over the entire comparison, not a page slice. */
export function cafeMinimumRows(rows: CafeDrink[], metric: CafeMetric, basis: 'serving' | '100ml'): CafeDrink[] {
  const values = rows.map(row => cafeMetricValue(row, metric, basis)).filter((value): value is number => value != null);
  if (!values.length) return [];
  const min = Math.min(...values);
  return rows.filter(row => cafeMetricValue(row, metric, basis) === min).sort((a, b) => a.brandSlug.localeCompare(b.brandSlug) || a.drinkKey.localeCompare(b.drinkKey));
}
