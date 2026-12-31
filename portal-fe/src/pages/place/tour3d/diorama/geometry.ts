import * as THREE from 'three';
import type { Pack, PackMesh } from './container';

/** Three tight GPU buffers: aP position + (material, random), aN octahedral normal + baked sky and bounce light, aU uv. */
export function packGeometry(pack: Pack, mesh: PackMesh): THREE.BufferGeometry {
  const { position, normal, uv } = pack.corners(mesh);
  const geometry = new THREE.BufferGeometry();
  const p = new THREE.BufferAttribute(position, 4, true);
  geometry.setAttribute('position', p);
  geometry.setAttribute('aP', p);
  geometry.setAttribute('aN', new THREE.BufferAttribute(normal, 4, true));
  geometry.setAttribute('aU', new THREE.BufferAttribute(uv, 2, false));
  geometry.setIndex(new THREE.BufferAttribute(pack.indices(mesh), 1));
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
/** Land drawn from its heights. The formulas for x and y are those of land.py `ground_mesh` and `horizon`. */
function terrainGeometry(pack: Pack, mesh: PackMesh, radius: number): THREE.BufferGeometry {
  const { rows, columns, far } = mesh.grid!, steps = pack.heights(mesh), land = rows * columns, n = land + (far ? columns : 0);
  const position = new Float32Array(n * 4), normal = new Float32Array(n * 4), sum = new Float32Array(n * 3), index = new Uint16Array((rows - (far ? 0 : 1)) * (columns - 1) * 6);
  for (let row = 0, k = 0; row < rows; row++) for (let column = 0; column < columns; column++, k++) {
    const o = k * 4, turn = (column / (columns - 1)) * 2 * Math.PI - Math.PI, out = far ? (far / radius) ** (row / (rows - 1)) : 1;
    const reach = far ? (radius / Math.max(Math.abs(Math.sin(turn)), Math.abs(Math.cos(turn)))) * out : 0;
    position[o] = far ? reach * Math.sin(turn) : (row / (rows - 1)) * 2 * radius - radius;
    position[o + 1] = far ? reach * Math.cos(turn) : (column / (columns - 1)) * 2 * radius - radius;
    position[o + 2] = steps[k] * mesh.s * out + mesh.lo[2];
    position[o + 3] = mesh.paint! / 65535;
  }
  // One more ring under the edge of the ground, so that no sky shows through the seam from either side.
  for (let k = land; k < n; k++) position.set([position[(k - land) * 4] * 0.985, position[(k - land) * 4 + 1] * 0.985, position[(k - land) * 4 + 2] - 0.3, mesh.paint! / 65535], k * 4);
  for (let row = far ? -1 : 0, at = 0; row < rows - 1; row++) for (let column = 0; column < columns - 1; column++) {
    const b = (row + 1) * columns + column, a = row < 0 ? land + column : b - columns;
    // Hills wind the other way round, as land.py builds them; the surface is drawn from both sides.
    for (const corner of far ? [b, b + 1, a + 1, b, a + 1, a] : [a, b, b + 1, a, b + 1, a + 1]) index[at++] = corner;
  }
  // Smooth normals as the generator makes them: every square adds the cross product of its diagonals to its four corners.
  const span = (from: number, to: number) => [0, 1, 2].map((j) => position[to * 4 + j] - position[from * 4 + j]);
  for (let row = 0; row < rows - 1; row++) for (let column = 0; column < columns - 1; column++) {
    const a = row * columns + column, b = a + columns, u = span(a, b + 1), v = span(b, a + 1);
    for (const corner of [a, b, b + 1, a + 1]) for (let j = 0; j < 3; j++) sum[corner * 3 + j] += u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3];
  }
  for (let k = 0; k < n; k++) {
    const x = sum[k * 3], y = sum[k * 3 + 1], z = sum[k * 3 + 2], l = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1;
    let nx = x / l, ny = y / l;
    if (z < 0) [nx, ny] = [(1 - Math.abs(ny)) * (nx >= 0 ? 1 : -1), (1 - Math.abs(nx)) * (ny >= 0 ? 1 : -1)];
    // The layout of the byte normals without their rounding.
    normal.set([(nx * 127 + 128) / 255, (ny * 127 + 128) / 255, 1, 0], k * 4);
  }
  const geometry = new THREE.BufferGeometry(), p = new THREE.BufferAttribute(position, 4);
  geometry.setAttribute('position', p);
  geometry.setAttribute('aP', p);
  geometry.setAttribute('aN', new THREE.BufferAttribute(normal, 4));
  geometry.setAttribute('aU', new THREE.BufferAttribute(new Int16Array(n * 2), 2, false));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.computeBoundingBox();
  geometry.computeBoundingSphere();
  return geometry;
}
const local = (mesh: PackMesh) => new THREE.Matrix4().makeScale(mesh.s, mesh.s, mesh.s).setPosition(...mesh.lo);

export function packObject(pack: Pack, mesh: PackMesh, material: THREE.Material): THREE.Mesh {
  if (mesh.grid) return new THREE.Mesh(terrainGeometry(pack, mesh, pack.header.R!), material);
  if (mesh.runs) return new THREE.Mesh(joinedGeometry(pack, mesh), material);
  const geometry = packGeometry(pack, mesh);
  if (!mesh.inst) {
    const object = new THREE.Mesh(geometry, material);
    object.matrixAutoUpdate = false;
    object.matrix.copy(local(mesh));
    return object;
  }
  const offset = local(mesh), matrix = new THREE.Matrix4(), places = packPlaces(pack, mesh);
  const object = new THREE.InstancedMesh(geometry, material, places.length / 16);
  for (let i = 0; i < object.count; i++) object.setMatrixAt(i, matrix.fromArray(places, i * 16).multiply(offset));
  object.computeBoundingSphere();
  return object;
}
/** Where the copies of a mesh stand, as one 4 x 4 matrix each. */
export function packPlaces(pack: Pack, mesh: PackMesh): Float32Array {
  const placed = pack.placed(mesh), n = placed.length / 10, places = new Float32Array(n * 16);
  const matrix = new THREE.Matrix4(), position = new THREE.Vector3(), turn = new THREE.Quaternion(), scale = new THREE.Vector3();
  for (let i = 0; i < n; i++) matrix.compose(position.fromArray(placed, i * 10), turn.fromArray(placed, i * 10 + 6), scale.fromArray(placed, i * 10 + 3)).toArray(places, i * 16);
  return places;
}
