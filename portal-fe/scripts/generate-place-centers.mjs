import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const root = new URL('../', import.meta.url);
const sites = JSON.parse(readFileSync(new URL('src/pages/place/tour3d/sites.json', root), 'utf8'));
// Deliberately exclude names, guide text and point geometry from the runtime lookup.
const rows = sites.map(site => ({ siteId: site.id, lat: site.lat, lon: site.lon, region: site.sidoCode, ids: [site.attractionId, site.alternateId].filter(Boolean), contentIds: site.contentIds }));
const text = `${JSON.stringify(rows)}\n`;
const target = new URL('src/data/placeCenters.json', root);
if (process.argv.includes('--check')) {
 if (readFileSync(target, 'utf8') !== text) throw new Error(`Stale representative centers: run node ${fileURLToPath(import.meta.url)}`);
} else writeFileSync(target, text);
