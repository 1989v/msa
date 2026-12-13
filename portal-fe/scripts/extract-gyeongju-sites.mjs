// Run explicitly when the offline catalogue changes; never part of the portal build.
// Usage: node scripts/extract-gyeongju-sites.mjs ../../korea-dioramas/data/gyeongju/catalogue.json
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const source = readFileSync(process.argv[2]);
const catalogue = JSON.parse(source);
const sites = catalogue.sites.filter(s => s.kind === 'site').map(s => ({
  id: s.id, name: s.name, latitude: s.located ? s.lat : null, longitude: s.located ? s.lon : null,
})).sort((a, b) => a.id.localeCompare(b.id));
if (sites.length !== 240 || new Set(sites.map(s => s.id)).size !== 240) throw Error('Expected 240 unique fixed sites; review catalogue changes');
writeFileSync(new URL('../src/pages/place/gyeongju-sites.json', import.meta.url), JSON.stringify({
  source: 'korea-dioramas/data/gyeongju/catalogue.json',
  sourceUrl: 'https://www.khs.go.kr/cha/SearchKindOpenapiList.do',
  sha256: createHash('sha256').update(source).digest('hex'), sites,
}, null, 2) + '\n');
