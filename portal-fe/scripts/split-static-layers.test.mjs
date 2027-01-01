import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, readlinkSync, rmSync, symlinkSync, utimesSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { brotliCompressSync } from 'node:zlib';
import { gameOf, isGameCode, LARGE_GAMES, splitStaticLayers, STATIC_LAYERS } from './split-static-layers.mjs';

const names = STATIC_LAYERS.map(({ name }) => name);
/** 장소 파일은 압축돼 있고, 안에 자기 건물과 바닥 파일의 이름이 있다. */
const pack = (...files) => brotliCompressSync(files.join(' '));
const HASH = '0123456789ab';
const SAMPLE = {
  'dioramas/gyeongju/regional/data.abc.bin': 'terrain',
  'dioramas/gyeongju/regional/viewer.abc.bin': 'map runtime',
  'dioramas/gyeongju/regional/exhibits.abc.bin': 'exhibit runtime',
  'dioramas/gyeongju/regional/notice.txt': 'license',
  'dioramas/gyeongju/index.html': 'entry',
  'dioramas/jeju/compact-data.mjs': 'jeju',
  [`dioramas/packs/base-tour-1.${HASH}.dio.bin`]: pack(`hall-gate.${HASH}.dio.bin`, `ground-tour-1.${HASH}.avif`),
  [`dioramas/packs/base-tour-2.${HASH}.dio.bin`]: pack(`hall-gate.${HASH}.dio.bin`, `hall-pond.${HASH}.dio.bin`),
  [`dioramas/packs/hall-gate.${HASH}.dio.bin`]: 'gate',
  [`dioramas/packs/hall-pond.${HASH}.dio.bin`]: 'pond',
  [`dioramas/packs/ground-tour-1.${HASH}.avif`]: 'ground',
  // 묶음마다 장소가 하나는 있을 만큼 채운다.
  ...Object.fromEntries(Array.from({ length: 300 }, (_, k) => [`dioramas/packs/base-tour-${1000 + k}.${HASH}.dio.bin`, pack()])),
  'dioramas/tours/tour-1.json': 'open map data',
  'place-osm/v1/3494/1590-2-0.bin': 'roads',
  'travel-national/ja/index.json': '{"asOf":"2026-12-30","items":[]}',
  'travel-national/ja/places/08.json': '{"asOf":"2026-12-30","items":[{"id":"126508"}]}',
  'travel-national/zh-CN/details/281736.json': '{"id":"281736","phone":"123"}',
  'games/site/main.js': 'code',
  'games/site/Build/site.wasm.gz': Buffer.from([31, 139, 0, 255]),
  'games/site/index.html': 'stamped',
  'assets/app.js': 'app',
  'assets/plum.webp': 'picture',
  'index.html': 'shell',
};
// 표에 묶음을 더해도 알고리즘 테스트를 고치지 않게, 예시가 없는 묶음에는 파일 하나를 채운다.
for (const { root } of STATIC_LAYERS) if (!Object.keys(SAMPLE).some(path => path.startsWith(`${root}/`))) SAMPLE[`${root}/sample.bin`] = 'sample';

/** releases 는 배포마다 나온 화면 코드의 이름이다. 오래된 배포부터 적는다. 목록에 없는 코드는 dist 에 남는다. */
function fixture(t, changes = {}, releases = []) {
  const root = mkdtempSync(join(tmpdir(), 'static-layers-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const dist = join(root, 'dist'), staging = join(root, 'staging'), lists = join(root, 'dist-releases');
  for (const [name, value] of Object.entries({ ...SAMPLE, ...changes })) {
    mkdirSync(dirname(join(dist, name)), { recursive: true });
    writeFileSync(join(dist, name), value);
  }
  symlinkSync('../../assets/app.js', join(dist, 'dioramas/tours/link.js'));
  mkdirSync(lists);
  // 이름 순서와 시간 순서가 다르게 자릿수를 바꿔 둔다.
  releases.forEach((files, k) => writeFileSync(join(lists, `${8 + k}-r${k}.txt`), `${files.join('\n')}\n`));
  return { root, dist, staging, releases: lists };
}
/** 경로마다 [경로, 종류와 권한, 수정 시각, 내용] — 이미지 레이어의 digest 를 정하는 값이다. */
function layer(root, prefix = '') {
  return readdirSync(join(root, prefix)).sort().flatMap(name => {
    const path = join(prefix, name), stat = lstatSync(join(root, path)), mode = stat.mode.toString(8);
    if (stat.isDirectory()) return [[path, mode, stat.mtimeMs, null], ...layer(root, path)];
    return [[path, mode, stat.mtimeMs, stat.isSymbolicLink() ? `-> ${readlinkSync(join(root, path))}` : readFileSync(join(root, path), 'base64')]];
  });
}
const contents = root => layer(root).filter(([, , , content]) => content !== null).map(([path, , , content]) => [path, content]);
const paths = root => contents(root).map(([path]) => path);
/** 나눈 뒤 파일이 놓인 묶음의 이름 */
const ownerOf = (f, path) => names.find(name => existsSync(join(f.staging, name, path)));
const build = (t, changes, releases) => { const f = fixture(t, changes, releases); splitStaticLayers(f.dist, f.staging, f.releases); return Object.fromEntries(names.map(name => [name, layer(join(f.staging, name))])); };

test('each file goes to the first matching layer and the overlay restores every path and byte', t => {
  const f = fixture(t), before = contents(f.dist);
  assert.deepEqual(splitStaticLayers(f.dist, f.staging, f.releases).map(({ name }) => name), names);
  assert.deepEqual(paths(join(f.staging, 'diorama-regional')), ['dioramas/gyeongju/regional/data.abc.bin']);
  assert.equal(paths(join(f.staging, 'dioramas')).length, 6);
  assert.deepEqual(paths(join(f.staging, 'games-code')), ['games/site/main.js']);
  assert.match(ownerOf(f, 'games/site/Build/site.wasm.gz'), /^games-rest-/);
  assert.deepEqual(paths(f.dist), ['assets/app.js', 'dioramas/tours/link.js', 'games/site/index.html', 'index.html']);
  const html = join(f.root, 'html');
  for (const source of [...names.map(name => join(f.staging, name)), f.dist]) cpSync(source, html, { recursive: true, verbatimSymlinks: true });
  assert.deepEqual(contents(html), before);
  assert.equal(readFileSync(join(html, 'dioramas/tours/link.js'), 'utf8'), 'app');
});

test('a rebuild that changes only the app produces identical layers', t => {
  const first = build(t);
  const f = fixture(t, { 'index.html': 'new shell', 'assets/app.js': 'new app', 'games/site/index.html': 'new stamp' });
  for (const name of Object.keys(SAMPLE)) utimesSync(join(f.dist, name), 7, 7);
  splitStaticLayers(f.dist, f.staging, f.releases);
  for (const name of names) assert.deepEqual(layer(join(f.staging, name)), first[name], name);
  for (const [path, mode, mtime, content] of names.flatMap(name => first[name])) assert.deepEqual(content === null ? [mode, mtime] : mode, content === null ? ['40755', 0] : '100644', path);
});

test('an edit changes only its own layer', t => {
  const before = build(t);
  for (const [path, owner] of [['dioramas/gyeongju/regional/data.abc.bin', 'diorama-regional'], ['dioramas/gyeongju/regional/viewer.abc.bin', 'dioramas'], ['dioramas/tours/tour-1.json', 'dioramas'], ['place-osm/v1/3494/1590-2-0.bin', 'place-osm'], ['travel-national/ja/index.json', 'travel-national'], ['travel-national/ja/places/08.json', 'travel-national'], ['travel-national/zh-CN/details/281736.json', 'travel-national'], ['games/site/main.js', 'games-code']]) {
    const after = build(t, { [path]: 'edited' });
    assert.deepEqual(names.filter(name => JSON.stringify(after[name]) !== JSON.stringify(before[name])), [owner], path);
  }
});

test('a building and a ground go with the first place that shows them, and a new place touches one pack layer', t => {
  const f = fixture(t);
  splitStaticLayers(f.dist, f.staging, f.releases);
  const home = Object.fromEntries(names.flatMap(name => paths(join(f.staging, name)).map(path => [path.split('/').at(-1).split('.')[0], name])));
  assert.match(home['base-tour-1'], /^diorama-packs-/);
  assert.notEqual(home['base-tour-1'], home['base-tour-2']);
  assert.deepEqual([home['hall-gate'], home['ground-tour-1'], home['hall-pond']], [home['base-tour-1'], home['base-tour-1'], home['base-tour-2']]);
  const before = build(t), after = build(t, { [`dioramas/packs/base-tour-9.${HASH}.dio.bin`]: pack(`hall-new.${HASH}.dio.bin`), [`dioramas/packs/hall-new.${HASH}.dio.bin`]: 'new' });
  assert.equal(names.filter(name => JSON.stringify(after[name]) !== JSON.stringify(before[name])).length, 1);
});

test('game code shares one layer, and art goes with its own game including the thumbnail', t => {
  const [large] = LARGE_GAMES, small = Array.from({ length: 40 }, (_, k) => `game-${k}`);
  const art = game => [`games/${game}/art/a.avif`, `games/thumbs/shots/${game}.jpg`];
  const files = Object.fromEntries([large, ...small].flatMap(game => [`games/${game}/js/main.js`, ...art(game)]).map(path => [path, path]));
  const f = fixture(t, files);
  splitStaticLayers(f.dist, f.staging, f.releases);
  for (const game of [large, ...small]) {
    assert.equal(ownerOf(f, `games/${game}/js/main.js`), 'games-code');
    assert.equal(...art(game).map(path => ownerOf(f, path)), game);
  }
  assert.equal(ownerOf(f, art(large)[0]), `games-${large}`);
  assert.deepEqual(paths(join(f.staging, `games-${large}`)), art(large));
  assert.ok(new Set(small.map(game => ownerOf(f, art(game)[0]))).size > 3);
  const before = build(t, files), changed = after => names.filter(name => JSON.stringify(after[name]) !== JSON.stringify(before[name]));
  for (const game of [large, 'game-7']) {
    assert.deepEqual(changed(build(t, { ...files, [art(game)[0]]: 'edited' })), [ownerOf(f, art(game)[0])]);
    assert.deepEqual(changed(build(t, { ...files, [`games/${game}/js/main.js`]: 'edited' })), ['games-code']);
  }
  // 게임을 내리면 그 게임의 묶음과 코드만 바뀐다. 큰 게임이면 빈 묶음이 남고 빌드는 계속된다.
  for (const game of [large, 'game-7']) {
    const rest = Object.fromEntries(Object.entries(files).filter(([path]) => gameOf(path) !== game));
    assert.deepEqual(changed(build(t, rest)).sort(), ['games-code', ownerOf(f, art(game)[0])].sort());
  }
});

test('app code goes with the first kept release that has it, and a release adds one new layer and rewrites the oldest', t => {
  const keep = names.filter(name => name.startsWith('assets-release-')).length;
  // 배포마다 새 파일 하나가 나오고 다음 배포에도 한 번 더 쓰인다. vendor 는 계속 쓰인다.
  const release = k => ['vendor.js', `page-${k}.js`, `page-${k + 1}.js`];
  const from = start => {
    const releases = Array.from({ length: keep }, (_, k) => release(start + k));
    return [Object.fromEntries([...new Set(releases.flat())].flatMap(name => [[`assets/${name}`, name], [`assets/${name}.br`, `br ${name}`]])), releases];
  };
  const f = fixture(t, ...from(0));
  splitStaticLayers(f.dist, f.staging, f.releases);
  assert.deepEqual(['vendor.js', 'page-0.js', 'page-1.js', 'page-2.js', `page-${keep}.js`, 'plum.webp', 'app.js'].map(name => ownerOf(f, `assets/${name}`)),
    ['assets-release-0', 'assets-release-0', 'assets-release-0', 'assets-release-1', `assets-release-${keep - 1}`, 'assets-media', undefined]);
  assert.equal(ownerOf(f, 'assets/page-2.js.br'), 'assets-release-1');
  // 배포가 하나 지나면 묶음이 한 자리씩 밀린다. 레지스트리는 자리가 아니라 내용으로 가리므로 내용끼리 비교한다.
  const before = new Set(Object.values(build(t, ...from(0))).map(value => JSON.stringify(value))), after = build(t, ...from(1));
  assert.deepEqual(names.filter(name => !before.has(JSON.stringify(after[name]))), ['assets-release-0', `assets-release-${keep - 1}`]);
});

test('an edit that keeps the file size still changes the modification time nginx puts in the ETag', t => {
  const [before, after] = ['speed=1', 'speed=2'].map(code => {
    const f = fixture(t, { 'games/site/main.js': code });
    splitStaticLayers(f.dist, f.staging, f.releases);
    return lstatSync(join(f.staging, ownerOf(f, 'games/site/main.js'), 'games/site/main.js'));
  });
  assert.equal(before.size, after.size);
  assert.notEqual(before.mtimeMs, after.mtimeMs);
  for (const { mtimeMs } of [before, after]) assert.ok(mtimeMs % 1000 === 0 && mtimeMs < Date.now());
});

test('unsafe staging, stale output, a broken link and an empty layer fail before anything moves', t => {
  const f = fixture(t), before = contents(f.dist);
  assert.throws(() => splitStaticLayers(f.dist, f.dist, f.releases), /separate/);
  assert.throws(() => splitStaticLayers(f.dist, join(f.dist, 'staging'), f.releases), /separate/);
  mkdirSync(f.staging); writeFileSync(join(f.staging, 'stale'), 'stale');
  assert.throws(() => splitStaticLayers(f.dist, f.staging, f.releases), /empty/);
  rmSync(join(f.staging, 'stale'));
  symlinkSync('missing.js', join(f.dist, 'games/site/broken.js'));
  assert.throws(() => splitStaticLayers(f.dist, f.staging, f.releases), /Broken link: games\/site\/broken\.js/);
  rmSync(join(f.dist, 'games/site/broken.js'));
  rmSync(join(f.dist, 'place-osm/v1/3494/1590-2-0.bin'));
  assert.throws(() => splitStaticLayers(f.dist, f.staging, f.releases), /Layer place-osm has no files/);
  assert.deepEqual(contents(f.dist), before.filter(([path]) => path !== 'place-osm/v1/3494/1590-2-0.bin'));
});

const read = path => readFileSync(new URL(path, import.meta.url), 'utf8').replace(/^\s*#.*$/gm, '');

test('the split is the last builder step and the final image receives every layer before dist', () => {
  const [builder, final] = read('../Dockerfile').split(/^FROM nginx\S*$/m);
  assert.match(builder.match(/^RUN (?:[^\n]*\\\n)*[^\n]*/gm).at(-1), /node scripts\/split-static-layers\.mjs dist \/static-layers dist-releases$/, '분리한 뒤에 도는 단계는 옮겨진 파일을 보지 못한다');
  const copies = [...final.matchAll(/^COPY (?:--\S+ )*(\S+) (\S+)$/gm)].map(([, source, target]) => [source, target]);
  assert.deepEqual(copies.filter(([, target]) => target === '/usr/share/nginx/html').map(([source]) => source), [...names.map(name => `/static-layers/${name}`), '/app/dist']);
  for (const copy of [['/app/dist-releases', '/usr/share/nginx/asset-releases'], ['nginx.conf', '/etc/nginx/templates/default.conf.template']]) {
    assert.ok(copies.some(found => found.join() === copy.join()), `COPY ${copy.join(' ')} 가 없다`);
  }
});

// 내용에서 정한 수정 시각은 오래된 날짜다. Cache-Control 이 없으면 브라우저가 그 날짜로 유효 기간을 어림해 몇 달씩 다시 묻지 않는다.
// 경로를 적은 규칙만 본다. 확장자만으로 가로채는 규칙을 새로 넣을 때는 실제 nginx 응답으로 확인한다.
test('nginx states a cache policy in every rule that names a layer path', () => {
  const blocks = [...read('../nginx.conf').matchAll(/^ {4}location\s+([^\n]*?)\s*\{\n([\s\S]*?)^ {4}\}/gm)].map(([, match, body]) => ({ match, body }));
  for (const top of new Set(STATIC_LAYERS.map(({ root }) => root.split('/')[0]))) {
    assert.ok(blocks.some(({ match }) => match === `/${top}/`), `nginx.conf 에 location /${top}/ 가 없다`);
    for (const { match, body } of blocks.filter(({ match }) => match.includes(`/${top}/`))) {
      assert.match(body, /^\s*add_header Cache-Control /m, `location ${match} 에 Cache-Control 이 없다`);
    }
  }
});

test('national catalogue JSON revalidates and missing snapshots return 404 instead of HTML', () => {
  const block = read('../nginx.conf').match(/^    location \/travel-national\/ \{\n([\s\S]*?)^    \}/m)?.[1];
  assert.ok(block, 'missing national catalogue prefix rule');
  assert.match(block, /add_header Cache-Control "no-cache, must-revalidate" always;/);
  assert.match(block, /add_header X-Robots-Tag \$host_robots_tag always;/);
  assert.match(block, /try_files \$uri =404;/);
  assert.doesNotMatch(block, /immutable|index\.html|@spa_or_404/);
});

test('a large public folder is declared as a layer', () => {
  const root = fileURLToPath(new URL('../public/', import.meta.url)), limit = 10 * 2 ** 20;
  const size = path => { const stat = lstatSync(path); return stat.isDirectory() ? readdirSync(path).reduce((sum, name) => sum + size(join(path, name)), 0) : stat.size; };
  const declared = new Set(STATIC_LAYERS.map(({ root: layerRoot }) => layerRoot.split('/')[0]));
  for (const name of readdirSync(root).filter(entry => !declared.has(entry) && existsSync(join(root, entry)))) {
    const bytes = size(join(root, name));
    assert.ok(bytes <= limit, `public/${name} 이 ${(bytes / 2 ** 20).toFixed(1)} MiB 다. 빌드마다 통째로 다시 올라가므로 split-static-layers.mjs 의 STATIC_LAYERS 에 묶음으로 넣는다. 파일 하나면 폴더에 담는다 (ADR-0122).`);
  }
});

test('a game with a lot of art has its own layer', () => {
  const games = fileURLToPath(new URL('../public/games/', import.meta.url)), limit = 10 * 2 ** 20, sizes = {};
  const walk = path => readdirSync(join(games, path), { withFileTypes: true }).forEach(entry => {
    const child = `${path}/${entry.name}`, name = `games${child}`;
    if (entry.isDirectory()) return entry.name.startsWith('_') || walk(child);
    if (!name.endsWith('.html') && !isGameCode(name)) sizes[gameOf(name)] = (sizes[gameOf(name)] ?? 0) + lstatSync(join(games, child)).size;
  });
  if (existsSync(games)) walk('');
  for (const [game, bytes] of Object.entries(sizes)) {
    assert.ok(bytes <= limit || LARGE_GAMES.includes(game), `게임 ${game} 의 그림 · 소리 · 모델이 ${(bytes / 2 ** 20).toFixed(1)} MiB 다. 다른 게임을 고칠 때 함께 올라가지 않게 split-static-layers.mjs 의 LARGE_GAMES 와 Dockerfile 의 COPY 에 넣는다 (ADR-0122).`);
  }
});
