import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, symlinkSync, utimesSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { regionalPath, splitDioramaLayer, stableDioramaName } from './split-diorama-layer.mjs';

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), 'diorama-layer-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const dist = join(root, 'dist'), stable = join(root, 'stable');
  mkdirSync(join(dist, regionalPath), { recursive: true });
  return { root, dist, stable, put(name, value) { const path = join(dist, name);mkdirSync(dirname(path), { recursive: true });writeFileSync(path, value);return path; } };
}
function snapshot(root, prefix = '') {
  const result = {};
  if (!existsSync(root)) return result;
  for (const name of readdirSync(root).sort()) {
    const path = join(root, name), relative = prefix + name;
    if (lstatSync(path).isDirectory()) Object.assign(result, snapshot(path, relative + '/'));
    else result[relative] = createHash('sha256').update(readFileSync(path)).digest('hex');
  }
  return result;
}

test('stable selection excludes both runtimes and every non-binary file', () => {
  assert.equal(stableDioramaName('subject.abc.bin'), true);
  for (const name of ['viewer.abc.bin', 'exhibits.abc.bin', 'viewer.bin', 'exhibits.bin', 'data.json', 'image.glb']) assert.equal(stableDioramaName(name), false, name);
});

test('partition and nginx-style overlay preserve every path and byte, including unrelated/previous assets', t => {
  const f = fixture(t);
  f.put(`${regionalPath}/data.abc.bin`, Buffer.from([0, 255, 19]));
  f.put(`${regionalPath}/base.abc.bin`, 'frozen terrain');
  f.put(`${regionalPath}/viewer.abc.bin`, 'map runtime');
  f.put(`${regionalPath}/exhibits.abc.bin`, 'exhibit runtime');
  f.put(`${regionalPath}/nested/data.bin`, 'nested file stays in dist');
  f.put(`${regionalPath}/notice.txt`, 'license');
  f.put('dioramas/gyeongju/gyeongju.html', 'entry');
  f.put('assets/current.js', 'current');
  f.put('games/site/index.html', 'game');
  const prev = join(f.root, '.prev-release');mkdirSync(prev);writeFileSync(join(prev, 'untouched'), 'previous');
  const before = snapshot(f.dist), previous = snapshot(prev);
  const result = splitDioramaLayer(f.dist, f.stable);
  assert.deepEqual(result, { files: 2, bytes: 17 });
  assert.equal(existsSync(join(f.dist, regionalPath, 'data.abc.bin')), false);
  assert.equal(existsSync(join(f.dist, regionalPath, 'viewer.abc.bin')), true);
  assert.equal(existsSync(join(f.dist, regionalPath, 'exhibits.abc.bin')), true);
  assert.deepEqual(snapshot(prev), previous);
  const html = join(f.root, 'nginx-html');cpSync(f.stable, html, { recursive: true });cpSync(f.dist, html, { recursive: true });
  assert.deepEqual(snapshot(html), before);
});

test('stable payload content and metadata stay identical across volatile rebuilds', t => {
  const first = fixture(t), second = fixture(t);
  for (const [index, f] of [first, second].entries()) {
    const path = f.put(`${regionalPath}/data.abc.bin`, 'unchanged compressed payload');
    utimesSync(path, 100 + index, 50000 + index);
    f.put(`${regionalPath}/viewer.${index}.bin`, `runtime ${index}`);
    f.put('index.html', `shell ${index}`);
    splitDioramaLayer(f.dist, f.stable);
  }
  assert.deepEqual(snapshot(first.stable), snapshot(second.stable));
  for (const f of [first, second]) {
    const stat = lstatSync(join(f.stable, regionalPath, 'data.abc.bin'));
    assert.equal(stat.mtimeMs, 0);assert.equal(stat.mode & 0o777, 0o644);
    assert.equal(lstatSync(join(f.stable, regionalPath)).mtimeMs, 0);
  }
});

test('reject unsafe staging roots, stale outputs and symlink payloads before moving data', t => {
  const f = fixture(t), source = f.put(`${regionalPath}/data.abc.bin`, 'data');
  assert.throws(() => splitDioramaLayer(f.dist, f.dist), /separate/);
  assert.throws(() => splitDioramaLayer(f.dist, join(f.dist, 'stable')), /separate/);
  mkdirSync(f.stable);writeFileSync(join(f.stable, 'stale'), 'stale');
  assert.throws(() => splitDioramaLayer(f.dist, f.stable), /empty/);
  rmSync(join(f.stable, 'stale'));
  symlinkSync(source, join(f.dist, regionalPath, 'data.link.bin'));
  assert.throws(() => splitDioramaLayer(f.dist, f.stable), /regular/);
  assert.equal(existsSync(source), true);
});

test('empty regional input still creates a valid independent COPY source', t => {
  const f = fixture(t);rmSync(join(f.dist, 'dioramas'), { recursive: true });
  assert.deepEqual(splitDioramaLayer(f.dist, f.stable), { files: 0, bytes: 0 });
  assert.equal(existsSync(join(f.stable, regionalPath)), true);
});

test('Dockerfile splits only after existing build/retention work, stable COPY precedes volatile COPY', () => {
  const dockerfile = readFileSync(new URL('../Dockerfile', import.meta.url), 'utf8');
  const split = dockerfile.indexOf('node scripts/split-diorama-layer.mjs dist /diorama-static');
  assert.ok(split > dockerfile.indexOf('node scripts/retain-assets.mjs'));
  assert.ok(split > dockerfile.indexOf('node scripts/prerender-seo.mjs'));
  assert.ok(split > dockerfile.indexOf('node scripts/strip-html-comments.mjs'));
  const immutable = dockerfile.indexOf('COPY --from=builder /diorama-static /usr/share/nginx/html');
  assert.ok(immutable > split);
  assert.ok(immutable < dockerfile.indexOf('COPY --from=builder /app/dist /usr/share/nginx/html'));
  assert.ok(dockerfile.includes('COPY --from=builder /app/dist-releases /usr/share/nginx/asset-releases'));
  assert.ok(dockerfile.includes('COPY nginx.conf /etc/nginx/templates/default.conf.template'));
});

test('checked-in Gyeongju payloads reassemble byte-for-byte at their original URLs', t => {
  const f = fixture(t);
  const publicRoot = fileURLToPath(new URL('../public/dioramas/gyeongju/', import.meta.url));
  const regionRoot = join(f.dist, 'dioramas/gyeongju');
  cpSync(publicRoot, regionRoot, { recursive: true });
  const original = snapshot(f.dist);
  const selected = Object.keys(original).filter(path => path.startsWith(regionalPath + '/') && !path.slice(regionalPath.length + 1).includes('/') && stableDioramaName(path.slice(regionalPath.length + 1)));
  const bytes = selected.reduce((sum, path) => sum + lstatSync(join(f.dist, path)).size, 0);
  const result = splitDioramaLayer(f.dist, f.stable);
  assert.deepEqual(result, { files: selected.length, bytes });
  const served = join(f.root, 'served');cpSync(f.stable, served, { recursive: true });cpSync(f.dist, served, { recursive: true });
  assert.deepEqual(snapshot(served), original);
  console.log(JSON.stringify({ actualFilesVerified: Object.keys(original).length, independentStableFiles: result.files, independentStableBytes: result.bytes, independentStableMiB: result.bytes / 2 ** 20 }));
});
