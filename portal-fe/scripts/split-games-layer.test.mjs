import test from 'node:test';
import assert from 'node:assert/strict';
import { cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, symlinkSync, utimesSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { splitGamesLayer } from './split-games-layer.mjs';

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), 'games-layer-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const dist = join(root, 'dist'), stable = join(root, 'stable');
  return { root, dist, stable, put(name, value) { const path = join(dist, name); mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, value); return path; } };
}
/** 경로마다 종류·권한·수정 시각·내용 — 이미지 레이어의 digest 를 정하는 값이다. */
function layer(root, prefix = '') {
  return readdirSync(join(root, prefix)).sort().flatMap(name => {
    const path = join(prefix, name), stat = lstatSync(join(root, path)), head = `${path} ${stat.mode.toString(8)} ${stat.mtimeMs}`;
    return stat.isDirectory() ? [head, ...layer(root, path)] : [`${head} ${readFileSync(join(root, path), 'base64')}`];
  });
}
const contents = root => layer(root).filter(line => line.split(' ').length === 4).map(line => line.replace(/ \S+ \S+ /, ' '));

test('only game payloads move and the overlay restores every path and byte', t => {
  const f = fixture(t);
  f.put('index.html', 'shell');
  f.put('assets/app.js', 'app');
  f.put('games/site/index.html', 'stamped');
  f.put('games/site/main.js', 'code');
  f.put('games/site/Build/site.wasm.gz', Buffer.from([31, 139, 0, 255]));
  f.put('games/thumbs/og/site.png', Buffer.from([137, 80, 78, 71]));
  const before = contents(f.dist);
  assert.deepEqual(splitGamesLayer(f.dist, f.stable), { files: 3, bytes: 12 });
  assert.deepEqual(contents(f.stable).map(line => line.split(' ')[0]), ['games/site/Build/site.wasm.gz', 'games/site/main.js', 'games/thumbs/og/site.png']);
  assert.deepEqual(contents(f.dist).map(line => line.split(' ')[0]), ['assets/app.js', 'games/site/index.html', 'index.html']);
  const html = join(f.root, 'html');
  cpSync(f.stable, html, { recursive: true }); cpSync(f.dist, html, { recursive: true });
  assert.deepEqual(contents(html), before);
});

test('a rebuild that only restamps HTML produces an identical layer', t => {
  const layers = [1, 2].map(build => {
    const f = fixture(t);
    utimesSync(f.put('games/site/main.js', 'code'), build, 50_000 + build);
    f.put('games/lib/auth.js', 'shared');
    f.put('games/site/index.html', `stamp ${build}`);
    splitGamesLayer(f.dist, f.stable);
    return layer(f.stable);
  });
  assert.deepEqual(layers[0], layers[1]);
});

test('an edit that keeps the file size still changes the modification time nginx puts in the ETag', t => {
  const [before, after] = ['speed=1', 'speed=2'].map(code => {
    const f = fixture(t);
    f.put('games/site/main.js', code);
    splitGamesLayer(f.dist, f.stable);
    return lstatSync(join(f.stable, 'games/site/main.js'));
  });
  assert.equal(before.size, after.size);
  assert.notEqual(before.mtimeMs, after.mtimeMs);
  for (const { mtimeMs } of [before, after]) assert.ok(mtimeMs % 1000 === 0 && mtimeMs < Date.now());
});

test('unsafe staging, stale output, links and a missing games tree fail before anything moves', t => {
  const f = fixture(t), source = f.put('games/site/main.js', 'code');
  assert.throws(() => splitGamesLayer(f.dist, f.dist), /separate/);
  assert.throws(() => splitGamesLayer(f.dist, join(f.dist, 'stable')), /separate/);
  mkdirSync(f.stable); writeFileSync(join(f.stable, 'stale'), 'stale');
  assert.throws(() => splitGamesLayer(f.dist, f.stable), /empty/);
  rmSync(join(f.stable, 'stale'));
  symlinkSync(source, join(f.dist, 'games/site/z-link.js'));
  assert.throws(() => splitGamesLayer(f.dist, f.stable), /regular/);
  assert.equal(existsSync(source), true);
  const empty = fixture(t); empty.put('games/site/index.html', 'only html');
  assert.throws(() => splitGamesLayer(empty.dist, empty.stable), /no game payloads/);
});

test('Dockerfile splits after every dist transformation and copies the stable tree before dist', () => {
  const dockerfile = readFileSync(new URL('../Dockerfile', import.meta.url), 'utf8');
  const at = text => { const index = dockerfile.indexOf(text); assert.ok(index >= 0, text); return index; };
  const split = at('node scripts/split-games-layer.mjs dist /games-static');
  for (const step of ['node_modules/.bin/esbuild', "find dist/games -name '*.html'", 'node scripts/strip-html-comments.mjs', 'node scripts/retain-assets.mjs']) assert.ok(at(step) < split, step);
  const copy = at('COPY --from=builder /games-static /usr/share/nginx/html');
  assert.ok(at('COPY --from=builder /diorama-static /usr/share/nginx/html') < copy);
  assert.ok(split < copy && copy < at('COPY --from=builder /app/dist /usr/share/nginx/html'));
});

test('nginx states a cache policy for every game path, because the dates are too old to estimate from', () => {
  const conf = readFileSync(new URL('../nginx.conf', import.meta.url), 'utf8');
  const blocks = [...conf.matchAll(/^ {4}location ([^\n]*?) \{\n([\s\S]*?)^ {4}\}/gm)].filter(([, match]) => /\/games\/(?!_src)/.test(match));
  assert.ok(blocks.some(([, match]) => match === '/games/'), 'fallback for every other game file');
  for (const [, match, body] of blocks) assert.match(body, /add_header Cache-Control "/, match);
});
