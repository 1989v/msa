import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

export interface Slice { o: number; l: number; n: number; s: number }
export interface PackMesh {
  name: string;
  node?: number;
  v: Slice;
  i: Slice;
  lo: [number, number, number];
  s: number;
  inst?: { b: Slice; lo: [number, number, number]; s: number };
  /** Whole buildings joined in one mesh, each in its own axes: [vertices, east, north, up, turn]. */
  runs?: [number, number, number, number, number][];
}
/** A named building: centre, turn about the vertical, radius, height above the centre, the side and rise it is seen best from, and its markers [term, x, y, z, outward x, y, z] in its own axes. */
export interface PackNode { id: string; name: string; c: [number, number, number]; a: number; r: number; h: number; v: [number, number]; e?: [number, number, number]; parts: [string, number, number, number, number, number, number][] }
export interface PackHeader {
  v: 3;
  meshes: PackMesh[];
  id?: string;
  mats?: string[];
  R?: number;
  nodes?: PackNode[];
  /** Opening camera, east/north/up: eye then target. */
  view?: [number, number, number, number, number, number];
  near?: Record<string, string>;
  ground?: string;
  /** The open water here is sea rather than a pond or a river. */
  sea?: boolean;
  /** Ground height in decimetres, columns west to east, each south to north. */
  relief?: { n: number; z: number[] };
  /** Drawing records of ordinary buildings and of walls, see drawn.ts. */
  city?: Slice;
  walls?: Slice;
}
export interface Pack { header: PackHeader; vertices(slice: Slice): Uint8Array; indices(slice: Slice): Uint16Array | Uint32Array; rows(slice: Slice): Int16Array }

/** Reads one `.dio` container. The server marks the file as gzip, so the browser has already inflated it. */
export async function readPack(url: string, signal?: AbortSignal): Promise<Pack> {
  const response = await fetch(url, { signal });
  if (!response.ok) throw new Error(`Diorama pack unavailable: ${response.status}`);
  let buffer = await response.arrayBuffer();
  const first = new Uint8Array(buffer, 0, 2);
  if (first[0] === 0x1f && first[1] === 0x8b)
    buffer = await new Response(new Blob([buffer]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  await MeshoptDecoder.ready;
  if (new TextDecoder().decode(new Uint8Array(buffer, 0, 4)) !== 'DIO3') throw new Error('Not a diorama pack');
  const length = new DataView(buffer).getUint32(4, true);
  const header = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, length))) as PackHeader;
  const start = 8 + length;
  const part = (slice: Slice) => new Uint8Array(buffer, start + slice.o, slice.l);
  return {
    header,
    rows: (slice) => new Int16Array(buffer.slice(start + slice.o, start + slice.o + slice.l)),
    vertices(slice) {
      const out = new Uint8Array(slice.n * slice.s);
      MeshoptDecoder.decodeVertexBuffer(out, slice.n, slice.s, part(slice));
      return out;
    },
    indices(slice) {
      const out = new Uint8Array(slice.n * slice.s);
      MeshoptDecoder.decodeIndexBuffer(out, slice.n, slice.s, part(slice));
      return slice.s === 2 ? new Uint16Array(out.buffer) : new Uint32Array(out.buffer);
    },
  };
}
