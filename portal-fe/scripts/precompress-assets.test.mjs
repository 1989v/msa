import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { brotliCompressSync, brotliDecompressSync } from 'node:zlib';
import { precompressAssets } from './precompress-assets.mjs';

const script = 'export const answer = () => "카페 음료 비교";\n'.repeat(80);

function workspace() {
  const root = mkdtempSync(join(tmpdir(), 'precompress-'));
  const assetsDir = join(root, 'assets');
  const prevAssets = join(root, 'prev');
  mkdirSync(assetsDir);
  mkdirSync(prevAssets);
  return { assetsDir, prevAssets };
}

test('사본을 풀면 원본과 같고, JS·CSS 가 아닌 파일과 작아지지 않는 파일에는 만들지 않는다', () => {
  const { assetsDir, prevAssets } = workspace();
  writeFileSync(join(assetsDir, 'app-abc.js'), script);
  writeFileSync(join(assetsDir, 'app-abc.css'), '.a{color:red}'.repeat(200));
  writeFileSync(join(assetsDir, 'photo-abc.png'), script);
  writeFileSync(join(assetsDir, 'tiny-abc.js'), 'x');
  const result = precompressAssets({ assetsDir, prevAssets });
  assert.equal(brotliDecompressSync(readFileSync(join(assetsDir, 'app-abc.js.br'))).toString(), script);
  assert.ok(readFileSync(join(assetsDir, 'app-abc.css.br')).length < 200 * 13);
  assert.equal(existsSync(join(assetsDir, 'photo-abc.png.br')), false);
  assert.equal(existsSync(join(assetsDir, 'tiny-abc.js.br')), false);
  assert.deepEqual([result.made, result.reused, result.skipped], [2, 0, 1]);
});

test('직전 릴리스의 사본은 원본이 같을 때만 가져다 쓴다', () => {
  const { assetsDir, prevAssets } = workspace();
  writeFileSync(join(assetsDir, 'same-abc.js'), script);
  writeFileSync(join(assetsDir, 'changed-abc.js'), script);
  // 품질을 낮춘 사본이라 새로 압축한 것과 바이트가 다르다 — 가져다 썼는지 가를 수 있다.
  const previous = brotliCompressSync(Buffer.from(script), { params: { 1: 1 } });
  writeFileSync(join(prevAssets, 'same-abc.js.br'), previous);
  writeFileSync(join(prevAssets, 'changed-abc.js.br'), brotliCompressSync(Buffer.from('다른 내용'.repeat(300))));
  const result = precompressAssets({ assetsDir, prevAssets });
  assert.deepEqual(readFileSync(join(assetsDir, 'same-abc.js.br')), previous);
  assert.equal(brotliDecompressSync(readFileSync(join(assetsDir, 'changed-abc.js.br'))).toString(), script);
  assert.deepEqual([result.made, result.reused], [1, 1]);
});

test('이미 있는 사본은 덮어쓰지 않는다', () => {
  const { assetsDir, prevAssets } = workspace();
  writeFileSync(join(assetsDir, 'app-abc.js'), script);
  writeFileSync(join(assetsDir, 'app-abc.js.br'), 'kept');
  assert.equal(precompressAssets({ assetsDir, prevAssets }).kept, 1);
  assert.equal(readFileSync(join(assetsDir, 'app-abc.js.br'), 'utf8'), 'kept');
});
