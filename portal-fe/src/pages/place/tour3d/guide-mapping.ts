import type { TourPoint, Site } from './types';
import { localMeters } from './location';
import { pointInRing } from './scene-geometry';
export interface GuideFootprint { ring: number[]; holes?: number[][]; osm?: string }
export const osmKey = (id: string) => id.replace(/^(way|relation|node)-/, '$1/');
export function containsFootprint(b: GuideFootprint, x: number, z: number) {
  return pointInRing(x, z, b.ring) && !b.holes?.some(r => pointInRing(x, z, r));
}
export function guideFootprints(site: Site, data: unknown): Map<string, GuideFootprint> {
  const buildings = ((data as { buildings?: GuideFootprint[] })?.buildings ?? []).filter(b => Array.isArray(b.ring) && b.ring.length >= 6 && b.ring.every(Number.isFinite));
  const result = new Map<string, GuideFootprint>();
  for (const p of site.points) {
    if (p.kind === 'feature') continue;
    const exact = buildings.filter(b => b.osm === osmKey(p.id));
    const pos = localMeters(p, site);
    const candidates = exact.length ? exact : buildings.filter(b => containsFootprint(b, pos.x, pos.z));
    if (candidates.length === 1) result.set(p.id, candidates[0]);
  }
  // A shared footprint cannot reliably identify which guide the visitor intended.
  for (const [id, b] of result) if ([...result.values()].filter(v => v === b).length > 1) {
    for (const [other, value] of result) if (value === b) result.delete(other);
    result.delete(id);
  }
  return result;
}
export function filterGuides(points: TourPoint[], query: string, kind: string) {
  const q = query.trim().toLocaleLowerCase();
  return points.filter(p => (kind === 'all' || p.kind === kind) && `${p.title} ${p.titleEn ?? ''}`.toLocaleLowerCase().includes(q));
}
