/** 게임 파일 가운데 HTML 이 아닌 것을 별도 이미지 레이어로 옮긴다.
 * 빌드 지문은 게임 HTML 에만 찍히고 그림·압축 산출물·스크립트는 그대로다. 한 레이어에 두면
 * 앱 화면만 고쳐도 게임 전체가 레지스트리에 새로 올라간다.
 * nginx 이미지는 두 트리를 같은 경로에 차례로 COPY 해 원래 주소로 합친다.
 */
import { createHash } from 'node:crypto';
import { chmodSync, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, utimesSync } from 'node:fs';
import { dirname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

export const stableGameFile = name => !name.endsWith('.html');

/** nginx ETag 는 수정 시각과 크기로 만들어지고 게임 파일 이름에는 해시가 없다. 시각을 상수로 두면
 * 크기가 같은 수정이 304 로 가려지므로 내용에서 정한다 — 같은 내용은 늘 같은 시각이라 레이어도 같다. */
export const contentMtime = bytes => 1_000_000_000 + createHash('sha256').update(bytes).digest().readUInt32BE(0) % 600_000_000;

function walk(root, prefix, visit) {
  for (const entry of readdirSync(join(root, prefix), { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) {
    const path = join(prefix, entry.name);
    if (entry.isDirectory()) walk(root, path, visit);
    else if (entry.isFile()) visit(path);
    else throw new Error(`Expected regular game file: ${path}`);
  }
}

export function splitGamesLayer(distDir, stableDir) {
  const dist = resolve(distDir), stable = resolve(stableDir);
  if (dist === stable || dist.startsWith(stable + sep) || stable.startsWith(dist + sep)) {
    throw new Error('dist and stable staging trees must be separate');
  }
  if (existsSync(stable) && readdirSync(stable).length) {
    throw new Error('stable staging tree must be empty; refusing stale payloads');
  }
  // 옮기기 전에 전부 훑는다 — 중간에 멈추면 두 트리에 나뉜 채 남는다.
  const files = [];
  walk(dist, 'games', path => { if (stableGameFile(path)) files.push(path); });
  if (!files.length) throw new Error('no game payloads found in dist/games');
  const directories = new Set([stable]);
  let bytes = 0;
  for (const path of files) {
    const output = join(stable, path);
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
  return { files: files.length, bytes };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [dist, stable] = process.argv.slice(2);
  if (!dist || !stable) throw new Error('Usage: split-games-layer.mjs DIST STABLE_STAGING');
  console.log(JSON.stringify(splitGamesLayer(dist, stable)));
}
