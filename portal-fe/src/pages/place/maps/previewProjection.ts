import { projectKoreaPoint } from '../koreaMapGeometry';
export interface PreviewPlace { id?: string; title: string; latitude: number | null; longitude: number | null; current?: boolean }
export function worldPoint(longitude: number, latitude: number) {
  const sin = Math.sin(latitude * Math.PI / 180);
  return { x: (longitude + 180) / 360 * 4096, y: (0.5 - Math.log((1 + sin) / (1 - sin)) / (4 * Math.PI)) * 4096 };
}
/** Only public place coordinates enter this projection; never pass geolocation. */
export function previewLayout(places: PreviewPlace[], width = 600, height = 365) {
  const valid = places.filter((p): p is PreviewPlace & { latitude: number; longitude: number } => p.latitude != null && p.longitude != null && Number.isFinite(p.latitude) && Number.isFinite(p.longitude) && p.latitude >= 33 && p.latitude <= 39 && p.longitude >= 124 && p.longitude <= 132);
  const anchor = valid.find(p => p.current) ?? valid[0];
  const national = !anchor || (!valid.some(p => p.current) && valid.some(p => Math.abs(p.latitude - anchor.latitude) > 0.5 || Math.abs(p.longitude - anchor.longitude) > 0.6));
  const center = anchor ? worldPoint(anchor.longitude, anchor.latitude) : { x: 0, y: 0 };
  const tileSize = (valid.length > 1 ? 850 : 1536) * Math.min(width / 600, height / 365);
  const left = center.x - width / 2 / tileSize, top = center.y - height * 170 / 365 / tileSize;
  const pins = [...valid].sort((a, b) => Number(!!b.current) - Number(!!a.current)).map(p => {
    const w = worldPoint(p.longitude, p.latitude);
    return { ...p, ...(national ? { x: projectKoreaPoint(p.longitude, p.latitude).x * width / 600, y: projectKoreaPoint(p.longitude, p.latitude).y * height / 365 } : { x: (w.x - left) * tileSize, y: (w.y - top) * tileSize }) };
  }).filter(p => national || (p.x > 15 && p.x < width - 15 && p.y > 20 && p.y < height - 35));
  const distinct: typeof pins = [];
  for (const pin of pins) {
    if (distinct.length === 6) break;
    if (distinct.every(other => Math.hypot(pin.x - other.x, pin.y - other.y) >= 32)) distinct.push(pin);
  }
  const pixelsPerKm = tileSize * 4096 / (40075 * Math.cos((anchor?.latitude ?? 36) * Math.PI / 180));
  const scaleKm = 0.5;
  const cells: { x: number; y: number }[] = [];
  if (!national) for (let x = Math.floor(left); x <= Math.floor(left + width / tileSize); x++) for (let y = Math.floor(top); y <= Math.floor(top + height / tileSize); y++) cells.push({ x, y });
  return { national, pins: distinct, scaleKm, scaleWidth: scaleKm * pixelsPerKm, width, height, cells, left, top, tileSize };
}
