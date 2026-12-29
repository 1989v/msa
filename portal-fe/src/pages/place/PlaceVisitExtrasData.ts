export type ParkingRow = [string, number, number, ...string[]];
export const validVisitCoordinate = (y: unknown, x: unknown) =>
  typeof y === "number" &&
  typeof x === "number" &&
  Number.isFinite(y) &&
  Number.isFinite(x) &&
  y >= 32 &&
  y <= 39 &&
  x >= 124 &&
  x <= 132;
export function parkingShardKeys(y: number, x: number) {
  const keys: string[] = [];
  if (validVisitCoordinate(y, x)) {
    const latRadius = ((1000 / 6371000) * 180) / Math.PI;
    // Use the poleward edge for a conservative longitude bound across the circle.
    const lonRadius =
      latRadius / Math.cos(((Math.abs(y) + latRadius) * Math.PI) / 180);
    for (
      let latCell = Math.floor((y - latRadius) * 10);
      latCell <= Math.floor((y + latRadius) * 10);
      latCell++
    )
      for (
        let lonCell = Math.floor((x - lonRadius) * 10);
        lonCell <= Math.floor((x + lonRadius) * 10);
        lonCell++
      )
        keys.push(`${latCell}-${lonCell}`);
  }
  return keys;
}
export function nearestParking(rows: ParkingRow[], y: number, x: number) {
  if (!validVisitCoordinate(y, x)) return [];
  const r = Math.PI / 180;
  return [...new Map(rows.map((p) => [p[0], p])).values()]
    .filter((p) => validVisitCoordinate(p[1], p[2]))
    .map((p) => {
      const a =
        Math.sin(((p[1] - y) * r) / 2) ** 2 +
        Math.cos(y * r) *
          Math.cos(p[1] * r) *
          Math.sin(((p[2] - x) * r) / 2) ** 2;
      return {
        p,
        distance: 6371000 * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a)),
      };
    })
    .filter((p) => p.distance <= 1000)
    .sort((a, b) => a.distance - b.distance)
    .slice(0, 2);
}
export function freshSeoulSnapshot(
  v: unknown,
  code: string,
  now = Date.now(),
): { areaCode: string; observedAt: string; level: string } | null {
  if (!v || typeof v !== "object") return null;
  const a = v as Record<string, unknown>;
  if (
    a.areaCode !== code ||
    typeof a.observedAt !== "string" ||
    typeof a.level !== "string" ||
    !["여유", "보통", "약간 붐빔", "붐빔"].includes(a.level) ||
    !/(Z|[+-]\d\d:\d\d)$/.test(a.observedAt)
  )
    return null;
  const age = now - Date.parse(a.observedAt);
  return Number.isFinite(age) && age >= 0 && age <= 900000
    ? (a as { areaCode: string; observedAt: string; level: string })
    : null;
}

/** Local equirectangular coordinates: identical scale on both axes, north up. */
export function projectVisitRoute(points: [number, number][]) {
  if (
    points.length < 2 ||
    points.some((p) => !validVisitCoordinate(p[0], p[1]))
  )
    return [];
  const meanLat = points.reduce((sum, p) => sum + p[0], 0) / points.length;
  const cosine = Math.cos((meanLat * Math.PI) / 180);
  const xy = points.map((p) => [p[1] * cosine, p[0]]);
  const minX = Math.min(...xy.map((p) => p[0])),
    maxX = Math.max(...xy.map((p) => p[0]));
  const minY = Math.min(...xy.map((p) => p[1])),
    maxY = Math.max(...xy.map((p) => p[1]));
  const scale = Math.min(
    260 / Math.max(maxX - minX, 1e-10),
    120 / Math.max(maxY - minY, 1e-10),
  );
  return xy.map(([x, y]) => [
    150 + (x - (minX + maxX) / 2) * scale,
    80 - (y - (minY + maxY) / 2) * scale,
  ]);
}
