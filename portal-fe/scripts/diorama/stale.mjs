// node stale.mjs <packs dir> <manifest.json> : what no longer fits together after halls were baked again.
// Prints the sites to repack (they name a hall file that was replaced) and the files no site names.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
const [dir, manifest] = process.argv.slice(2), files = new Set(fs.readdirSync(dir)), used = new Set(), repack = new Set();
for (const [id, base] of Object.entries(JSON.parse(fs.readFileSync(manifest)))) {
  used.add(base); if (!files.has(base)) { repack.add(id); continue }
  const text = zlib.brotliDecompressSync(fs.readFileSync(path.join(dir, base))).toString('latin1');
  for (const file of text.match(/(?:hall-[\w-]+\.[0-9a-f]{12}\.dio\.bin|ground-[\w-]+\.[0-9a-f]{12}\.avif)/g) ?? []) { used.add(file); if (!files.has(file)) repack.add(id) }
}
console.log('repack', [...repack].join(' ') || '-'); console.log('unused', [...files].filter((file) => !used.has(file)).join('\n       ') || '-');
