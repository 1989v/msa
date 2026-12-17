/** Isolate immutable Gyeongju payloads after every normal dist transformation.
 * Final nginx COPY overlays the two trees at their original relative paths.
 */
import { existsSync, lstatSync, mkdirSync, readdirSync, renameSync, utimesSync, chmodSync } from 'node:fs';
import { join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

export const regionalPath = 'dioramas/gyeongju/regional';
export const stableDioramaName = name => name.endsWith('.bin') && !/^(viewer|exhibits)\./.test(name);

export function splitDioramaLayer(distDir, stableDir) {
  const dist = resolve(distDir), stable = resolve(stableDir);
  if (dist === stable || dist.startsWith(stable + sep) || stable.startsWith(dist + sep)) {
    throw new Error('dist and stable staging trees must be separate');
  }
  if (existsSync(stable) && readdirSync(stable).length) {
    throw new Error('stable staging tree must be empty; refusing stale payloads');
  }
  const source = join(dist, regionalPath), target = join(stable, regionalPath);
  const files = existsSync(source) ? readdirSync(source).filter(stableDioramaName).sort() : [];
  // Validate the complete selection before moving any file.
  const entries = files.map(name => {
    const path = join(source, name), stat = lstatSync(path);
    if (!stat.isFile() || stat.isSymbolicLink()) throw new Error(`Expected regular regional payload: ${name}`);
    return { name, path, bytes: stat.size };
  });
  mkdirSync(target, { recursive: true });
  for (const { name, path } of entries) {
    const output = join(target, name);
    renameSync(path, output);
    // Canonical metadata makes this layer repeatable even after a cache miss.
    // Payload bytes are never parsed, rewritten or recompressed.
    chmodSync(output, 0o644);
    utimesSync(output, 0, 0);
  }
  for (const path of [target, join(stable, 'dioramas/gyeongju'), join(stable, 'dioramas'), stable]) {
    chmodSync(path, 0o755);
    utimesSync(path, 0, 0);
  }
  return { files: entries.length, bytes: entries.reduce((sum, entry) => sum + entry.bytes, 0) };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [dist, stable] = process.argv.slice(2);
  if (!dist || !stable) throw new Error('Usage: split-diorama-layer.mjs DIST STABLE_STAGING');
  console.log(JSON.stringify(splitDioramaLayer(dist, stable)));
}
