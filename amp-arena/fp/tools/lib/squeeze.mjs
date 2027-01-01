// glTF 의 형상을 압축한다 (EXT_meshopt_compression). 푸는 쪽은 world/assets.ts 의 MeshoptDecoder 다.
// 푼 뒤에도 소수(Float32)로 나오게 눌러, 형상을 합치거나 재는 코드가 압축 전과 같은 값을 읽는다.
import { MeshoptEncoder } from 'meshoptimizer';
await MeshoptEncoder.ready;

const SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const TYPES = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
/** 남기는 것과 소수 자리(비트). 접선은 그릴 때 구할 수 있어 뺀다. */
const BITS = { POSITION: 15, NORMAL: 10, TEXCOORD_0: 15 };

function read(gltf, buffers, index) {
  const a = gltf.accessors[index], v = gltf.bufferViews[a.bufferView], n = SIZE[a.type], T = TYPES[a.componentType];
  const step = v.byteStride ?? n * T.BYTES_PER_ELEMENT, out = new T(a.count * n), from = buffers[v.buffer];
  const view = new DataView(from.buffer, from.byteOffset), at = (v.byteOffset ?? 0) + (a.byteOffset ?? 0);
  const get = { 5121: (o) => view.getUint8(o), 5123: (o) => view.getUint16(o, true), 5125: (o) => view.getUint32(o, true), 5126: (o) => view.getFloat32(o, true) }[a.componentType];
  for (let i = 0; i < a.count; i++) for (let k = 0; k < n; k++) out[i * n + k] = get(at + i * step + k * T.BYTES_PER_ELEMENT);
  return { data: out, n };
}

/** 정점을 새 순서로 옮긴다. */
function reorder(data, n, remap, count) {
  const out = new data.constructor(count * n);
  for (let i = 0; i < remap.length; i++) if (remap[i] !== 0xffffffff) for (let k = 0; k < n; k++) out[remap[i] * n + k] = data[i * n + k];
  return out;
}

/** 합이 꼭 255 인 가중치 넷. */
function weights(data) {
  const out = new Uint8Array(data.length);
  for (let i = 0; i < data.length; i += 4) {
    const sum = data[i] + data[i + 1] + data[i + 2] + data[i + 3] || 1;
    let left = 255, top = 0;
    for (let k = 0; k < 4; k++) { out[i + k] = Math.round((data[i + k] / sum) * 255); left -= out[i + k]; if (data[i + k] > data[i + top]) top = k; }
    out[i + top] += left;
  }
  return out;
}

const bytes = (a) => new Uint8Array(a.buffer, a.byteOffset, a.byteLength);

/** gltf 를 제자리에서 바꾸고 새 이진 덩어리를 돌려준다. extra 는 그대로 이어 붙일 것(묶인 그림): [{ data, done(뷰 번호) }]. */
export function squeeze(gltf, buffers, extra = []) {
  const views = [], accessors = [], chunks = [];
  let length = 0, full = 0;
  const append = (data) => { const at = length, pad = (4 - (data.length % 4)) % 4; chunks.push(data, new Uint8Array(pad)); length += data.length + pad; return at; };
  const packed = (data, count, stride, mode, filter) => {
    const code = MeshoptEncoder.encodeGltfBuffer(data, count, stride, mode, 0);
    views.push({
      buffer: 1, byteOffset: full, byteLength: count * stride, ...(mode === 'ATTRIBUTES' ? { byteStride: stride } : {}),
      extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: append(code), byteLength: code.length, byteStride: stride, count, mode, ...(filter ? { filter } : {}) } },
    });
    full += count * stride + ((4 - ((count * stride) % 4)) % 4);
    return views.length - 1;
  };
  const plain = (data) => { views.push({ buffer: 0, byteOffset: append(data), byteLength: data.length }); return views.length - 1; };

  for (const mesh of gltf.meshes) for (const p of mesh.primitives) {
    const list = Object.entries(p.attributes).filter(([name]) => name in BITS || name === 'JOINTS_0' || name === 'WEIGHTS_0').map(([name, i]) => [name, i, read(gltf, buffers, i)]);
    const before = gltf.accessors[p.attributes.POSITION].count;
    const index = p.indices === undefined ? Uint32Array.from({ length: before }, (_, i) => i) : Uint32Array.from(read(gltf, buffers, p.indices).data);
    const [remap, count] = MeshoptEncoder.reorderMesh(index, true, true);
    p.attributes = {};
    for (const [name, i, { data, n }] of list) {
      const moved = reorder(data, n, remap, count), old = gltf.accessors[i];
      if (name in BITS) {
        const code = MeshoptEncoder.encodeFilterExp(moved, count, n * 4, BITS[name], 'SharedComponent');
        accessors.push({ bufferView: packed(code, count, n * 4, 'ATTRIBUTES', 'EXPONENTIAL'), componentType: 5126, count, type: old.type, ...(name === 'POSITION' ? { min: old.min, max: old.max } : {}) });
      } else {
        const small = name === 'WEIGHTS_0' ? weights(moved) : Uint8Array.from(moved);
        accessors.push({ bufferView: packed(small, count, 4, 'ATTRIBUTES'), componentType: 5121, count, type: 'VEC4', ...(name === 'WEIGHTS_0' ? { normalized: true } : {}) });
      }
      p.attributes[name] = accessors.length - 1;
    }
    const short = count <= 65535, order = short ? Uint16Array.from(index) : index;
    accessors.push({ bufferView: packed(bytes(order), order.length, short ? 2 : 4, 'TRIANGLES'), componentType: short ? 5123 : 5125, count: order.length, type: 'SCALAR' });
    p.indices = accessors.length - 1;
  }
  for (const skin of gltf.skins ?? []) {
    const { data } = read(gltf, buffers, skin.inverseBindMatrices);
    accessors.push({ bufferView: plain(bytes(data)), componentType: 5126, count: data.length / 16, type: 'MAT4' });
    skin.inverseBindMatrices = accessors.length - 1;
  }
  for (const { data, done } of extra) done(plain(data));
  gltf.accessors = accessors; gltf.bufferViews = views;
  // 둘째 덩어리는 푼 뒤의 크기만 알리는 빈자리다
  gltf.buffers = [{ byteLength: length }, { byteLength: full, extensions: { EXT_meshopt_compression: { fallback: true } } }];
  for (const key of ['extensionsUsed', 'extensionsRequired']) gltf[key] = [...new Set([...(gltf[key] ?? []), 'EXT_meshopt_compression'])];
  return Buffer.concat(chunks);
}

export function readGlb(file) {
  const json = file.readUInt32LE(12);
  return { gltf: JSON.parse(file.toString('utf8', 20, 20 + json)), bin: file.subarray(20 + json + 8) };
}

export function writeGlb(gltf, bin) {
  let json = Buffer.from(JSON.stringify(gltf));
  json = Buffer.concat([json, Buffer.alloc((4 - (json.length % 4)) % 4, 0x20)]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8);
  head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + json.length + bin.length, 8); head.writeUInt32LE(json.length, 12); head.writeUInt32LE(0x4e4f534a, 16);
  mid.writeUInt32LE(bin.length, 0); mid.writeUInt32LE(0x004e4942, 4);
  return Buffer.concat([head, json, mid, bin]);
}
