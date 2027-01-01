// Writes the `.dio.bin` container that src/pages/place/tour3d/diorama/container.ts reads.
// Every value is stored as its own run of bytes, as the difference from the one before it: like stands next to like, which is what brotli needs.
import { createHash } from 'node:crypto';
import zlib from 'node:zlib';

const c = zlib.constants;
export const hash = (bytes) => createHash('sha256').update(bytes).digest('hex').slice(0, 12);
const zig16 = (d) => { d = (d << 16) >> 16; return ((d << 1) ^ (d >> 15)) & 0xffff; };
const zig8 = (d) => { d = (d << 24) >> 24; return ((d << 1) ^ (d >> 7)) & 0xff; };
/** Baked light comes in 64 steps of 4. Named buildings keep them all; what stands around them keeps every other one. */
const LIGHT = 4, SOFT_LIGHT = 8;
/**
 * Things that only fill the scenery: how finely they stand, in metres across and up, and the steps in a scale of 1.
 * Trees turn by their number in the list, so no turn is stored. Their feet are 15 cm in the ground, more than half a step.
 */
const SCATTER = [[/^(tree|reed)/, { step: 0.25, rise: 0.25, size: 16, turn: false }], [/^far\d/, { step: 4, rise: 1, size: 8, turn: true }]];
/** Grid of the hills in land.py: rays round the place and rings out to the horizon. */
const HILLS = { rays: 241, rings: 46, far: 9000 };

const half = (h) => { const e = (h >> 10) & 31, f = h & 1023; return (h >> 15 ? -1 : 1) * (e ? 2 ** (e - 15) * (1 + f / 1024) : (2 ** -14 * f) / 1024); };
const spread = (v) => { v = (v | (v << 8)) & 0xff00ff; v = (v | (v << 4)) & 0xf0f0f0f; v = (v | (v << 2)) & 0x33333333; return (v | (v << 1)) & 0x55555555; };

/** 20-byte records of pack.py: position u16x3, scale f16x3, quaternion i16x4. */
function instances(name, { bytes, n, lo, s }, put) {
  const w = new Uint16Array(bytes.buffer, bytes.byteOffset, n * 10), q = new Int16Array(bytes.buffer, bytes.byteOffset, n * 10);
  const column = (read) => { const low = new Uint8Array(n), high = new Uint8Array(n); let last = 0; for (let k = 0; k < n; k++) { const v = read(k), d = zig16(v - last); last = v; low[k] = d; high[k] = d >> 8; } put(low); put(high); };
  const loose = SCATTER.find(([re]) => re.test(name))?.[1];
  if (!loose) { for (let j = 0; j < 10; j++) column((k) => w[k * 10 + j]); return { n, lo, s }; }
  const { step, rise, size, turn } = loose, at = (i, j) => Math.round((w[i * 10 + j] / 65535) * s / (j === 2 ? rise : step));
  if (s / Math.min(step, rise) > 65535) throw new Error(`${name}: spread over ${s} m`);
  for (let i = 0; i < n; i++) if (q[i * 10 + 6] || q[i * 10 + 7]) throw new Error(`${name}: scenery must stand upright`);
  const order = Array.from({ length: n }, (_, i) => i), key = order.map((i) => (spread(at(i, 0) >> 1) + spread(at(i, 1) >> 1) * 2) >>> 0);
  order.sort((a, b) => key[a] - key[b]);
  for (let j = 0; j < 3; j++) column((k) => at(order[k], j));
  const even = order.every((i) => w[i * 10 + 3] === w[i * 10 + 4] && w[i * 10 + 3] === w[i * 10 + 5]);
  for (let j = 3; j < (even ? 4 : 6); j++) put(Uint8Array.from(order, (i) => { const v = Math.max(1, Math.round(half(w[i * 10 + j]) * size)); if (v > 255) throw new Error(`${name}: scale ${v / size}`); return v; }));
  if (turn) put(Uint8Array.from(order, (i) => Math.round((Math.atan2(q[i * 10 + 8], q[i * 10 + 9]) / Math.PI) * 256) & 0xff));
  return { n, lo, step, rise, size, even, turn };
}

/** Values of a table that change little from row to row: each as the difference from what its neighbours suggest. */
function table(values, columns, put) {
  const n = values.length, low = new Uint8Array(n), high = new Uint8Array(n);
  for (let k = 0; k < n; k++) {
    const left = k % columns ? values[k - 1] : 0, up = k >= columns ? values[k - columns] : 0, corner = k % columns && k >= columns ? values[k - columns - 1] : 0;
    if (Math.abs(values[k]) > 32767) throw new Error(`height out of range: ${values[k]}`);
    const d = zig16(values[k] - (k >= columns ? (k % columns ? left + up - corner : up) : left));
    low[k] = d; high[k] = d >> 8;
  }
  put(low); put(high);
}
/** The ground is a square grid and the hills are rings round it, so the heights are enough. Ground cut out round banks and rocks stays a mesh. */
function terrain({ name, node, lo, s, vertices, inst }, R, put) {
  if (!R || node !== undefined || inst || (name !== 'ground' && name !== 'mount')) return null;
  const count = vertices.length / 16, w = new Uint16Array(vertices.buffer, vertices.byteOffset, count * 8), paint = w[3], ring = name === 'mount';
  const { rays, rings, far } = HILLS, growth = Math.log(far / R) / (rings - 1);
  const across = ring ? 0 : new Set(Array.from({ length: count }, (_, i) => w[i * 8])).size, rows = ring ? rings : across, columns = ring ? rays : across;
  const z = new Float64Array(rows * columns).fill(NaN);
  for (let i = 0; i < count; i++) {
    if (w[i * 8 + 3] !== paint || vertices[i * 16 + 10] !== 255 || vertices[i * 16 + 11]) return null;
    const [x, y, h] = [0, 1, 2].map((j) => (w[i * 8 + j] / 65535) * s + lo[j]);
    if (!ring) { const cell = (2 * R) / (across - 1), a = (x + R) / cell, b = (y + R) / cell; if (Math.abs(a - Math.round(a)) + Math.abs(b - Math.round(b)) > 0.02) return null; z[Math.round(a) * columns + Math.round(b)] = h; continue; }
    if (Math.max(Math.abs(x), Math.abs(y)) < R * 0.995) continue;   // the ring under the edge of the ground is drawn by the viewer; stored, it would take the place of the edge itself
    const turn = Math.atan2(x, y), out = Math.log(Math.max(Math.abs(x), Math.abs(y)) / R) / growth, ray = Math.round(((turn / Math.PI + 1) * (rays - 1)) / 2) % (rays - 1);
    z[Math.round(out) * columns + ray] = h;
    if (!ray) z[Math.round(out) * columns + rays - 1] = h;
  }
  if (z.some(Number.isNaN)) return null;
  const step = ring ? 0.125 : 0.02, bottom = Math.floor(z.reduce((a, b) => Math.min(a, b)));
  // Heights of the hills are counted from open water, or its rings would each round to a level of their own and show as bands.
  const often = new Map();
  if (ring) for (const h of z) often.set(h, (often.get(h) ?? 0) + 1);
  const [level, times] = [...often].reduce((a, b) => (b[1] > a[1] ? b : a), [0, 0]), sheet = times > z.length * 0.02 ? level : 0;
  table(Array.from(z, (h, k) => Math.round((h - (ring ? sheet : bottom)) / (step * (ring ? Math.exp(growth * Math.floor(k / columns)) : 1)))), columns, put);
  return { name, v: 0, i: 0, lo: [0, 0, ring ? sheet : bottom], s: step, grid: ring ? { rows, columns, far } : { rows, columns }, paint };
}

/**
 * header: everything but the numbers. meshes: { name, node, lo, s, runs, vertices: 16-byte records of pack.py, indices, inst? }.
 * rows: named Int16Array tables. core: these are the named buildings themselves, not a place with its surroundings.
 */
export function container(header, meshes, rows, core = false) {
  const heights = [], flat = meshes.map((m) => terrain(m, header.R, (b) => heights.push(b)));
  const whole = meshes; meshes = meshes.filter((_, k) => !flat[k]);
  const total = meshes.reduce((sum, m) => sum + m.vertices.length / 16, 0), corners = meshes.reduce((sum, m) => sum + m.indices.length, 0);
  const V = Array.from({ length: 16 }, () => new Uint8Array(total)), I = Array.from({ length: 3 }, () => new Uint8Array(corners)), tail = [];
  let v0 = 0, i0 = 0;
  const list = meshes.map(({ name, node, lo, s, runs, vertices, indices, inst }) => {
    const n = vertices.length / 16, light = core || node !== undefined ? LIGHT : SOFT_LIGHT, w = new Uint16Array(vertices.buffer, vertices.byteOffset, n * 8);
    [0, 1, 2, 6, 7].forEach((word, k) => { let last = 0; for (let i = 0; i < n; i++) { const v = w[i * 8 + word], d = zig16(v - last); last = v; V[k * 2][v0 + i] = d; V[k * 2 + 1][v0 + i] = d >> 8; } });
    [6, 7, 8, 9].forEach((byte, k) => { for (let i = 0; i < n; i++) V[10 + k][v0 + i] = vertices[i * 16 + byte]; });
    [10, 11].forEach((byte, k) => { let last = 0; for (let i = 0; i < n; i++) { const v = Math.round(vertices[i * 16 + byte] / light); V[14 + k][v0 + i] = zig8(v - last); last = v; } });
    let top = 0;
    for (let i = 0; i < indices.length; i++) { const back = top - indices[i]; if (back < 0) throw new Error(`${name}: corners must first appear in order`); if (!back) top++; I[0][i0 + i] = back; I[1][i0 + i] = back >> 8; I[2][i0 + i] = back >> 16; if (back >> 24) throw new Error(`${name}: too many vertices`); }
    v0 += n; i0 += indices.length;
    const out = { name, node, v: n, i: indices.length, lo, s, runs };
    if (light !== LIGHT) out.light = light;
    if (inst) out.inst = instances(name, inst, (b) => tail.push(b));
    return out;
  });
  header = { ...header, v: 4, meshes: whole.map((_, k) => flat[k] ?? list.shift()) };
  for (const [name, values] of Object.entries(rows)) { header[name] = values.length; tail.push(new Uint8Array(values.buffer, values.byteOffset, values.byteLength)); }
  if (header.relief) { table(header.relief.z, header.relief.n, (b) => heights.push(b)); header.relief = { n: header.relief.n }; }
  const text = Buffer.from(JSON.stringify(header)), head = Buffer.alloc(8);
  head.write('DIO4'); head.writeUInt32LE(text.length, 4);
  return Buffer.concat([head, text, ...V, ...I, ...tail, ...heights]);
}
export const squeeze = (raw) => zlib.brotliCompressSync(raw, { params: { [c.BROTLI_PARAM_QUALITY]: 11, [c.BROTLI_PARAM_LGWIN]: 24, [c.BROTLI_PARAM_SIZE_HINT]: raw.length } });
