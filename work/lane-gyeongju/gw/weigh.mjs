// node weigh.mjs <work dir of a site>: what each kind of mesh adds to the packed file
// node pack.mjs <work dir> <out dir> <manifest.json> <site id...>
// raw buffers -> container.mjs, stored as brotli, content hash in the name. Near halls are shared by every site.
import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module'; import { container, hash, squeeze } from '~/IdeaProjects/msa-diorama-gyeongju/portal-fe/scripts/diorama/container.mjs';
const need = createRequire(path.join(process.env.DIORAMA_NODE ?? process.cwd(), 'x.js'));
const { MeshoptEncoder: E } = need('meshoptimizer'); await E.ready;
const [dir]=process.argv.slice(2);
const kb = x => (x / 1024).toFixed(0);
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

const {header,list,rows}=encode(dir+'/base'), R=JSON.parse(fs.readFileSync(dir+'/base.json')); const {default:Z}=await import('node:zlib'); const size=l=>{const raw=container(header,l,rows); return Z.brotliCompressSync(raw,{params:{[Z.constants.BROTLI_PARAM_QUALITY]:5,[Z.constants.BROTLI_PARAM_LGWIN]:22}}).length}, all=size(list); console.log('all',all);
const key=m=>m.node!==undefined?'node:'+(R.nodes[m.node].id):m.name.replace(/[0-9].*/,''), K=[...new Set(list.map(key))]; const o=[]; for(const k of K) o.push([k,all-size(list.filter(m=>key(m)!==k)),list.filter(m=>key(m)===k).length]); o.sort((a,b)=>b[1]-a[1]); for(const x of o.slice(0,24)) console.log(x.join(' '));
