import * as THREE from 'three';
import type { Pack } from './container';

/** One house of the joined mesh: its place, its size and a switch for its part of the mesh. */
export interface Home { id: string; c: [number, number, number]; a: number; r: number; h: number; show(on: boolean): void }

/** The village houses of a scene. `world` holds the mesh in which they are joined. */
export function gatherHomes({ header }: Pick<Pack, 'header'>, world: THREE.Object3D): Home[] {
  const mesh = header.meshes.find(({ runs }) => runs), object = world.getObjectByName('halls') as THREE.Mesh | undefined;
  if (!header.homes || !mesh?.runs || !object) return [];
  const { types, of } = header.homes, index = object.geometry.getIndex()!, position = object.geometry.getAttribute('position'), whole = index.array.slice(), homes: Home[] = [];
  let vertex = 0, corner = 0;
  mesh.runs.forEach(([count, x, y, z, a], k) => {
    const from = corner, start = vertex;
    vertex += count;
    while (corner < whole.length && whole[corner] < vertex) corner++;
    if (of[k] < 0) return;
    const end = corner;
    let r = 0, h = 0;
    for (let v = start; v < vertex; v++) { r = Math.max(r, Math.hypot(position.getX(v) - x, position.getY(v) - y)); h = Math.max(h, position.getZ(v) - z); }
    homes.push({
      id: types[of[k]], c: [x, y, z], a, r, h,
      show(on) {
        // A hidden house keeps its corners but every triangle of it shrinks to a point.
        if (on) index.array.set(whole.subarray(from, end), from); else index.array.fill(start, from, end);
        index.addUpdateRange(from, end - from);
        index.needsUpdate = true;
      },
    });
  });
  return homes;
}
