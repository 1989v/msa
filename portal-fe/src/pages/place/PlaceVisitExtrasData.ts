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
  if (validVisitCoordinate(y, x))
    for (let a = -1; a <= 1; a++)
      for (let b = -1; b <= 1; b++)
        keys.push(`${Math.floor(y * 10) + a}-${Math.floor(x * 10) + b}`);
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
