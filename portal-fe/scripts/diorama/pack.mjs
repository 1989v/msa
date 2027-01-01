// node pack.mjs <work dir> <out dir> <manifest.json> <site id...>
// raw buffers -> container.mjs, stored as brotli, content hash in the name. Near halls are shared by every site.
import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module'; import { container, hash, squeeze } from './container.mjs';
const need = createRequire(path.join(process.env.DIORAMA_NODE ?? process.cwd(), 'x.js'));
const sharp = need('sharp'), { MeshoptEncoder: E } = need('meshoptimizer'); await E.ready;
const [work, out, manifestPath, ...sites] = process.argv.slice(2), manifest = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath)) : {};
const kb = x => (x / 1024).toFixed(0); fs.mkdirSync(out, { recursive: true });
/** Vertices renumbered in the order the triangles meet them. Those nobody uses are left out. */
function ordered(v, ix) {
  const [re, k] = E.reorderMesh(ix, true, true), w = new Uint8Array(k * 16);
  for (let i = 0; i < re.length; i++) if (re[i] !== 0xffffffff) w.set(v.subarray(i * 16, i * 16 + 16), re[i] * 16);
  return w;
}
function encode(name) {
  const { meshes, city, walls, v: _, ...header } = JSON.parse(fs.readFileSync(`${name}.json`)), R = fs.readFileSync(`${name}.bin`);
  const cut = d => new Uint8Array(R.buffer.slice(R.byteOffset + d.o, R.byteOffset + d.o + d.n * d.s)), rows = {};
  const list = meshes.map(({ v, i, inst, runs, ...m }) => {
    const all = cut(v), ix = new Uint32Array(cut(i).buffer), out = { ...m, indices: ix };
    if (inst) out.inst = { bytes: cut(inst.b), n: inst.b.n, lo: inst.lo, s: inst.s };
    if (!runs) return { ...out, vertices: ordered(all, ix) };
    const parts = []; let from = 0, at = 0, c = 0; // each building keeps its vertices together
    out.runs = runs.map(([n, ...place]) => {
      let e = c; while (e < ix.length && ix[e] < from + n) e++;
      const part = ix.slice(c, e).map(x => x - from), w = ordered(all.subarray(from * 16, (from + n) * 16), part);
      for (let j = 0; j < part.length; j++) ix[c + j] = part[j] + at;
      parts.push(w); c = e; from += n; at += w.length / 16; return [w.length / 16, ...place];
    });
    return { ...out, vertices: new Uint8Array(Buffer.concat(parts)) };
  });
  if (city) rows.city = new Int16Array(cut(city).buffer);
  if (walls) rows.walls = new Int16Array(cut(walls).buffer);
  return { header, list, rows };
}
function write(name, { header, list, rows }, core = false) {
  const raw = container(header, list, rows, core), small = squeeze(raw), f = `${name}.${hash(raw)}.dio.bin`; for (const old of fs.readdirSync(out)) if (old.startsWith(name + '.') && old !== f) fs.rmSync(path.join(out, old)); fs.writeFileSync(path.join(out, f), small); return [f, small.length];
}
/** The hour that lights the opening view from the front and to one side, with a low sun. Mirrors daylight.ts. */
const openingHour = ([ex, ey, , tx, ty]) => {
  const cost = (hour) => {
    const a = (hour - 5.4) / 13.5 * Math.PI, sun = [Math.cos(a), Math.sin(a) * 0.86, 0.62], turn = Math.atan2(ey - ty, ex - tx) - Math.atan2(-sun[2], sun[0]);
    const side = Math.abs(Math.atan2(Math.sin(turn), Math.cos(turn))) * 57.3, height = Math.asin(sun[1] / Math.hypot(...sun)) * 57.3;
    return Math.abs(side - 45) + Math.max(0, height - 38) * 0.8;
  };
  return [9, 10, 11, 12, 13, 14, 15, 16].reduce((best, hour) => (cost(hour) < cost(best) - 3 ? hour : best), 9);
};
const hoursPath = path.join(path.dirname(manifestPath), 'hours.json'), hours = fs.existsSync(hoursPath) ? JSON.parse(fs.readFileSync(hoursPath)) : {};
const near = new Map(); const nearOf = id => { if (!near.has(id)) near.set(id, write(`hall-${id}`, encode(`${work}/near/${id}`), true)); return near.get(id) };
for (const id of sites) {
  const base = encode(`${work}/${id}/base`), H = base.header; H.near = {}; let sum = 0; const bare = new Set(H.bare); delete H.bare; for (const n of H.nodes) if (!bare.has(n.id)) { const [f, l] = nearOf(n.id); H.near[n.id] = f; sum += l }
  for (const k of H.homes?.types ?? []) { const [f, l] = nearOf(k); H.near[k] = f; sum += l }
  const hour = H.hour ?? openingHour(H.view); delete H.hour; // a place may name the hour its photographs were taken
  const g = await sharp(`${work}/${id}/ground.png`).avif({ quality: 55, effort: 6 }).toBuffer(); H.ground = `ground-${id}.${hash(g)}.avif`; for (const old of fs.readdirSync(out)) if (old.startsWith(`ground-${id}.`)) fs.rmSync(path.join(out, old)); fs.writeFileSync(path.join(out, H.ground), g);
  const [f, l] = write(`base-${id}`, base); manifest[id] = f; hours[id] = hour; console.log(id, 'base', kb(l), 'KB + ground', kb(g.length), 'KB | halls', H.nodes.length, kb(sum), 'KB');
}
const sorted = (o) => JSON.stringify(Object.fromEntries(Object.entries(o).sort()), null, 1) + '\n';
fs.writeFileSync(manifestPath, sorted(manifest)); fs.writeFileSync(hoursPath, sorted(hours));
