// ../../../.cache/msa-diorama/lane-main/names-before.mts
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { brotliDecompressSync } from "node:zlib";

// src/pages/place/tour3d/diorama/container.ts
var step = (code) => code >>> 1 ^ -(code & 1);
var GOLDEN_ANGLE = 2.399963;
var halfFloat = (h) => {
  const e = h >> 10 & 31, f = h & 1023;
  return (h >> 15 ? -1 : 1) * (e ? 2 ** (e - 15) * (1 + f / 1024) : 2 ** -14 * f / 1024);
};
function openPack(buffer) {
  const text = new TextDecoder();
  if (text.decode(new Uint8Array(buffer, 0, 4)) !== "DIO4") throw new Error("Not a diorama pack");
  const length = new DataView(buffer).getUint32(4, true), bytes = new Uint8Array(buffer);
  const header = JSON.parse(text.decode(new Uint8Array(buffer, 8, length)));
  const vertices = header.meshes.reduce((sum, mesh) => sum + mesh.v, 0), corners = header.meshes.reduce((sum, mesh) => sum + mesh.i, 0);
  const vertexStart = 8 + length, cornerStart = vertexStart + vertices * 16;
  const starts = /* @__PURE__ */ new Map();
  let v = 0, i = 0, tail = cornerStart + corners * 3;
  for (const mesh of header.meshes) {
    starts.set(mesh, { v, i, inst: tail });
    v += mesh.v;
    i += mesh.i;
    if (mesh.inst) tail += mesh.inst.n * (mesh.inst.step ? 6 + (mesh.inst.even ? 1 : 3) + (mesh.inst.turn ? 1 : 0) : 20);
  }
  const tables = { city: tail, walls: tail + (header.city ?? 0) * 2 };
  tail = tables.walls + (header.walls ?? 0) * 2;
  for (const mesh of header.meshes) if (mesh.grid) {
    starts.get(mesh).inst = tail;
    tail += mesh.grid.rows * mesh.grid.columns * 2;
  }
  const reliefStart = tail;
  if (header.relief) tail += header.relief.n ** 2 * 2;
  if (tail !== buffer.byteLength) throw new Error("Diorama pack is cut short");
  const undo = (low, high, n, out2, at, stride) => {
    for (let k = 0, value = 0; k < n; k++) {
      value = value + step(bytes[low + k] | bytes[high + k] << 8) & 65535;
      out2[at + k * stride] = value;
    }
  };
  const table = (start, rows, columns) => {
    const n = rows * columns, out2 = new Int16Array(n);
    for (let k = 0; k < n; k++) {
      const first = k % columns === 0, left = first ? 0 : out2[k - 1], up = k < columns ? 0 : out2[k - columns];
      out2[k] = step(bytes[start + k] | bytes[start + n + k] << 8) + (k < columns ? left : first ? up : left + up - out2[k - columns - 1]);
    }
    return out2;
  };
  if (header.relief) header.relief.z = table(reliefStart, header.relief.n, header.relief.n);
  return {
    header,
    heights: (mesh) => table(starts.get(mesh).inst, mesh.grid.rows, mesh.grid.columns),
    corners(mesh) {
      const n = mesh.v, from = vertexStart + starts.get(mesh).v, run = (k) => from + k * vertices;
      const position = new Uint16Array(n * 4), normal = new Uint8Array(n * 4), uv = new Int16Array(n * 2);
      for (let k = 0; k < 3; k++) undo(run(k * 2), run(k * 2 + 1), n, position, k, 4);
      for (let k = 0; k < 2; k++) undo(run(6 + k * 2), run(7 + k * 2), n, uv, k, 2);
      const material = run(10), random = run(11), nx = run(12), ny = run(13), sky = run(14), bounce = run(15), light = mesh.light ?? 4;
      for (let k = 0, s = 0, b = 0; k < n; k++) {
        s = s + step(bytes[sky + k]) & 255;
        b = b + step(bytes[bounce + k]) & 255;
        position[k * 4 + 3] = bytes[material + k] | bytes[random + k] << 8;
        normal[k * 4] = bytes[nx + k] ^ 128;
        normal[k * 4 + 1] = bytes[ny + k] ^ 128;
        normal[k * 4 + 2] = Math.min(255, s * light);
        normal[k * 4 + 3] = Math.min(255, b * light);
      }
      return { position, normal, uv };
    },
    indices(mesh) {
      const n = mesh.i, a = cornerStart + starts.get(mesh).i, b = a + corners, c = b + corners, out2 = mesh.v < 65536 ? new Uint16Array(n) : new Uint32Array(n);
      for (let k = 0, top = 0; k < n; k++) {
        const back = bytes[a + k] | bytes[b + k] << 8 | bytes[c + k] << 16;
        out2[k] = top - back;
        if (!back) top++;
      }
      return out2;
    },
    placed(mesh) {
      const { n, lo, s = 1, step: grid, rise, size = 1, even, turn } = mesh.inst, out2 = new Float32Array(n * 10), start = starts.get(mesh).inst;
      for (let j = 0; j < (grid ? 3 : 10); j++) undo(start + j * 2 * n, start + (j * 2 + 1) * n, n, out2, j, 10);
      const sizes = start + 6 * n, turns = sizes + (even ? 1 : 3) * n;
      for (let k = 0; k < n; k++) {
        const o = k * 10;
        for (let j = 0; j < 3; j++) {
          out2[o + j] = out2[o + j] * (grid ? j === 2 ? rise : grid : s / 65535) + lo[j];
          out2[o + 3 + j] = grid ? bytes[sizes + (even ? 0 : j * n) + k] / size : halfFloat(out2[o + 3 + j]);
        }
        if (grid) {
          const angle = turn ? bytes[turns + k] / 256 * 2 * Math.PI : k * GOLDEN_ANGLE;
          out2[o + 6] = out2[o + 7] = 0;
          out2[o + 8] = Math.sin(angle / 2);
          out2[o + 9] = Math.cos(angle / 2);
        } else {
          let l = 0;
          for (let j = 6; j < 10; j++) {
            const q = out2[o + j];
            out2[o + j] = q > 32767 ? q - 65536 : q;
            l += out2[o + j] ** 2;
          }
          l = Math.sqrt(l);
          for (let j = 6; j < 10; j++) out2[o + j] /= l;
        }
      }
      return out2;
    },
    rows: (name) => new Int16Array(buffer.slice(tables[name], tables[name] + (header[name] ?? 0) * 2))
  };
}

// ../../../.cache/msa-diorama/lane-main/names-before.mts
var P = "~/.cache/msa-diorama/lane-main/before/portal-fe/public/dioramas/packs/";
var open = (f) => openPack(new Uint8Array(brotliDecompressSync(readFileSync(P + f))).buffer);
var out = {};
var cache = /* @__PURE__ */ new Map();
var used = (f) => {
  if (!cache.has(f)) {
    const p = open(f), s = /* @__PURE__ */ new Set();
    for (const m of p.header.meshes) if (!m.grid) {
      const { position } = p.corners(m);
      for (let i = 3; i < position.length; i += 4) s.add(position[i] & 2047);
    }
    cache.set(f, [...s]);
  }
  return cache.get(f);
};
for (const f of readdirSync(P)) if (f.startsWith("base-")) {
  const h = open(f).header;
  out[h.id] = Object.fromEntries(Object.entries(h.near ?? {}).map(([id, file]) => [id, used(file).map((u) => h.mats[u] ?? `#${u}`).sort()]));
}
writeFileSync(process.argv[2], JSON.stringify(out));
console.log("places", Object.keys(out).length, "detailed files", cache.size);
