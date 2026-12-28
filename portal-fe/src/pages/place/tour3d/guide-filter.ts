import type { TourPoint } from './types';

function normalizeTitle(value: string) {
  return value.normalize('NFKC').toLocaleLowerCase().replace(/\s+/gu, '');
}

export function filterGuides(points: TourPoint[], query: string, kind: string) {
  const q = normalizeTitle(query);
  return points.filter(p => (kind === 'all' || p.kind === kind) &&
    [p.title, p.titleEn ?? ''].some(title => normalizeTitle(title).includes(q)));
}
