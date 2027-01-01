// node added.mjs <lane>=<site>,<site> ... : pack files the main checkout does not have yet, per site and together (a file shared by sites counts once)
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import os from 'node:os';
const home = path.join(os.homedir(), 'IdeaProjects'), P = 'portal-fe/public/dioramas/packs', J = 'portal-fe/src/pages/place/tour3d/diorama/packs.json';
const have = new Set(fs.readdirSync(path.join(home, 'msa-diorama', P))), seen = new Set(); let total = 0;
for (const arg of process.argv.slice(2)) {
  const [lane, sites] = arg.split('='), root = path.join(home, `msa-diorama-${lane}`), manifest = JSON.parse(fs.readFileSync(path.join(root, J)));
  for (const site of sites.split(',')) {
    const file = manifest[site], text = zlib.brotliDecompressSync(fs.readFileSync(path.join(root, P, file))).toString('latin1');
    const names = new Set([file, ...text.match(/(?:hall|ground)-[A-Za-z0-9-]+\.[0-9a-f]{6,}[A-Za-z0-9.]*/g) ?? []]); let bytes = 0, fresh = 0, missing = 0;
    for (const n of names) { if (have.has(n) || seen.has(n)) continue; const f = path.join(root, P, n); if (!fs.existsSync(f)) { missing++; continue; } seen.add(n); fresh++; bytes += fs.statSync(f).size; }
    total += bytes; console.log(lane.padEnd(12), site.padEnd(14), 'files', names.size, 'new', fresh, 'missing', missing, (bytes / 2 ** 20).toFixed(1), 'MiB');
  }
}
console.log('together', (total / 2 ** 20).toFixed(1), 'MiB');
