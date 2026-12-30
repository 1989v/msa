import denseCells from './osmDense.json';
export const layers = ['park', 'water', 'building', 'river', 'road', 'major'] as const;
export type LocalCell = Partial<Record<typeof layers[number], string[]>> & { labels?: [number, number, string][] };
const cache = new Map<string, LocalCell>();
export async function readLocalCell(x: number, y: number, signal: AbortSignal, suffix = ''): Promise<LocalCell> {
  const url = `/place-osm/v1/${x}/${y}${suffix}.bin`;
  const hit = cache.get(url);
  if (hit) { cache.delete(url); cache.set(url, hit); return hit; }
  const response = await fetch(url, { signal, credentials: 'omit', referrerPolicy: 'no-referrer' });
  if (!response.ok) throw new Error('Missing local map');
  if (Number(response.headers.get('content-length')) > 2_000_000) throw new Error('Map too large');
  const bytes = new Uint8Array(await response.arrayBuffer());
  if (bytes.length > 2_000_000) throw new Error('Map too large');
  let text: string;
  if (bytes[0] === 31 && bytes[1] === 139) {
    if (typeof DecompressionStream === 'undefined') throw new Error('Decoder unavailable');
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const reader = stream.getReader();
    const chunks: Uint8Array[] = []; let size = 0;
    while (true) { const { value, done } = await reader.read(); if (done) break; size += value.length; if (size > 8_000_000 || signal.aborted) { await reader.cancel(); throw new Error('Map too large or cancelled'); } chunks.push(value); }
    text = await new Blob(chunks.map(chunk => new Uint8Array(chunk).buffer)).text();
  } else text = new TextDecoder().decode(bytes);
  const raw = JSON.parse(text) as LocalCell;
  const cell: LocalCell = {};
  for (const layer of layers) if (Array.isArray(raw[layer])) cell[layer] = raw[layer]!.filter(p => typeof p === 'string' && p.length < 200_000).slice(0, 20000);
  if (Array.isArray(raw.labels)) cell.labels = raw.labels.filter(p => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1]) && typeof p[2] === 'string').slice(0, 80);
  if (signal.aborted) throw new Error('Cancelled');
  cache.set(url, cell); while (cache.size > 24) cache.delete(cache.keys().next().value!);
  return cell;
}
/** Exported paths contain M/L/Z coordinates. Keep crossing features, including polygons enclosing the view. */
export function pathsInViewport(paths: string[], bounds: { left: number; top: number; right: number; bottom: number }): string {
  return paths.filter(path => {
    const numbers = path.match(/-?\d+(?:\.\d+)?/g)?.map(Number) ?? [];
    let left = Infinity, top = Infinity, right = -Infinity, bottom = -Infinity;
    for (let i = 0; i + 1 < numbers.length; i += 2) { left = Math.min(left, numbers[i]); right = Math.max(right, numbers[i]); top = Math.min(top, numbers[i + 1]); bottom = Math.max(bottom, numbers[i + 1]); }
    return right >= bounds.left && left <= bounds.right && bottom >= bounds.top && top <= bounds.bottom;
  }).join(' ');
}

const dense = new Set<string>(denseCells);
export function requestsForViewport(layout: { cells: { x: number; y: number }[]; left: number; top: number; tileSize: number; width: number; height: number }) {
  return layout.cells.flatMap(cell => {
    if (!dense.has(`${cell.x}/${cell.y}`)) return [{ ...cell, suffix: '' }];
    const requests = [];
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      if (cell.x + (i + 1) / 4 <= layout.left || cell.x + i / 4 >= layout.left + layout.width / layout.tileSize || cell.y + (j + 1) / 4 <= layout.top || cell.y + j / 4 >= layout.top + layout.height / layout.tileSize) continue;
      requests.push({ ...cell, suffix: `-${i}-${j}` });
    }
    return requests;
  });
}
