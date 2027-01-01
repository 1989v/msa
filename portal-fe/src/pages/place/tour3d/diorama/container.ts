export interface PackInstances {
  n: number;
  lo: [number, number, number];
  /** Exact copies: the span of the positions in metres. */
  s?: number;
  /** Scenery: the grid the copies stand on, in metres across and up, and the steps in a scale of 1. */
  step?: number;
  rise?: number;
  size?: number;
  /** One scale for all three axes. */
  even?: boolean;
  /** The turn is stored. Without it each copy turns by its number in the list. */
  turn?: boolean;
}
export interface PackMesh {
  name: string;
  node?: number;
  /** Vertices and corners. */
  v: number;
  i: number;
  lo: [number, number, number];
  s: number;
  inst?: PackInstances;
  /** One step of the baked light, 4 when left out. */
  light?: number;
  /** Land stored as heights alone: a square grid, or rings out to `far` metres. `s` is the step of a height and `paint` the material and random of every vertex. */
  grid?: { rows: number; columns: number; far?: number };
  paint?: number;
  /** Whole buildings joined in one mesh, each in its own axes: [vertices, east, north, up, turn]. */
  runs?: [number, number, number, number, number][];
}
/** A named building: centre, turn about the vertical, radius, height above the centre, the side and rise it is seen best from, and its markers [term, x, y, z, outward x, y, z] in its own axes. */
export interface PackNode { id: string; name: string; c: [number, number, number]; a: number; r: number; h: number; v: [number, number]; e?: [number, number, number]; parts: [string, number, number, number, number, number, number][] }
export interface PackHeader {
  v: 4;
  meshes: PackMesh[];
  id?: string;
  mats?: string[];
  R?: number;
  nodes?: PackNode[];
  /** Opening camera, east/north/up: eye then target. */
  view?: [number, number, number, number, number, number];
  near?: Record<string, string>;
  /** Village houses joined in the mesh `halls`: the model each one shares nearby, by its place in `runs`, -1 for none. */
  homes?: { types: string[]; of: number[] };
  ground?: string;
  /** The open water here is sea rather than a pond or a river. */
  sea?: boolean;
  /** Dark blue sea: height of its surface, and up to four shallow places as x, y, radius and how clearly the bed shows through, 0-1. */
  deep?: { z: number; shoals: [number, number, number, number][] };
  /** How much silt clouds the sea, from 0 to 1. */
  silt?: number;
  /** The open ground between the houses is concrete, as in a village of steps and alleys. */
  town?: boolean;
  /** The grass is left to grow in tufts, as on a windy hill by the sea. */
  meadow?: boolean;
  /** The turf is mown lawn: it varies less from place to place than a meadow. */
  mown?: boolean;
  /** How light the pines are, 1 being the usual green, or the same for red, green and blue. Woods of black pine are darker. */
  pinetone?: number | [number, number, number];
  /** Brightness of unmown grass against the usual one. */
  turf?: number;
  /** How bright the leaves turn in autumn, 1 being the usual yellow and red. Lower down they are dull brown and some stay green. */
  autumn?: number;
  /** Colour of ponds and rivers against the usual olive green, for red, green and blue. */
  pondtone?: [number, number, number];
  /** Ground height in decimetres, columns west to east, each south to north. */
  relief?: { n: number; z: Int16Array };
  /** Floors below the ground where one can stand, such as the walk along a sunken stream: height, then the outline as x, y pairs. */
  sunk?: number[][];
  /** Lengths of the drawing records of ordinary buildings and of walls, see drawn.ts. */
  city?: number;
  walls?: number;
}
/** position: x, y, z and the material in the low 11 bits with a random number above it. normal: octahedral x, y (128 is zero), baked sky and bounce light. */
export interface Corners { position: Uint16Array; normal: Uint8Array; uv: Int16Array }
/** Per copy: position x, y, z; scale x, y, z; quaternion x, y, z, w. */
export type Placed = Float32Array;
export interface Pack { header: PackHeader; corners(mesh: PackMesh): Corners; indices(mesh: PackMesh): Uint16Array | Uint32Array; placed(mesh: PackMesh): Placed; /** Steps above `lo`, row by row. */ heights(mesh: PackMesh): Int16Array; rows(name: 'city' | 'walls'): Int16Array }

const step = (code: number) => (code >>> 1) ^ -(code & 1);
/** Neighbouring copies never face the same way. */
const GOLDEN_ANGLE = 2.399963;
const halfFloat = (h: number) => {
  const e = (h >> 10) & 31, f = h & 1023;
  return (h >> 15 ? -1 : 1) * (e ? 2 ** (e - 15) * (1 + f / 1024) : (2 ** -14 * f) / 1024);
};

/** Reads one `.dio.bin` container, written by scripts/diorama/container.mjs. The server marks it as brotli, so the browser has already inflated it. */
export async function readPack(url: string, signal?: AbortSignal): Promise<Pack> {
  const response = await fetch(url, { signal });
  if (!response.ok) throw new Error(`Diorama pack unavailable: ${response.status}`, { cause: response.status });
  return openPack(await response.arrayBuffer());
}
export function openPack(buffer: ArrayBuffer): Pack {
  const text = new TextDecoder();
  if (text.decode(new Uint8Array(buffer, 0, 4)) !== 'DIO4') throw new Error('Not a diorama pack');
  const length = new DataView(buffer).getUint32(4, true), bytes = new Uint8Array(buffer);
  const header = JSON.parse(text.decode(new Uint8Array(buffer, 8, length))) as PackHeader;
  // Sixteen runs of vertex bytes, three of corner bytes, then the copies of each mesh and the tables.
  const vertices = header.meshes.reduce((sum, mesh) => sum + mesh.v, 0), corners = header.meshes.reduce((sum, mesh) => sum + mesh.i, 0);
  const vertexStart = 8 + length, cornerStart = vertexStart + vertices * 16;
  const starts = new Map<PackMesh, { v: number; i: number; inst: number }>();
  let v = 0, i = 0, tail = cornerStart + corners * 3;
  for (const mesh of header.meshes) {
    starts.set(mesh, { v, i, inst: tail });
    v += mesh.v; i += mesh.i;
    if (mesh.inst) tail += mesh.inst.n * (mesh.inst.step ? 6 + (mesh.inst.even ? 1 : 3) + (mesh.inst.turn ? 1 : 0) : 20);
  }
  const tables = { city: tail, walls: tail + (header.city ?? 0) * 2 };
  tail = tables.walls + (header.walls ?? 0) * 2;
  for (const mesh of header.meshes) if (mesh.grid) { starts.get(mesh)!.inst = tail; tail += mesh.grid.rows * mesh.grid.columns * 2; }
  const reliefStart = tail;
  if (header.relief) tail += header.relief.n ** 2 * 2;
  if (tail !== buffer.byteLength) throw new Error('Diorama pack is cut short');
  /** 16-bit values stored as differences, low bytes then high bytes, written to every `stride`-th place of `out`. */
  const undo = (low: number, high: number, n: number, out: Uint16Array | Int16Array | Float32Array, at: number, stride: number) => {
    for (let k = 0, value = 0; k < n; k++) { value = (value + step(bytes[low + k] | (bytes[high + k] << 8))) & 0xffff; out[at + k * stride] = value; }
  };
  /** Undoes container.mjs `table`: each value is the difference from left + above - above left. */
  const table = (start: number, rows: number, columns: number) => {
    const n = rows * columns, out = new Int16Array(n);
    for (let k = 0; k < n; k++) {
      const first = k % columns === 0, left = first ? 0 : out[k - 1], up = k < columns ? 0 : out[k - columns];
      out[k] = step(bytes[start + k] | (bytes[start + n + k] << 8)) + (k < columns ? left : first ? up : left + up - out[k - columns - 1]);
    }
    return out;
  };
  if (header.relief) header.relief.z = table(reliefStart, header.relief.n, header.relief.n);
  return {
    header,
    heights: (mesh) => table(starts.get(mesh)!.inst, mesh.grid!.rows, mesh.grid!.columns),
    corners(mesh) {
      const n = mesh.v, from = vertexStart + starts.get(mesh)!.v, run = (k: number) => from + k * vertices;
      const position = new Uint16Array(n * 4), normal = new Uint8Array(n * 4), uv = new Int16Array(n * 2);
      for (let k = 0; k < 3; k++) undo(run(k * 2), run(k * 2 + 1), n, position, k, 4);
      for (let k = 0; k < 2; k++) undo(run(6 + k * 2), run(7 + k * 2), n, uv, k, 2);
      const material = run(10), random = run(11), nx = run(12), ny = run(13), sky = run(14), bounce = run(15), light = mesh.light ?? 4;
      for (let k = 0, s = 0, b = 0; k < n; k++) {
        s = (s + step(bytes[sky + k])) & 0xff; b = (b + step(bytes[bounce + k])) & 0xff;
        position[k * 4 + 3] = bytes[material + k] | (bytes[random + k] << 8);
        normal[k * 4] = bytes[nx + k] ^ 128; normal[k * 4 + 1] = bytes[ny + k] ^ 128; normal[k * 4 + 2] = Math.min(255, s * light); normal[k * 4 + 3] = Math.min(255, b * light);
      }
      return { position, normal, uv };
    },
    indices(mesh) {
      const n = mesh.i, a = cornerStart + starts.get(mesh)!.i, b = a + corners, c = b + corners, out = mesh.v < 65536 ? new Uint16Array(n) : new Uint32Array(n);
      for (let k = 0, top = 0; k < n; k++) { const back = bytes[a + k] | (bytes[b + k] << 8) | (bytes[c + k] << 16); out[k] = top - back; if (!back) top++; }
      return out;
    },
    placed(mesh) {
      const { n, lo, s = 1, step: grid, rise, size = 1, even, turn } = mesh.inst!, out = new Float32Array(n * 10), start = starts.get(mesh)!.inst;
      for (let j = 0; j < (grid ? 3 : 10); j++) undo(start + j * 2 * n, start + (j * 2 + 1) * n, n, out, j, 10);
      const sizes = start + 6 * n, turns = sizes + (even ? 1 : 3) * n;
      for (let k = 0; k < n; k++) {
        const o = k * 10;
        for (let j = 0; j < 3; j++) {
          out[o + j] = out[o + j] * (grid ? (j === 2 ? rise! : grid) : s / 65535) + lo[j];
          out[o + 3 + j] = grid ? bytes[sizes + (even ? 0 : j * n) + k] / size : halfFloat(out[o + 3 + j]);
        }
        if (grid) {
          const angle = turn ? (bytes[turns + k] / 256) * 2 * Math.PI : k * GOLDEN_ANGLE;
          out[o + 6] = out[o + 7] = 0; out[o + 8] = Math.sin(angle / 2); out[o + 9] = Math.cos(angle / 2);
        } else {
          let l = 0;
          for (let j = 6; j < 10; j++) { const q = out[o + j]; out[o + j] = q > 32767 ? q - 65536 : q; l += out[o + j] ** 2; }
          l = Math.sqrt(l);
          for (let j = 6; j < 10; j++) out[o + j] /= l;
        }
      }
      return out;
    },
    rows: (name) => new Int16Array(buffer.slice(tables[name], tables[name] + (header[name] ?? 0) * 2)),
  };
}
