import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, readlinkSync, rmSync, symlinkSync, utimesSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { brotliCompressSync } from 'node:zlib';
import { splitStaticLayers, STATIC_LAYERS } from './split-static-layers.mjs';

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
  'index.html': 'shell',
};
// 표에 묶음을 더해도 알고리즘 테스트를 고치지 않게, 예시가 없는 묶음에는 파일 하나를 채운다.
for (const { root } of STATIC_LAYERS) if (!Object.keys(SAMPLE).some(path => path.startsWith(`${root}/`))) SAMPLE[`${root}/sample.bin`] = 'sample';

function fixture(t, changes = {}) {
  const root = mkdtempSync(join(tmpdir(), 'static-layers-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const dist = join(root, 'dist'), staging = join(root, 'staging');
  for (const [name, value] of Object.entries({ ...SAMPLE, ...changes })) {
    mkdirSync(dirname(join(dist, name)), { recursive: true });
    writeFileSync(join(dist, name), value);
  }
  symlinkSync('../../assets/app.js', join(dist, 'dioramas/tours/link.js'));
  return { root, dist, staging };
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
const build = (t, changes) => { const f = fixture(t, changes); splitStaticLayers(f.dist, f.staging); return Object.fromEntries(names.map(name => [name, layer(join(f.staging, name))])); };

test('each file goes to the first matching layer and the overlay restores every path and byte', t => {
  const f = fixture(t), before = contents(f.dist);
  assert.deepEqual(splitStaticLayers(f.dist, f.staging).map(({ name }) => name), names);
  assert.deepEqual(paths(join(f.staging, 'diorama-regional')), ['dioramas/gyeongju/regional/data.abc.bin']);
  assert.equal(paths(join(f.staging, 'dioramas')).length, 6);
  assert.deepEqual(paths(join(f.staging, 'games')), ['games/site/Build/site.wasm.gz', 'games/site/main.js']);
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
  splitStaticLayers(f.dist, f.staging);
  for (const name of names) assert.deepEqual(layer(join(f.staging, name)), first[name], name);
  for (const [path, mode, mtime, content] of names.flatMap(name => first[name])) assert.deepEqual(content === null ? [mode, mtime] : mode, content === null ? ['40755', 0] : '100644', path);
});

test('an edit changes only its own layer', t => {
  const before = build(t);
  for (const [path, owner] of [['dioramas/gyeongju/regional/data.abc.bin', 'diorama-regional'], ['dioramas/gyeongju/regional/viewer.abc.bin', 'dioramas'], ['dioramas/tours/tour-1.json', 'dioramas'], ['place-osm/v1/3494/1590-2-0.bin', 'place-osm'], ['travel-national/ja/index.json', 'travel-national'], ['travel-national/ja/places/08.json', 'travel-national'], ['travel-national/zh-CN/details/281736.json', 'travel-national'], ['games/site/main.js', 'games']]) {
    const after = build(t, { [path]: 'edited' });
    assert.deepEqual(names.filter(name => JSON.stringify(after[name]) !== JSON.stringify(before[name])), [owner], path);
  }
});

test('a building and a ground go with the first place that shows them, and a new place touches one pack layer', t => {
  const f = fixture(t);
  splitStaticLayers(f.dist, f.staging);
  const home = Object.fromEntries(names.flatMap(name => paths(join(f.staging, name)).map(path => [path.split('/').at(-1).split('.')[0], name])));
  assert.match(home['base-tour-1'], /^diorama-packs-/);
  assert.notEqual(home['base-tour-1'], home['base-tour-2']);
  assert.deepEqual([home['hall-gate'], home['ground-tour-1'], home['hall-pond']], [home['base-tour-1'], home['base-tour-1'], home['base-tour-2']]);
  const before = build(t), after = build(t, { [`dioramas/packs/base-tour-9.${HASH}.dio.bin`]: pack(`hall-new.${HASH}.dio.bin`), [`dioramas/packs/hall-new.${HASH}.dio.bin`]: 'new' });
  assert.equal(names.filter(name => JSON.stringify(after[name]) !== JSON.stringify(before[name])).length, 1);
});

test('an edit that keeps the file size still changes the modification time nginx puts in the ETag', t => {
  const [before, after] = ['speed=1', 'speed=2'].map(code => {
    const f = fixture(t, { 'games/site/main.js': code });
    splitStaticLayers(f.dist, f.staging);
    return lstatSync(join(f.staging, 'games/games/site/main.js'));
  });
  assert.equal(before.size, after.size);
  assert.notEqual(before.mtimeMs, after.mtimeMs);
  for (const { mtimeMs } of [before, after]) assert.ok(mtimeMs % 1000 === 0 && mtimeMs < Date.now());
});

test('unsafe staging, stale output, a broken link and an empty layer fail before anything moves', t => {
  const f = fixture(t), before = contents(f.dist);
  assert.throws(() => splitStaticLayers(f.dist, f.dist), /separate/);
  assert.throws(() => splitStaticLayers(f.dist, join(f.dist, 'staging')), /separate/);
  mkdirSync(f.staging); writeFileSync(join(f.staging, 'stale'), 'stale');
  assert.throws(() => splitStaticLayers(f.dist, f.staging), /empty/);
  rmSync(join(f.staging, 'stale'));
  symlinkSync('missing.js', join(f.dist, 'games/site/broken.js'));
  assert.throws(() => splitStaticLayers(f.dist, f.staging), /Broken link: games\/site\/broken\.js/);
  rmSync(join(f.dist, 'games/site/broken.js'));
  rmSync(join(f.dist, 'place-osm/v1/3494/1590-2-0.bin'));
  assert.throws(() => splitStaticLayers(f.dist, f.staging), /Layer place-osm has no files/);
  assert.deepEqual(contents(f.dist), before.filter(([path]) => path !== 'place-osm/v1/3494/1590-2-0.bin'));
});

const read = path => readFileSync(new URL(path, import.meta.url), 'utf8').replace(/^\s*#.*$/gm, '');

test('the split is the last builder step and the final image receives every layer before dist', () => {
  const [builder, final] = read('../Dockerfile').split(/^FROM nginx\S*$/m);
  assert.match(builder.match(/^RUN (?:[^\n]*\\\n)*[^\n]*/gm).at(-1), /node scripts\/split-static-layers\.mjs dist \/static-layers$/, '분리한 뒤에 도는 단계는 옮겨진 파일을 보지 못한다');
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
