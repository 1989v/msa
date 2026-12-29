import titles from './point-titles.json';
import type { TourPoint } from './types';

function normalizeTitle(value: string) {
  return value.normalize('NFKC').toLocaleLowerCase().replace(/\s+/gu, '');
}

export function filterGuides(points: TourPoint[], query: string, kind: string) {
  const q = normalizeTitle(query);
  return points.filter(p => (kind === 'all' || p.kind === kind) &&
    [p.title, p.titleEn ?? '', ...Object.values((titles as Record<string, Record<string, string>>)[p.id] ?? {})].some(title => normalizeTitle(title).includes(q)));
}
