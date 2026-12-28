import type { TourPoint } from './types';
export function filterGuides(points: TourPoint[], query: string, kind: string) {
  const q = query.trim().toLocaleLowerCase();
  return points.filter(p => (kind === 'all' || p.kind === kind) && `${p.title} ${p.titleEn ?? ''}`.toLocaleLowerCase().includes(q));
}
