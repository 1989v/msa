import * as THREE from 'three';
import type { Pack, PackMesh } from './container';

/**
 * Splits the 16-byte vertex into three tight GPU buffers:
 * aP position + (material, random), aN octahedral normal + baked sky and bounce light, aU uv.
 */
export function packGeometry(pack: Pack, mesh: PackMesh): THREE.BufferGeometry {
  const bytes = pack.vertices(mesh.v);
  const n = mesh.v.n;
  const position = new Uint16Array(n * 4), normal = new Uint8Array(n * 4), uv = new Int16Array(n * 2);
  const words = new Uint16Array(bytes.buffer), signed = new Int16Array(bytes.buffer), small = new Int8Array(bytes.buffer);
  for (let i = 0; i < n; i++) {
    const w = i * 8, b = i * 16;
    position[i * 4] = words[w]; position[i * 4 + 1] = words[w + 1]; position[i * 4 + 2] = words[w + 2]; position[i * 4 + 3] = words[w + 3];
    normal[i * 4] = small[b + 8] + 128; normal[i * 4 + 1] = small[b + 9] + 128; normal[i * 4 + 2] = bytes[b + 10]; normal[i * 4 + 3] = bytes[b + 11];
    uv[i * 2] = signed[w + 6]; uv[i * 2 + 1] = signed[w + 7];
  }
  const geometry = new THREE.BufferGeometry();
  const p = new THREE.BufferAttribute(position, 4, true);
  geometry.setAttribute('position', p);
  geometry.setAttribute('aP', p);
  geometry.setAttribute('aN', new THREE.BufferAttribute(normal, 4, true));
  geometry.setAttribute('aU', new THREE.BufferAttribute(uv, 2, false));
  geometry.setIndex(new THREE.BufferAttribute(pack.indices(mesh.i), 1));
  geometry.boundingBox = new THREE.Box3(new THREE.Vector3(0, 0, 0), new THREE.Vector3(1, 1, 1));
  geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0.5, 0.5, 0.5), 0.87);
  return geometry;
}
/** Buildings stored in their own axes, turned into place. */
function joinedGeometry(pack: Pack, mesh: PackMesh): THREE.BufferGeometry {
  const geometry = packGeometry(pack, mesh), source = geometry.getAttribute('position').array as Uint16Array, normal = geometry.getAttribute('aN').array as Uint8Array;
  const position = new Float32Array(source.length);
  let at = 0;
  for (const [count, x, y, z, turn] of mesh.runs!) {
    const c = Math.cos(turn), s = Math.sin(turn);
    for (const end = at + count; at < end; at++) {
      const o = at * 4, px = source[o] / 65535 * mesh.s + mesh.lo[0], py = source[o + 1] / 65535 * mesh.s + mesh.lo[1];
      position[o] = px * c - py * s + x; position[o + 1] = px * s + py * c + y; position[o + 2] = source[o + 2] / 65535 * mesh.s + mesh.lo[2] + z; position[o + 3] = source[o + 3] / 65535;
      let nx = (normal[o] - 128) / 127, ny = (normal[o + 1] - 128) / 127;
      const nz = 1 - Math.abs(nx) - Math.abs(ny);
      if (nz < 0) [nx, ny] = [(1 - Math.abs(ny)) * (nx >= 0 ? 1 : -1), (1 - Math.abs(nx)) * (ny >= 0 ? 1 : -1)];
      let qx = nx * c - ny * s, qy = nx * s + ny * c;
      const l = Math.abs(qx) + Math.abs(qy) + Math.abs(nz);
      qx /= l; qy /= l;
      if (nz < 0) [qx, qy] = [(1 - Math.abs(qy)) * (qx >= 0 ? 1 : -1), (1 - Math.abs(qx)) * (qy >= 0 ? 1 : -1)];
      normal[o] = Math.round(qx * 127) + 128; normal[o + 1] = Math.round(qy * 127) + 128;
    }
  }
  const p = new THREE.BufferAttribute(position, 4);
  geometry.setAttribute('position', p);
  geometry.setAttribute('aP', p);
  geometry.computeBoundingBox();
  geometry.computeBoundingSphere();
  return geometry;
}
const local = (mesh: PackMesh) => new THREE.Matrix4().makeScale(mesh.s, mesh.s, mesh.s).setPosition(...mesh.lo);

export function packObject(pack: Pack, mesh: PackMesh, material: THREE.Material): THREE.Mesh {
  if (mesh.runs) return new THREE.Mesh(joinedGeometry(pack, mesh), material);
  const geometry = packGeometry(pack, mesh);
  if (!mesh.inst) {
    const object = new THREE.Mesh(geometry, material);
    object.matrixAutoUpdate = false;
    object.matrix.copy(local(mesh));
    return object;
  }
  const offset = local(mesh), matrix = new THREE.Matrix4(), places = packPlaces(pack, mesh.inst);
  const object = new THREE.InstancedMesh(geometry, material, places.length / 16);
  for (let i = 0; i < object.count; i++) object.setMatrixAt(i, matrix.fromArray(places, i * 16).multiply(offset));
  object.computeBoundingSphere();
  return object;
}
/** Where the copies of a mesh stand, as one 4 x 4 matrix each. */
export function packPlaces(pack: Pack, { b, lo, s }: NonNullable<PackMesh['inst']>): Float32Array {
  const bytes = pack.vertices(b), view = new DataView(bytes.buffer), places = new Float32Array(b.n * 16);
  const matrix = new THREE.Matrix4(), position = new THREE.Vector3(), turn = new THREE.Quaternion(), scale = new THREE.Vector3(), half = THREE.DataUtils.fromHalfFloat;
  for (let i = 0; i < b.n; i++) {
    const at = i * 20;
    position.set(view.getUint16(at, true) / 65535 * s + lo[0], view.getUint16(at + 2, true) / 65535 * s + lo[1], view.getUint16(at + 4, true) / 65535 * s + lo[2]);
    scale.set(half(view.getUint16(at + 6, true)), half(view.getUint16(at + 8, true)), half(view.getUint16(at + 10, true)));
    turn.set(view.getInt16(at + 12, true), view.getInt16(at + 14, true), view.getInt16(at + 16, true), view.getInt16(at + 18, true)).normalize();
    matrix.compose(position, turn, scale).toArray(places, i * 16);
  }
  return places;
}
