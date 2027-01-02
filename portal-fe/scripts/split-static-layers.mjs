/** 빌드마다 바뀌지 않는 큰 파일을 묶음별 이미지 레이어로 옮긴다 (ADR-0122).
 * 한 COPY 에 담긴 파일은 하나만 바뀌어도 전부 새 레이어가 되어 레지스트리에 다시 올라간다.
 * nginx 이미지는 묶음들을 먼저, 남은 dist 를 마지막에 같은 경로로 COPY 해 원래 주소로 합친다.
 */
import { createHash } from 'node:crypto';
import { chmodSync, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, utimesSync } from 'node:fs';
import { dirname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { brotliDecompressSync } from 'node:zlib';
import { KEEP } from './retain-assets.mjs';

/** 관광지 모형은 장소 번호로 나눈다. 한 묶음이면 장소 하나만 고쳐도 모형 전체가 다시 올라간다. */
const PACKS = 'dioramas/packs', SHARDS = 24;
const shardOf = (id, shards = SHARDS) => createHash('sha256').update(id).digest().readUInt32BE(0) % shards;
const PACK_LAYERS = Array.from({ length: SHARDS }, (_, shard) => ({
  name: `diorama-packs-${String(shard).padStart(2, '0')}`, root: PACKS, includes: (path, shardOfPack) => shardOfPack(path) === shard,
}));
/** 게임은 함께 바뀌는 것끼리 묶는다. 코드는 작고 자주 바뀌어 모든 게임의 것을 한 묶음에 두고, 그림 · 소리 · 모델은
 * 큰 게임마다 따로 둔다. 나머지는 게임 이름으로 흩는다. HTML 에는 빌드 지문이 찍혀 dist 에 남긴다.
 * 자산이 10 MiB 를 넘는 게임은 여기에 있어야 한다 — 테스트가 확인한다. 게임을 내리면 빈 묶음이 생길 수 있다. */
export const LARGE_GAMES = [
  'archer-keep', 'arena-real', 'deep-night', 'duel-defense', 'infinity-step', 'ranger-outpost', 'sheath-watch', 'sword-and-talisman',
  'twin-banner-defense',
];
const GAME_SHARDS = 6;
export const isGameCode = path => /\.(?:[cm]?js|css|json|md|txt)$/.test(path);
/** 썸네일은 모든 게임의 것이 한 폴더에 있지만 그 게임과 함께 바뀐다. */
export const gameOf = path => { const [, folder, ...rest] = path.split('/'); return folder === 'thumbs' ? rest.at(-1).split('.')[0] : folder; };
const gameAssets = (name, owns) => ({ name, root: 'games', mayBeEmpty: true, includes: path => !path.endsWith('.html') && !isGameCode(path) && owns(gameOf(path)) });
const GAME_LAYERS = [
  ...LARGE_GAMES.map(game => gameAssets(`games-${game}`, owner => owner === game)),
  ...Array.from({ length: GAME_SHARDS }, (_, shard) => gameAssets(`games-rest-${shard}`, owner => shardOf(owner, GAME_SHARDS) === shard)),
  { name: 'games-code', root: 'games', mayBeEmpty: true, includes: isGameCode },
];
/** 화면 코드는 이름에 해시가 있고, 이미지에는 최근 배포 KEEP 번 몫이 함께 들어 있다(retain-assets.mjs). 처음 나온 배포끼리 묶으면
 * 배포마다 이번에 생긴 코드와 가장 오래된 묶음만 새로 올라간다. 그림은 거의 안 바뀌어 코드와 떼어 둔다. */
const isAppCode = path => /\.(?:js|css)(?:\.br)?$/.test(path);
const ASSET_LAYERS = [
  { name: 'assets-media', root: 'assets', includes: path => !isAppCode(path) },
  ...Array.from({ length: KEEP }, (_, release) => ({
    name: `assets-release-${release}`, root: 'assets', mayBeEmpty: true, includes: (path, _shardOfPack, releaseOf) => releaseOf(path) === release,
  })),
];
/** 코드 파일이 처음 나온 배포의 순번. 0 이 가장 오래된 배포다. 목록에는 원본 이름만 있어 br 사본은 원본을 따라간다. */
function firstReleases(releasesDir) {
  const first = new Map(), lists = readdirSync(releasesDir).filter(name => name.endsWith('.txt')).sort((a, b) => parseInt(a, 10) - parseInt(b, 10));
  lists.forEach((list, release) => {
    for (const name of readFileSync(join(releasesDir, list), 'utf8').split('\n')) if (name && !first.has(name)) first.set(name, release);
  });
  return path => first.get(path.slice('assets/'.length).replace(/\.br$/, ''));
}
/** 모형 파일의 묶음을 정한다. 건물과 바닥 파일은 그것을 쓰는 첫 장소를 따라간다 — 장소와 함께 바뀌기 때문이다. */
export function packShards(dist) {
  const folder = join(dist, PACKS), shards = new Map();
  for (const base of readdirSync(folder).filter(name => name.startsWith('base-')).sort()) {
    const shard = shardOf(base.slice(0, base.indexOf('.'))), names = brotliDecompressSync(readFileSync(join(folder, base))).toString('latin1').match(/(?:hall|ground)-[\w-]+\.[0-9a-f]{12}\.[a-z.]+/g) ?? [];
    for (const name of [base, ...names]) if (!shards.has(name)) shards.set(name, shard);
  }
  return path => shards.get(path.slice(PACKS.length + 1)) ?? shardOf(path);
}

/** 묶음의 기준은 폴더가 아니라 바뀌는 빈도다. 파일은 먼저 맞는 묶음으로 간다.
 * 한 줄을 더하면 Dockerfile 의 COPY 와 nginx 의 Cache-Control 도 함께 둔다 — 테스트가 확인한다. */
export const STATIC_LAYERS = [
  // 뷰어 둘은 화면을 고칠 때마다 바뀌어 지형과 떼어 둔다.
  { name: 'diorama-regional', root: 'dioramas/gyeongju/regional', includes: path => path.endsWith('.bin') && !/\/(viewer|exhibits)\.[^/]+$/.test(path) },
  ...PACK_LAYERS,
  { name: 'dioramas', root: 'dioramas' },
  { name: 'place-osm', root: 'place-osm' },
  // Foreign-language tourism snapshots change independently from the application shell.
  { name: 'travel-national', root: 'travel-national' },
  ...GAME_LAYERS,
  { name: 'fonts', root: 'fonts' },
  { name: 'place-visit', root: 'place-visit' },
  { name: 'destination-stories', root: 'destination-stories' },
  { name: 'place-courses', root: 'place-courses' },
  { name: 'images', root: 'images' },
  ...ASSET_LAYERS,
];

/** nginx ETag 는 수정 시각과 크기로 만들어진다. 시각을 상수로 두면 이름에 해시가 없는 파일은 크기가 같은
 * 수정이 304 로 가려지므로 내용에서 정한다 — 같은 내용은 늘 같은 시각이라 레이어도 같다. */
export const contentMtime = bytes => 1_000_000_000 + createHash('sha256').update(bytes).digest().readUInt32BE(0) % 600_000_000;

/** 일반 파일만 고른다. 링크는 dist 에 남긴다. 합친 뒤에도 같은 자리라 그대로 이어진다. */
function filesUnder(root, path) {
  return readdirSync(join(root, path), { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1)).flatMap(entry => {
    const child = `${path}/${entry.name}`;
    if (entry.isDirectory()) return filesUnder(root, child);
    if (!existsSync(join(root, child))) throw new Error(`Broken link: ${child}`);
    return entry.isFile() ? [child] : [];
  });
}

export function splitStaticLayers(distDir, stagingDir, releasesDir, layers = STATIC_LAYERS) {
  const dist = resolve(distDir), staging = resolve(stagingDir);
  if (dist === staging || dist.startsWith(staging + sep) || staging.startsWith(dist + sep)) {
    throw new Error('dist and staging trees must be separate');
  }
  if (existsSync(staging) && readdirSync(staging).length) throw new Error('staging tree must be empty; refusing stale payloads');
  // 옮기기 전에 묶음을 전부 정한다 — 중간에 멈추면 파일이 두 트리에 나뉜 채 남는다.
  const taken = new Set(), shardOfPack = packShards(dist), releaseOf = firstReleases(releasesDir);
  const plan = layers.map(({ name, root, mayBeEmpty = false, includes = () => true }) => {
    const files = filesUnder(dist, root).filter(path => !taken.has(path) && includes(path, shardOfPack, releaseOf));
    if (!files.length && !mayBeEmpty) throw new Error(`Layer ${name} has no files under ${root}`);
    files.forEach(path => taken.add(path));
    return { name, files };
  });
  return plan.map(({ name, files }) => {
    const target = join(staging, name), directories = new Set([target]);
    let bytes = 0;
    mkdirSync(target, { recursive: true });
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
  const [dist, staging, releases] = process.argv.slice(2);
  if (!dist || !staging || !releases) throw new Error('Usage: split-static-layers.mjs DIST STAGING RELEASES');
  for (const layer of splitStaticLayers(dist, staging, releases)) console.log(JSON.stringify(layer));
}
