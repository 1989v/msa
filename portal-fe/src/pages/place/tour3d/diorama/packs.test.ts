import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { brotliDecompressSync } from 'node:zlib';
import { Material } from 'three';
import { describe, expect, it } from 'vitest';
import kit from './kit.json';
import hours from './hours.json';
import packs from './packs.json';
import { COLOUR } from './palette';
import terms from './parts.json';
import { openPack, type Pack, type PackHeader } from './container';
import { packObject } from './geometry';
import sites from '../sites.json';

// The rules of docs/standards/diorama-guide.md that a machine can decide, read from the files that are served.
const KB = 1024;
const LIMIT = { base: 1400 * KB, ground: 300 * KB, hall: 500 * KB, total: 350 * KB * KB };
/** Share of the main subject that must be visible in the opening view. */
const SEEN = 0.35;

const folder = join(process.cwd(), 'public/dioramas/packs'), files = readdirSync(folder), size = (file: string) => statSync(join(folder, file)).size;
const open = (file: string): Pack => {
  const raw = brotliDecompressSync(readFileSync(join(folder, file)));
  expect(file.split('.').at(-3), file).toBe(createHash('sha256').update(raw).digest('hex').slice(0, 12));
  return openPack(new Uint8Array(raw).buffer);
};
const header = (file: string) => open(file).header as PackHeader & { seen?: number };
const manifest: Record<string, string> = packs, bases = Object.entries(manifest).map(([id, file]) => ({ id, file, head: header(file) }));

describe('diorama packs', () => {
  it('has one model for every place on the list', () => {
    expect(Object.keys(manifest).sort()).toEqual(sites.map((site) => site.id).sort());
  });

  it('opens every place in daylight', () => {
    expect(Object.keys(hours).sort()).toEqual(Object.keys(manifest).sort());
    expect(Object.values(hours).every((hour) => hour >= 9 && hour <= 16)).toBe(true);
  });

  it('serves exactly the files the models ask for', () => {
    const wanted = new Set(bases.flatMap(({ file, head }) => [file, head.ground!, ...Object.values(head.near ?? {})]));
    expect([...wanted].filter((file) => !files.includes(file)), 'missing').toEqual([]);
    expect(files.filter((file) => !wanted.has(file)), 'left over').toEqual([]);
  });

  it('has only names the server lets through', () => {
    // nginx answers 404 to a pack whose name its two patterns do not cover, and the viewer then shows no near model.
    const rules = [...readFileSync(join(process.cwd(), 'nginx.conf'), 'utf8').matchAll(/location ~ "(\^\/dioramas\/packs\/.+)" \{/g)].map((rule) => new RegExp(rule[1]));
    expect(rules.length).toBeGreaterThan(1);
    expect(files.filter((file) => !rules.some((rule) => rule.test(`/dioramas/packs/${file}`)))).toEqual([]);
  });

  it('lists the materials in one order everywhere', () => {
    // A building is one file for every place that shows it, and it knows its materials only by their place in this list.
    const longest = bases.map(({ head }) => head.mats!).reduce((a, b) => (b.length > a.length ? b : a));
    expect(bases.filter(({ head }) => head.mats!.some((name, i) => name !== longest[i])).map(({ id }) => id)).toEqual([]);
  });

  it('reads every model back whole', () => {
    // A building names its materials by their place in the list of every scene that shows it.
    const limits = new Map<string, number>();
    for (const { head } of bases) for (const file of Object.values(head.near ?? {})) limits.set(file, Math.min(limits.get(file) ?? Infinity, head.mats!.length));
    const broken = files.filter((file) => file.endsWith('.bin')).filter((file) => {
      const pack = open(file), limit = pack.header.mats?.length ?? limits.get(file) ?? 0;
      return pack.header.meshes.some((mesh) => {
        if (mesh.grid) return false;
        const { position } = pack.corners(mesh), last = [...pack.indices(mesh)].reduce((top, i) => Math.max(top, i), 0);
        return last !== mesh.v - 1 || position.some((value, i) => i % 4 === 3 && (value & 2047) >= limit) || (mesh.inst && pack.placed(mesh).some((value) => !Number.isFinite(value)));
      });
    });
    expect(broken).toEqual([]);
  }, 120_000);

  it('draws the land where the buildings expect it', () => {
    // `relief` is worked out apart from the land, on a grid of its own. The hills start at the edge of the ground.
    const off = bases.flatMap(({ id, file }) => {
      const pack = open(file), { R, relief } = pack.header, n = relief!.n, cell = (2 * R!) / (n - 1), z = (p: number, q: number) => relief!.z[p * n + q] / 10;
      return pack.header.meshes.filter((mesh) => mesh.grid).flatMap((mesh) => {
        const position = packObject(pack, mesh, new Material()).geometry.getAttribute('position').array, count = mesh.grid!.far ? mesh.grid!.columns : position.length / 4, gap: number[] = [];
        for (let k = 0; k < count; k++) {
          const [x, y, height] = position.slice(k * 4, k * 4 + 3), u = Math.max(0, (x + R!) / cell), v = Math.max(0, (y + R!) / cell), a = Math.min(n - 2, u | 0), b = Math.min(n - 2, v | 0);
          gap.push(Math.abs(height - ((z(a, b) * (1 - u + a) + z(a + 1, b) * (u - a)) * (1 - v + b) + (z(a, b + 1) * (1 - u + a) + z(a + 1, b + 1) * (u - a)) * (v - b))));
        }
        gap.sort((p, q) => p - q);
        return gap[gap.length >> 1] < 0.3 ? [] : [`${id} ${mesh.name} ${gap[gap.length >> 1].toFixed(2)} m`];
      });
    });
    expect(off).toEqual([]);
  }, 60_000);

  it('stays inside the download budget', () => {
    const over = files.filter((file) => size(file) > LIMIT[file.split('-')[0] as 'base' | 'ground' | 'hall']);
    expect(over.map((file) => `${file} ${Math.round(size(file) / KB)} KB`)).toEqual([]);
    expect(files.reduce((sum, file) => sum + size(file), 0)).toBeLessThan(LIMIT.total);
  });

  it('opens on a view that shows the main subject', () => {
    expect(bases.filter(({ head }) => !((head.seen ?? 0) >= SEEN)).map(({ id, head }) => `${id} ${head.seen}`)).toEqual([]);
  });

  it('names every part in Korean and English and gives every material a colour or a texture', () => {
    const known = terms as unknown as Record<string, string[]>, textured = kit.tex as Record<string, unknown>;
    const parts = new Set(bases.flatMap(({ head }) => (head.nodes ?? []).flatMap((node) => node.parts.map(([term]) => term))));
    expect([...parts].filter((term) => ![0, 2, 3, 4].every((i) => known[term]?.[i]?.trim()))).toEqual([]);
    // JSON keeps the last of two entries with one key, so a repeated key would show one place the words of another.
    const keys = [...readFileSync(join(process.cwd(), 'src/pages/place/tour3d/diorama/parts.json'), 'utf8').matchAll(/^ +"([^"]+)":/gm)].map(([, key]) => key);
    expect(keys.filter((key, i) => keys.indexOf(key) !== i)).toEqual([]);
    expect(keys).toHaveLength(Object.keys(known).length);
    // Courtyard paving and stone slabs have an image of their own: kit/court.webp, kit/slab.webp.
    const mats = new Set(bases.flatMap(({ head }) => head.mats ?? [])), paved = ['court', 'slab'];
    expect([...mats].filter((name) => !COLOUR[name] && !textured[name] && !paved.includes(name))).toEqual([]);
  });
});
