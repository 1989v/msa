import { containsFootprint, osmKey, type GuideFootprint } from './guide-mapping';
const buildingSurfaces = new Set(['stone', 'plaster', 'timber', 'green', 'blue', 'gold', 'tile', 'tileEdge', 'modern', 'towerConcrete', 'towerMetal', 'towerGlass']);
/** Inspect only the closest rendered surface; never search behind an obstruction. */
export function guideAtSurface(name: string, x: number, z: number, buildings: GuideFootprint[], mapped: Map<string, GuideFootprint>) {
  if (!buildingSurfaces.has(name)) return undefined;
  const underHit = buildings.filter(b => containsFootprint(b, x, z));
  if (underHit.length !== 1) return undefined;
  const matches = [...mapped].filter(([, b]) => b === underHit[0]);
  return matches.length === 1 ? matches[0][0] : undefined;
}
type Pointer = Pick<PointerEvent, 'pointerId' | 'clientX' | 'clientY' | 'isPrimary' | 'button'>;
export function tapGesture() {
  let start: Pointer | undefined;
  let moved = false;
  return {
    down(event: Pointer) {
      if (!event.isPrimary || event.button !== 0) { moved = true; return; }
      start = { pointerId: event.pointerId, clientX: event.clientX, clientY: event.clientY, isPrimary: event.isPrimary, button: event.button };
      moved = false;
    },
    move(event: Pointer) {
      if (start && Math.hypot(event.clientX - start.clientX, event.clientY - start.clientY) > 8) moved = true;
    },
    cancel() { moved = true; },
    up(event: Pointer) {
      const tap = !!start && !moved && event.isPrimary && start.pointerId === event.pointerId && Math.hypot(event.clientX - start.clientX, event.clientY - start.clientY) <= 8;
      start = undefined;
      return tap;
    },
  };
}

export interface GuideFaceRange { start: number; count: number; osm: string }
/** Face order survives non-indexed material batching and elevation deformation. */
export function guideFromFace(faceIndex: number | null | undefined, ranges: readonly GuideFaceRange[], ids: readonly string[]) {
  if (faceIndex == null || !Number.isInteger(faceIndex) || faceIndex < 0) return undefined;
  // Ordered sparse intervals: no per-triangle identifier arrays or extra draw calls.
  let lo = 0, hi = ranges.length - 1;
  while (lo <= hi) {
    const mid = (lo + hi) >>> 1, r = ranges[mid];
    if (faceIndex < r.start) hi = mid - 1;
    else if (faceIndex >= r.start + r.count) lo = mid + 1;
    else {
      const matching = ids.filter(id => osmKey(id) === r.osm);
      return matching.length === 1 ? matching[0] : undefined;
    }
  }
  return undefined;
}
