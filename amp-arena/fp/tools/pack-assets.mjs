// 원본(assets-raw)을 게임이 받는 모양(public/assets)으로 줄인다. 개발 서버와 출시본이 같은 파일을 쓴다.
//   그림은 화면에 보이는 크기의 WebP 로, 형상은 압축해서, 재질만 쓰는 glTF 는 형상을 삼각형 하나로,
//   하늘은 8비트 사진 한 장과 작은 환경광 HDR 로 바꾼다. 인물에서는 그리지 않는 속눈썹·치아·혀를 뺀다.
// 쓰는 법: node tools/pack-assets.mjs   (cwebp 와 magick 이 있어야 한다: brew install webp imagemagick)
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { FloatType } from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { readGlb, squeeze, writeGlb } from './lib/squeeze.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const source = join(root, 'assets-raw'), target = join(root, 'public', 'assets'), raw = join(source, 'ph'), out = join(target, 'ph');
const manifest = JSON.parse(readFileSync(join(root, 'assets.manifest.json'), 'utf8'));
const surfaces = new Set(manifest.textures.map((t) => t.id));
const temp = mkdtempSync(join(tmpdir(), 'fp-pack-'));

/** 늘 발밑에 넓게 보이는 바닥만 2048 로 둔다. */
const FLOOR = 'concrete_floor_worn_001';
const isNormal = (name) => /_nor_gl|_normal$/.test(name), isGrey = (name) => /_(arm|rough|metal|ao)_/.test(name);

/** 그림 한 장을 줄인다. 거칠기처럼 색이 아닌 것은 더 작게 해도 눈에 띄지 않는다. */
function webp(from, to, name, width) {
  const have = Number(execFileSync('magick', ['identify', '-format', '%w', from], { encoding: 'utf8' }));
  const size = isGrey(name) ? width / 2 : width, q = isNormal(name) ? 76 : isGrey(name) ? 70 : 80;
  execFileSync('cwebp', ['-quiet', '-q', String(q), '-alpha_q', '80', '-m', '6', '-sharp_yuv', ...(have > size ? ['-resize', String(size), '0'] : []), from, '-o', to]);
}

/** 재질만 쓰는 glTF 의 형상: 삼각형 하나. 법선과 UV 가 있어야 재질이 그대로 만들어진다. */
function triangle(gltf) {
  const data = new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]);
  const view = (offset, length) => ({ buffer: 0, byteOffset: offset, byteLength: length });
  const material = gltf.meshes[0].primitives[0].material;
  gltf.buffers = [{ byteLength: data.byteLength, uri: `data:application/octet-stream;base64,${Buffer.from(data.buffer).toString('base64')}` }];
  gltf.bufferViews = [view(0, 36), view(36, 36), view(72, 24)];
  gltf.accessors = [
    { bufferView: 0, componentType: 5126, count: 3, type: 'VEC3', min: [0, 0, 0], max: [1, 1, 0] },
    { bufferView: 1, componentType: 5126, count: 3, type: 'VEC3' }, { bufferView: 2, componentType: 5126, count: 3, type: 'VEC2' },
  ];
  gltf.meshes = [{ primitives: [{ attributes: { POSITION: 0, NORMAL: 1, TEXCOORD_0: 2 }, material }] }];
  gltf.nodes = [{ mesh: 0 }]; gltf.scenes = [{ nodes: [0] }]; gltf.scene = 0;
}

function pack(id, extra = []) {
  const from = join(raw, id), to = join(out, id);
  mkdirSync(join(to, 'textures'), { recursive: true });
  const gltf = JSON.parse(readFileSync(join(from, `${id}.gltf`), 'utf8'));
  const names = new Set((gltf.images ?? []).map((image) => image.uri.split('/').pop()));
  for (const name of readdirSync(join(from, 'textures'))) if (extra.some((key) => name.includes(`_${key}_`))) names.add(name);
  for (const image of gltf.images ?? []) { image.uri = image.uri.replace(/\.(jpg|png)$/, '.webp'); image.mimeType = 'image/webp'; }
  if (surfaces.has(id)) triangle(gltf);
  else {
    const bin = squeeze(gltf, gltf.buffers.map((b) => readFileSync(join(from, b.uri))));
    gltf.buffers[0].uri = `${id}.bin`;
    writeFileSync(join(to, `${id}.bin`), bin);
  }
  writeFileSync(join(to, `${id}.gltf`), JSON.stringify(gltf));
  for (const name of names) webp(join(from, 'textures', name), join(to, 'textures', name.replace(/\.(jpg|png)$/, '.webp')), name, id === FLOOR ? 2048 : 1024);
}

/** 인물 GLB: 그리지 않는 조각과 그 그림을 빼고, 남은 그림과 형상을 줄인다. */
const HIDDEN = /eyelashes|teeth|tongue/;
function packFighter(file) {
  const { gltf, bin } = readGlb(readFileSync(join(source, 'char', file)));
  const meshes = gltf.meshes.map((mesh, i) => ({ mesh, i })).filter(({ i }) => !gltf.nodes.some((n) => n.mesh === i && HIDDEN.test(n.name)));
  const gone = new Set(gltf.nodes.flatMap((n, i) => (n.mesh !== undefined && !meshes.some((m) => m.i === n.mesh) ? [i] : [])));
  for (const node of gltf.nodes) {
    if (node.mesh !== undefined) { const at = meshes.findIndex((m) => m.i === node.mesh); if (at < 0) { delete node.mesh; delete node.skin; } else node.mesh = at; }
    if (node.children) node.children = node.children.filter((c) => !gone.has(c));
  }
  for (const scene of gltf.scenes) scene.nodes = scene.nodes.filter((n) => !gone.has(n));
  gltf.meshes = meshes.map((m) => m.mesh);
  // 남은 재질이 쓰는 그림만 담는다
  const used = new Set(gltf.meshes.flatMap((m) => m.primitives.map((p) => p.material)));
  const maps = JSON.stringify(gltf.materials.filter((_, i) => used.has(i))), wanted = new Set([...maps.matchAll(/"index":(\d+)/g)].map((m) => Number(m[1])));
  const imageOf = (t) => t.extensions?.EXT_texture_webp?.source ?? t.source;
  const images = new Set(gltf.textures.filter((_, i) => wanted.has(i)).map(imageOf));
  const extra = gltf.images.map((image, i) => {
    const view = gltf.bufferViews[image.bufferView], from = join(temp, 'in.webp'), to = join(temp, 'out.webp');
    writeFileSync(from, images.has(i) ? bin.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength) : '');
    if (images.has(i)) webp(from, to, image.name, 1024);
    return { data: images.has(i) ? readFileSync(to) : Buffer.from(BLANK, 'base64'), done: (v) => { image.bufferView = v; } };
  });
  mkdirSync(join(target, 'char'), { recursive: true });
  writeFileSync(join(target, 'char', file), writeGlb(gltf, squeeze(gltf, [bin], extra)));
}
/** 안 쓰는 그림의 자리를 지키는 1×1 WebP. */
const BLANK = 'UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAEAcQERGIiP4HAA==';

/** 하늘 사진의 가장 밝은 값. 넘는 것은 어차피 흰색으로 타서 자른다. environment.ts 의 SKY_RANGE 와 같아야 한다. */
const SKY_RANGE = 6;
function packSky(id) {
  const to = join(out, id);
  mkdirSync(to, { recursive: true });
  const { width, height, data } = new HDRLoader().setDataType(FloatType).parse(new Uint8Array(readFileSync(join(raw, id, `${id}_4k.hdr`))).buffer);
  const rgb = Buffer.alloc(width * height * 3);
  for (let i = 0, j = 0; i < data.length; i += 4) for (let k = 0; k < 3; k++) {
    const v = Math.min(1, data[i + k] / SKY_RANGE);
    rgb[j++] = Math.round(255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055));
  }
  const ppm = join(temp, 'sky.ppm');
  writeFileSync(ppm, Buffer.concat([Buffer.from(`P6\n${width} ${height}\n255\n`), rgb]));
  execFileSync('cwebp', ['-quiet', '-q', '96', '-m', '6', '-sharp_yuv', ppm, '-o', join(to, `${id}_4k.webp`)]);
  writeFileSync(join(to, `${id}_light.hdr`), lightOf(join(raw, id, `${id}_1k.hdr`)));
}

/** 비추는 빛만 쓰는 HDR: 네 점을 하나로 평균 낸 512×256. */
function lightOf(path) {
  const { width, height, data } = new HDRLoader().setDataType(FloatType).parse(new Uint8Array(readFileSync(path)).buffer), w = width / 2, h = height / 2;
  const out = Buffer.alloc(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const c = [0, 1, 2].map((k) => [0, 1].reduce((n, j) => n + data[((y * 2 + j) * width + x * 2) * 4 + k] + data[((y * 2 + j) * width + x * 2 + 1) * 4 + k], 0) / 4);
    const top = Math.max(...c), e = top > 1e-32 ? Math.floor(Math.log2(top)) + 1 : -128, at = (y * w + x) * 4;
    for (let k = 0; k < 3; k++) out[at + k] = Math.min(255, Math.floor((c[k] / 2 ** e) * 256));
    out[at + 3] = e + 128;
  }
  return Buffer.concat([Buffer.from(`#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y ${h} +X ${w}\n`), out]);
}

const size = (dir) => readdirSync(dir, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? size(join(dir, e.name)) : statSync(join(dir, e.name)).size), 0);
rmSync(out, { recursive: true, force: true });
for (const { id } of manifest.hdris) packSky(id);
for (const { id, extra } of [...manifest.textures, ...manifest.models]) pack(id, extra);
for (const file of readdirSync(join(source, 'char'))) if (file.endsWith('.glb')) packFighter(file);
rmSync(temp, { recursive: true });
console.log(`원본 ${(size(source) / 1e6).toFixed(0)}MB → ${(size(target) / 1e6).toFixed(1)}MB (인물 ${(size(join(target, 'char')) / 1e6).toFixed(1)})`);
