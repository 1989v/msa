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
  let lo = 0, hi = (ranges?.length ?? 0) - 1;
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

// Verified nested roof objects in the bundled OSM extracts, not a proximity rule.
const verifiedRoofOwners: Readonly<Record<string, string>> = {
  'relation/19358510': 'relation/19357693', // named 석조전 지붕 단
  'way/773001493': 'relation/19357693',
  'way/776578043': 'way/646147127',
  'relation/10647048': 'relation/10647050',
};
function insideOrOnBoundary(owner: GuideFootprint, x: number, z: number, tolerance = 0.03) {
  if (containsFootprint(owner, x, z)) return true;
  // Extracted coordinates are rounded to centimetres; shared boundary vertices
  // can differ by one rounding unit between independently extracted rings.
  const ring = owner.ring;
  for (let i = 0, j = ring.length - 2; i < ring.length; j = i, i += 2) {
    const ax = ring[j], az = ring[j + 1], dx = ring[i] - ax, dz = ring[i + 1] - az;
    const length = dx * dx + dz * dz;
    const t = length ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / length)) : 0;
    if (Math.hypot(x - ax - t * dx, z - az - t * dz) <= tolerance) return true;
  }
  return false;
}
export function guidedGeometryOwner(
  building: GuideFootprint & { kind?: string; name?: string },
  guidedOsms: ReadonlySet<string>,
  buildings: readonly GuideFootprint[],
): string | undefined {
  if (building.osm && guidedOsms.has(building.osm)) return building.osm;
  const ownerId = building.osm && verifiedRoofOwners[building.osm];
  if (!ownerId || !guidedOsms.has(ownerId)) return undefined;
  if (building.kind !== 'roof' && !(building.osm === 'relation/19358510' && building.name === '석조전 지붕 단')) return undefined;
  const owners = buildings.filter(b => b.osm === ownerId);
  if (owners.length !== 1) return undefined;
  const owner = owners[0];
  // This named roof tier overlaps the owner by 99.8804%; its measured maximum
  // overhang in the bundled source is 0.264 m. Do not relax other roof checks.
  const tolerance = building.osm === 'relation/19358510' ? 0.30 : 0.03;
  for (let i = 0; i < building.ring.length; i += 2) {
    if (!insideOrOnBoundary(owner, building.ring[i], building.ring[i + 1], tolerance)) return undefined;
  }
  return ownerId;
}
