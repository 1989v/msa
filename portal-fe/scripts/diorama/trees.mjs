// node trees.mjs <folder written by trees.py> <diorama source folder>: compresses the tree pictures and copies their sizes.
// Each picture is written twice, `-s` being the one for phones; the shape picture is always the smaller size.
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const sharp = createRequire(path.join(process.env.DIORAMA_NODE ?? process.cwd(), 'x.js'))('sharp'), [from, to] = process.argv.slice(2), out = `${to}/kit/trees`; fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true }); let sum = 0;
const write = async (file, size, name, options) => { const b = await sharp(`${from}/${file}`).resize(size).webp({ ...options, effort: 6 }).toBuffer(); fs.writeFileSync(`${out}/${name}.webp`, b); sum += b.length; };
for (const f of fs.readdirSync(from).filter((f) => f.endsWith('.png'))) { const name = f.replace('.png', '');
  if (name.endsWith('-n')) await write(f, 1024, name, { quality: 60 });
  else { await write(f, 2048, name, { quality: 52, alphaQuality: 30 }); await write(f, 1024, `${name}-s`, { quality: 58, alphaQuality: 35 }); } }
fs.copyFileSync(`${from}/trees.json`, `${to}/trees.json`); console.log('total', (sum / 1024) | 0, 'KB');
