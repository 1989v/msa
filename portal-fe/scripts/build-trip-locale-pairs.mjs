/** Offline only. Input: public EN attraction snapshot with verified alternateId/titleLocal.
 * Example: node scripts/build-trip-locale-pairs.mjs /tmp/place-en-1229-pairs.json
 * Never guesses pairs from coordinates or similar names. Official 3D site names take precedence.
 */
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const base = fileURLToPath(new URL('../src/pages/place/', import.meta.url));
if (!process.argv[2]) throw new Error('Provide a local public English attraction snapshot JSON');
const rows = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const pairs = new Map();
const ambiguous = new Set();
for (const row of rows) {
  if (!/^\d+$/.test(String(row.id)) || !/^\d+$/.test(String(row.alternateId)) || !/[가-힣]/u.test(row.titleLocal ?? '') || !row.title) continue;
  const key = String(row.alternateId);
  if (pairs.has(key) && pairs.get(key).en.id !== String(row.id)) ambiguous.add(key);
  pairs.set(key, { ko: { id: key, name: row.titleLocal }, en: { id: String(row.id), name: row.title } });
}
for (const key of ambiguous) pairs.delete(key);
for (const site of JSON.parse(fs.readFileSync(`${base}tour3d/sites.json`, 'utf8'))) {
  if (site.attractionId && site.alternateId && site.titleEn) pairs.set(String(site.attractionId), {
    ko: { id: String(site.attractionId), name: site.title }, en: { id: String(site.alternateId), name: site.titleEn },
  });
}
const result = [...pairs.values()].sort((a, b) => Number(a.ko.id) - Number(b.ko.id));
const enIds = new Set(result.map(pair => pair.en.id));
if (enIds.size !== result.length) throw new Error('Ambiguous English identifiers: review source before publishing');
fs.writeFileSync(`${base}tripLocalePairs.json`, `${JSON.stringify(result, null, 2)}\n`);
fs.writeFileSync(`${base}tripIdentityPairs.json`, `${JSON.stringify(result.map(pair => [pair.ko.id, pair.en.id]))}\n`);
console.log(`${result.length} verified language pairs; ${ambiguous.size} ambiguous Korean pairs excluded before site overrides`);
