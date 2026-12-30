// node pack.mjs <work dir> <out dir> <manifest.json> <site id...>
// raw buffers -> meshopt container, stored gzipped, content hash in the name. Near halls are shared by every site.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
const need = createRequire(path.join(process.env.DIORAMA_NODE ?? process.cwd(), 'x.js'));
const sharp = need('sharp'), { MeshoptEncoder: E } = need('meshoptimizer'); await E.ready;
const [work, out, manifestPath, ...sites] = process.argv.slice(2), manifest = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath)) : {};
const hash = b => createHash('sha256').update(b).digest('hex').slice(0, 12), kb = x => (x / 1024).toFixed(0); fs.mkdirSync(out, { recursive: true });
function encode(name) {
  const H = JSON.parse(fs.readFileSync(`${name}.json`)), R = fs.readFileSync(`${name}.bin`), body = []; let off = 0;
  const put = (u, m) => { const pad = (4 - u.length % 4) % 4; body.push(Buffer.from(u), Buffer.alloc(pad)); const r = { ...m, o: off, l: u.length }; off += u.length + pad; return r };
  const cut = d => new Uint8Array(R.buffer.slice(R.byteOffset + d.o, R.byteOffset + d.o + d.n * d.s));
  for (const m of H.meshes) {
    const v = cut(m.v), ix = new Uint32Array(cut(m.i).buffer); let w = v, n = m.v.n;
    if (m.runs) { // keep each hall's vertices together: reorder inside the run
      const runOf = []; let s = 0; for (const r of m.runs) { runOf.push([s, s + r[0]]); s += r[0] } let c = 0; w = new Uint8Array(v.length);
      for (const [a, b] of runOf) { let e = c; while (e < ix.length && ix[e] < b) e++; const part = ix.slice(c, e).map(x => x - a), [re, k] = E.reorderMesh(part, true, true); let k2 = k; for (let i = 0; i < b - a; i++) { const t = re[i] === 0xffffffff ? k2++ : re[i]; w.set(v.subarray((a + i) * 16, (a + i) * 16 + 16), (a + t) * 16) } for (let i = 0; i < part.length; i++) ix[c + i] = part[i] + a; c = e }
    } else { const [re, k] = E.reorderMesh(ix, true, true); w = new Uint8Array(k * 16); n = k; for (let i = 0; i < m.v.n; i++) if (re[i] !== 0xffffffff) w.set(v.subarray(i * 16, i * 16 + 16), re[i] * 16) }
    const s = n < 65536 ? 2 : 4; m.v = put(E.encodeVertexBuffer(w, n, 16), { n, s: 16 }); m.i = put(E.encodeIndexBuffer(new Uint8Array((s === 2 ? Uint16Array.from(ix) : ix).buffer), ix.length, s), { n: ix.length, s });
    if (m.inst) m.inst.b = put(E.encodeVertexBuffer(cut(m.inst.b), m.inst.b.n, 20), { n: m.inst.b.n, s: 20 });
  }
  for (const k of ['city', 'walls']) if (H[k]) H[k] = put(cut(H[k]), { n: H[k].n, s: 2 });
  return { H, body: Buffer.concat(body) };
}
function write(name, { H, body }) {
  const j = Buffer.from(JSON.stringify(H)), pad = Buffer.alloc((4 - j.length % 4) % 4, 32), head = Buffer.alloc(8); head.write('DIO3'); head.writeUInt32LE(j.length + pad.length, 4);
  const raw = Buffer.concat([head, j, pad, body]), gz = zlib.gzipSync(raw, { level: 9 }), f = `${name}.${hash(raw)}.dio.gz`; for (const old of fs.readdirSync(out)) if (old.startsWith(name + '.') && old !== f) fs.rmSync(path.join(out, old)); fs.writeFileSync(path.join(out, f), gz); return [f, gz.length];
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
const near = new Map(); const nearOf = id => { if (!near.has(id)) near.set(id, write(`hall-${id}`, encode(`${work}/near/${id}`))); return near.get(id) };
for (const id of sites) {
  const base = encode(`${work}/${id}/base`); base.H.near = {}; let sum = 0; const bare = new Set(base.H.bare); delete base.H.bare; for (const n of base.H.nodes) if (!bare.has(n.id)) { const [f, l] = nearOf(n.id); base.H.near[n.id] = f; sum += l }
  const g = await sharp(`${work}/${id}/ground.png`).webp({ quality: 74, effort: 6 }).toBuffer(); base.H.ground = `ground-${id}.${hash(g)}.webp`; for (const old of fs.readdirSync(out)) if (old.startsWith(`ground-${id}.`)) fs.rmSync(path.join(out, old)); fs.writeFileSync(path.join(out, base.H.ground), g);
  const [f, l] = write(`base-${id}`, base); manifest[id] = f; hours[id] = openingHour(base.H.view); console.log(id, 'base', kb(l), 'KB + ground', kb(g.length), 'KB | halls', base.H.nodes.length, kb(sum), 'KB');
}
const sorted = (o) => JSON.stringify(Object.fromEntries(Object.entries(o).sort()), null, 1) + '\n';
fs.writeFileSync(manifestPath, sorted(manifest)); fs.writeFileSync(hoursPath, sorted(hours));
