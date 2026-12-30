import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import kit from './kit.json';
import hours from './hours.json';
import packs from './packs.json';
import { COLOUR } from './palette';
import terms from './parts.json';
import type { PackHeader } from './container';
import sites from '../sites.json';

// The rules of docs/standards/diorama-guide.md that a machine can decide, read from the files that are served.
const KB = 1024;
const LIMIT = { base: 3400 * KB, ground: 700 * KB, hall: 900 * KB, total: 130 * KB * KB };
/** Share of the main subject that must be visible in the opening view. */
const SEEN = 0.35;

const folder = join(process.cwd(), 'public/dioramas/packs'), files = readdirSync(folder), size = (file: string) => statSync(join(folder, file)).size;
const header = (file: string): PackHeader & { seen?: number } => {
  const raw = gunzipSync(readFileSync(join(folder, file)));
  expect(raw.toString('latin1', 0, 4), file).toBe('DIO3');
  expect(file.split('.').at(-3), file).toBe(createHash('sha256').update(raw).digest('hex').slice(0, 12));
  return JSON.parse(raw.toString('utf8', 8, 8 + raw.readUInt32LE(4)));
};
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
    // Courtyard paving and stone slabs have an image of their own: kit/court.webp, kit/slab.webp.
    const mats = new Set(bases.flatMap(({ head }) => head.mats ?? [])), paved = ['court', 'slab'];
    expect([...mats].filter((name) => !COLOUR[name] && !textured[name] && !paved.includes(name))).toEqual([]);
  });
});
