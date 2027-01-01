// Mesh2Motion 의 사람 동작(CC0)을 받아 원하는 시각의 뼈 위치를 읽는다. gait.mjs 와 reacts.mjs 가 같이 쓴다.
import { existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import * as THREE from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const SOURCE = 'https://raw.githubusercontent.com/Mesh2Motion/mesh2motion-app/342da14956893dab0d2a4687588c2ce09f423e01/static/assets/human/animations';
/** 받은 GLB 를 두는 폴더. 명령에 적지 않으면 임시 폴더다. */
const cache = process.argv[2] ? resolve(process.argv[2]) : mkdtempSync(join(tmpdir(), 'mesh2motion-'));
mkdirSync(cache, { recursive: true });
await MeshoptDecoder.ready;

/** 동작 하나. pose(초) 로 자세를 잡고 at(뼈 이름) 으로 그 뼈의 위치를 읽는다. */
export async function load(name) {
  const file = join(cache, `${name}.glb`);
  if (!existsSync(file)) {
    const res = await fetch(`${SOURCE}/${name}.glb`, { headers: { 'user-agent': 'asset-fetch/0.1' } });
    if (!res.ok) throw new Error(`${name}: HTTP ${res.status}`);
    writeFileSync(file, Buffer.from(await res.arrayBuffer()));
  }
  const raw = readFileSync(file), jsonLength = raw.readUInt32LE(12);
  const gltf = JSON.parse(raw.subarray(20, 20 + jsonLength).toString()), bin = raw.subarray(28 + jsonLength);
  const views = gltf.bufferViews.map((v) => {
    const packed = v.extensions?.EXT_meshopt_compression;
    const slice = (o) => new Uint8Array(bin.subarray(o.byteOffset ?? 0, (o.byteOffset ?? 0) + o.byteLength));
    if (!packed) return slice(v);
    const out = new Uint8Array(packed.count * packed.byteStride);
    MeshoptDecoder.decodeGltfBuffer(out, packed.count, packed.byteStride, slice(packed), packed.mode, packed.filter);
    return out;
  });
  const read = (index) => {
    const a = gltf.accessors[index], u = views[a.bufferView], d = new DataView(u.buffer, u.byteOffset, u.byteLength);
    const n = { SCALAR: 1, VEC3: 3, VEC4: 4 }[a.type], short = a.componentType === 5122, size = short ? 2 : 4, stride = gltf.bufferViews[a.bufferView].byteStride ?? n * size;
    return Array.from({ length: a.count }, (_, k) => Array.from({ length: n }, (_, j) => {
      const at = (a.byteOffset ?? 0) + stride * k + j * size;
      return short ? Math.max(-1, d.getInt16(at, true) / 32767) : d.getFloat32(at, true);
    }));
  };
  const nodes = gltf.nodes.map((n) => {
    const o = new THREE.Object3D();
    if (n.translation) o.position.fromArray(n.translation);
    if (n.rotation) o.quaternion.fromArray(n.rotation);
    if (n.scale) o.scale.fromArray(n.scale);
    return o;
  });
  gltf.nodes.forEach((n, i) => (n.children ?? []).forEach((c) => nodes[i].add(nodes[c])));
  const named = Object.fromEntries(gltf.nodes.map((n, i) => [n.name, nodes[i]]));
  const root = nodes[gltf.scenes[gltf.scene ?? 0].nodes[0]];
  const { channels, samplers } = gltf.animations[0];
  const tracks = channels.map((c) => ({ node: nodes[c.target.node], path: c.target.path, t: read(samplers[c.sampler].input).map((x) => x[0]), v: read(samplers[c.sampler].output) }));
  const length = Math.max(...tracks.map((k) => k.t.at(-1)));
  const pose = (time) => {
    for (const { node, path, t, v } of tracks) {
      let i = 0;
      while (i < t.length - 2 && t[i + 1] <= time) i++;
      const next = Math.min(i + 1, t.length - 1), f = next > i ? THREE.MathUtils.clamp((time - t[i]) / (t[next] - t[i]), 0, 1) : 0;
      if (path === 'rotation') node.quaternion.fromArray(v[i]).slerp(new THREE.Quaternion().fromArray(v[next]), f);
      else (path === 'translation' ? node.position : node.scale).fromArray(v[i]).lerp(new THREE.Vector3().fromArray(v[next]), f);
    }
    root.updateMatrixWorld(true);
  };
  return { length, pose, at: (bone) => named[bone].getWorldPosition(new THREE.Vector3()) };
}

const rest = await load('rest-pose');
rest.pose(0);
const span = (a, b) => rest.at(a).distanceTo(rest.at(b));
/** 선 자세의 다리 길이, 팔 길이, 발목 높이, 골반 높이(m). */
export const LEG = span('thigh_l', 'calf_l') + span('calf_l', 'foot_l');
export const ARM = span('upperarm_l', 'lowerarm_l') + span('lowerarm_l', 'hand_l');
export const ANKLE = rest.at('foot_l').y, PELVIS = rest.at('pelvis').y;
export const r3 = (v) => v.toArray().map((x) => Math.round(x * 1000) / 1000);
/** 왼쪽에서 오른쪽을 잇는 선이 돌아간 각(도, + 가 왼쪽). */
export const yawOf = (left, right) => { const d = left.clone().sub(right); return Math.round(THREE.MathUtils.radToDeg(Math.atan2(-d.z, d.x)) * 10) / 10; };
