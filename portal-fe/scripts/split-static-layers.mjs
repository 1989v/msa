/** 빌드마다 바뀌지 않는 큰 파일을 묶음별 이미지 레이어로 옮긴다 (ADR-0122).
 * 한 COPY 에 담긴 파일은 하나만 바뀌어도 전부 새 레이어가 되어 레지스트리에 다시 올라간다.
 * nginx 이미지는 묶음들을 먼저, 남은 dist 를 마지막에 같은 경로로 COPY 해 원래 주소로 합친다.
 */
import { createHash } from 'node:crypto';
import { chmodSync, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, utimesSync } from 'node:fs';
import { dirname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

/** 묶음의 기준은 폴더가 아니라 바뀌는 빈도다. 파일은 먼저 맞는 묶음으로 간다.
 * 한 줄을 더하면 Dockerfile 의 COPY 와 nginx 의 Cache-Control 도 함께 둔다 — 테스트가 확인한다. */
export const STATIC_LAYERS = [
  // 뷰어 둘은 화면을 고칠 때마다 바뀌어 지형과 떼어 둔다.
  { name: 'diorama-regional', root: 'dioramas/gyeongju/regional', includes: path => path.endsWith('.bin') && !/\/(viewer|exhibits)\.[^/]+$/.test(path) },
  { name: 'dioramas', root: 'dioramas' },
  // 투어 지도는 빌드가 assets 로 옮겨 해시 이름을 붙인다. dioramas/tours 에는 링크만 남는다.
  { name: 'tour-maps', root: 'assets', includes: path => /^assets\/tour-map-[^/]+\.bin$/.test(path) },
  { name: 'place-osm', root: 'place-osm' },
  // Foreign-language tourism snapshots change independently from the application shell.
  { name: 'travel-national', root: 'travel-national' },
  // 게임 HTML 에는 빌드 지문이 찍힌다.
  { name: 'games', root: 'games', includes: path => !path.endsWith('.html') },
];

/** nginx ETag 는 수정 시각과 크기로 만들어진다. 시각을 상수로 두면 이름에 해시가 없는 파일은 크기가 같은
 * 수정이 304 로 가려지므로 내용에서 정한다 — 같은 내용은 늘 같은 시각이라 레이어도 같다. */
export const contentMtime = bytes => 1_000_000_000 + createHash('sha256').update(bytes).digest().readUInt32BE(0) % 600_000_000;

/** 일반 파일만 고른다. 투어 데이터는 빌드가 assets 의 해시 파일을 가리키는 링크로 바꿔 두므로
 * 링크는 dist 에 남긴다. 합친 뒤에도 같은 자리라 그대로 이어진다. */
function filesUnder(root, path) {
  return readdirSync(join(root, path), { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1)).flatMap(entry => {
    const child = `${path}/${entry.name}`;
    if (entry.isDirectory()) return filesUnder(root, child);
    if (!existsSync(join(root, child))) throw new Error(`Broken link: ${child}`);
    return entry.isFile() ? [child] : [];
  });
}

export function splitStaticLayers(distDir, stagingDir, layers = STATIC_LAYERS) {
  const dist = resolve(distDir), staging = resolve(stagingDir);
  if (dist === staging || dist.startsWith(staging + sep) || staging.startsWith(dist + sep)) {
    throw new Error('dist and staging trees must be separate');
  }
  if (existsSync(staging) && readdirSync(staging).length) throw new Error('staging tree must be empty; refusing stale payloads');
  // 옮기기 전에 묶음을 전부 정한다 — 중간에 멈추면 파일이 두 트리에 나뉜 채 남는다.
  const taken = new Set();
  const plan = layers.map(({ name, root, includes = () => true }) => {
    const files = filesUnder(dist, root).filter(path => !taken.has(path) && includes(path));
    if (!files.length) throw new Error(`Layer ${name} has no files under ${root}`);
    files.forEach(path => taken.add(path));
    return { name, files };
  });
  return plan.map(({ name, files }) => {
    const target = join(staging, name), directories = new Set([target]);
    let bytes = 0;
    for (const path of files) {
      const output = join(target, path);
      for (let dir = dirname(output); !directories.has(dir); dir = dirname(dir)) directories.add(dir);
      mkdirSync(dirname(output), { recursive: true });
      renameSync(join(dist, path), output);
      const content = readFileSync(output), mtime = contentMtime(content);
      chmodSync(output, 0o644);
      utimesSync(output, mtime, mtime);
      bytes += content.length;
    }
    for (const dir of directories) {
      chmodSync(dir, 0o755);
      utimesSync(dir, 0, 0);
    }
    return { name, files: files.length, bytes };
  });
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [dist, staging] = process.argv.slice(2);
  if (!dist || !staging) throw new Error('Usage: split-static-layers.mjs DIST STAGING');
  for (const layer of splitStaticLayers(dist, staging)) console.log(JSON.stringify(layer));
}
