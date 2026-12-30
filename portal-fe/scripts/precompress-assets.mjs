/**
 * 이름에 해시가 든 JS·CSS 옆에 brotli 사본(`<이름>.br`)을 만든다.
 *
 * nginx 기본 이미지에는 brotli 모듈이 없어 요청을 받을 때 br 로 압축하지 못한다. 미리 구워 두면 nginx.conf 가
 * br 을 받는 요청에 그 파일을 그대로 내보낸다. 요청 때 하는 gzip 보다 작다.
 *
 * 직전 릴리스에서 넘어온 파일(retain-assets)은 그 이미지에 사본이 이미 있다. 풀어서 원본과 같으면 다시 압축하지 않고
 * 가져다 쓴다. 사본이 원본보다 작지 않으면 만들지 않는다 — 그 파일은 nginx 가 원본으로 낸다.
 *
 * 사용: node scripts/precompress-assets.mjs <assetsDir> [prevAssetsDir]
 */
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { brotliCompressSync, brotliDecompressSync, constants } from 'node:zlib';

const compress = (raw) =>
  brotliCompressSync(raw, {
    params: { [constants.BROTLI_PARAM_QUALITY]: constants.BROTLI_MAX_QUALITY, [constants.BROTLI_PARAM_SIZE_HINT]: raw.length },
  });

/** 직전 이미지의 사본이 이 원본을 압축한 것일 때만 돌려준다. */
function reusable(prevAssets, name, raw) {
  const prev = prevAssets && join(prevAssets, `${name}.br`);
  if (!prev || !existsSync(prev)) return null;
  try {
    const copy = readFileSync(prev);
    return brotliDecompressSync(copy).equals(raw) ? copy : null;
  } catch {
    return null;
  }
}

export function precompressAssets({ assetsDir, prevAssets }) {
  const result = { made: 0, reused: 0, kept: 0, skipped: 0, rawBytes: 0, brBytes: 0 };
  for (const name of readdirSync(assetsDir)) {
    const file = join(assetsDir, name);
    if (!/\.(js|css)$/.test(name) || !statSync(file).isFile()) continue;
    const raw = readFileSync(file);
    const target = `${file}.br`;
    let copy;
    if (existsSync(target)) {
      copy = readFileSync(target);
      result.kept++;
    } else {
      const previous = reusable(prevAssets, name, raw);
      copy = previous ?? compress(raw);
      if (copy.length >= raw.length) {
        result.skipped++;
        continue;
      }
      writeFileSync(target, copy);
      result[previous ? 'reused' : 'made']++;
    }
    result.rawBytes += raw.length;
    result.brBytes += copy.length;
  }
  return result;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [assetsDir, prevAssets] = process.argv.slice(2);
  if (!assetsDir) {
    console.error('사용: node scripts/precompress-assets.mjs <assetsDir> [prevAssetsDir]');
    process.exit(2);
  }
  const r = precompressAssets({ assetsDir, prevAssets });
  console.log(`precompress-assets: 새로 ${r.made}개 · 직전 릴리스에서 ${r.reused}개 · 그대로 ${r.kept}개 · 만들지 않음 ${r.skipped}개 · ${r.rawBytes}B → ${r.brBytes}B`);
}
