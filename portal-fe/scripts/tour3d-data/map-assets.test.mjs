import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { sceneAssets, tourMapAssets } from './map-assets.mjs';
test('exact bytes determine immutable URL; other JSON is excluded', () => {
  const directory = mkdtempSync(join(tmpdir(), 'tour-map-'));
  try {
    writeFileSync(join(directory, 'tour-123.json'), '{"buildings":[]}\n');
    writeFileSync(join(directory, 'index.json'), '{}');
    const [first] = sceneAssets(directory);
    assert.equal(sceneAssets(directory).length, 1);
    assert.match(first.url, /^\/assets\/tour-map-tour-123\.[a-f0-9]{64}\.bin$/);
    assert.equal(sceneAssets(directory)[0].url, first.url);
    writeFileSync(join(directory, 'tour-123.json'), '{"buildings":[1]}\n');
    assert.notEqual(sceneAssets(directory)[0].url, first.url);
  } finally { rmSync(directory, { recursive: true }); }
});
test('dev serves exact snapshot; absent hashes never fall through to SPA', () => {
  const plugin = tourMapAssets(); plugin.configResolved({ root: process.cwd() });
  const source = plugin.load('\0tour-map-assets');
  const manifest = JSON.parse(source.slice('export default '.length, -1));
  let middleware; plugin.configureServer({ middlewares: { use(fn) { middleware = fn; } } });
  for (const [url, expected] of [[Object.values(manifest)[0], 200], ['/assets/tour-map-missing.bin', 404], ['/dioramas/tours/missing.json', 404]]) {
    const response = { statusCode: 200, headers: {}, setHeader(k,v) { this.headers[k] = v; }, end(bytes) { this.bytes = bytes; } };
    middleware({url}, response, () => assert.fail('must not fall through'));
    assert.equal(response.statusCode, expected);
    if (expected === 200) assert.ok(JSON.parse(response.bytes.toString()).source.licenseUrl);
  }
});
test('production emits hashed bytes and legacy symlink without duplicate payload', async () => {
  const { mkdirSync, readFileSync, readlinkSync } = await import('node:fs');
  const root = mkdtempSync(join(tmpdir(), 'tour-map-build-'));
  try {
    mkdirSync(join(root, 'public/dioramas/tours'), { recursive: true });
    writeFileSync(join(root, 'public/dioramas/tours/tour-1.json'), '{}\n');
    const plugin = tourMapAssets();
    plugin.configResolved({root, command: 'build', build: {outDir: 'dist'}});
    plugin.generateBundle.call({emitFile(asset) {
      const path = join(root, 'dist', asset.fileName);
      mkdirSync(join(path, '..'), {recursive: true}); writeFileSync(path, asset.source);
    }});
    mkdirSync(join(root, 'dist/dioramas/tours'), {recursive: true});
    writeFileSync(join(root, 'dist/dioramas/tours/tour-1.json'), '{}\n');
    plugin.closeBundle();
    const legacy = join(root, 'dist/dioramas/tours/tour-1.json');
    assert.match(readlinkSync(legacy), /^\.\.\/\.\.\/assets\/tour-map-tour-1\.[a-f0-9]{64}\.bin$/);
    assert.equal(readFileSync(legacy, 'utf8'), '{}\n');
  } finally { rmSync(root, {recursive: true}); }
});
