// assets.manifest.json 에 적힌 Poly Haven CC0 에셋을 assets-raw/ph/<id>/ 로 받는다. 게임이 쓰는 파일은 pack-assets.mjs 가 만든다.
// 주소와 md5 는 Poly Haven 파일 API 가 주고, 받은 파일은 그 md5 와 대조한다. 이미 맞는 파일은 건너뛴다.
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const manifest = JSON.parse(readFileSync(join(root, 'assets.manifest.json'), 'utf8'));
const outRoot = join(root, 'assets-raw', 'ph');
const UA = { 'user-agent': 'amp-arena-fp-assets/0.1' };

const md5 = (buf) => createHash('md5').update(buf).digest('hex');

async function api(id) {
  const r = await fetch(`https://api.polyhaven.com/files/${id}`, { headers: UA });
  if (!r.ok) throw new Error(`${id}: 파일 목록 ${r.status}`);
  return r.json();
}

/** [저장 경로, {url, md5, size}] 목록 */
function plan(kind, item, files) {
  const dir = join(outRoot, item.id);
  const out = [];
  if (kind === 'hdris') {
    for (const res of item.res) {
      const f = files.hdri?.[res]?.hdr;
      if (!f) throw new Error(`${item.id}: hdr ${res} 없음`);
      out.push([join(dir, `${item.id}_${res}.hdr`), f]);
    }
    return out;
  }
  const g = files.gltf?.[item.res]?.gltf;
  if (!g) throw new Error(`${item.id}: gltf ${item.res} 없음`);
  out.push([join(dir, `${item.id}.gltf`), g]);
  for (const [rel, f] of Object.entries(g.include ?? {})) {
    const to = resolve(dir, rel);
    if (!to.startsWith(dir + sep)) throw new Error(`${item.id}: 폴더 밖 경로 ${rel}`);
    out.push([to, f]);
  }
  // glTF 에 안 실린 맵(투명도처럼 변환 과정에서 빠진 것)을 이름으로 더 받는다
  for (const key of item.extra ?? []) {
    const f = files[key]?.[item.res]?.jpg;
    if (!f) throw new Error(`${item.id}: ${key} ${item.res} 없음`);
    out.push([join(dir, 'textures', f.url.split('/').pop()), f]);
  }
  return out;
}

async function download(to, f) {
  if (existsSync(to) && md5(readFileSync(to)) === f.md5) return 0;
  const r = await fetch(f.url, { headers: UA });
  if (!r.ok) throw new Error(`${f.url}: ${r.status}`);
  const buf = Buffer.from(await r.arrayBuffer());
  if (md5(buf) !== f.md5) throw new Error(`${f.url}: md5 불일치`);
  mkdirSync(dirname(to), { recursive: true });
  writeFileSync(to, buf);
  return buf.length;
}

const jobs = [];
for (const kind of ['hdris', 'textures', 'models']) {
  for (const item of manifest[kind] ?? []) jobs.push(...plan(kind, item, await api(item.id)));
}
let bytes = 0, fetched = 0, failed = 0, next = 0;
await Promise.all(Array.from({ length: 6 }, async () => {
  while (next < jobs.length) {
    const [to, f] = jobs[next++];
    try { const n = await download(to, f); if (n) { bytes += n; fetched++; } }
    catch (e) { failed++; console.error(`실패: ${e.message}`); }
  }
}));
console.log(`파일 ${jobs.length}개 중 새로 받음 ${fetched}개 (${(bytes / 1048576).toFixed(1)}MB), 실패 ${failed}개`);
if (failed) process.exit(1);
