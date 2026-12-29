/** Offline only: node scripts/generate-place-courses.mjs <snapshot.json> */
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const input = process.argv[2];
if (!input) throw new Error('Provide the Korean course snapshot JSON path');
const courses = JSON.parse(readFileSync(input, 'utf8'));
const directory = fileURLToPath(new URL('../public/place-courses/', import.meta.url));
mkdirSync(directory, { recursive: true });
const byPlace = new Map();
for (const course of courses) {
  if (course.category !== 'course' || !/^\d+$/.test(String(course.id))) continue;
  // Keep the published array order, including repetitions and stops without links.
  const stops = (course.courseStops ?? []).map(s => ({
    name: s.name, id: s.attractionId == null ? null : String(s.attractionId),
    contentId: s.contentId == null ? null : String(s.contentId),
  }));
  let intro = {};
  try { intro = JSON.parse(course.introRaw ?? '{}'); } catch { /* No published schedule. */ }
  const usable = value => typeof value === 'string' && value.trim() !== '기타' ? value.trim() : '';
  const schedule = usable(intro.schedule) || usable(intro.taketime);
  const record = { id: String(course.id), title: course.title, schedule, stops };
  for (const id of new Set(stops.map(s => s.id).filter(id => id && /^\d+$/.test(id)))) {
    if (!byPlace.has(id)) byPlace.set(id, []);
    byPlace.get(id).push(record);
  }
}
const ids = [...byPlace.keys()].sort((a,b) => Number(a)-Number(b));
const shards = Array.from({ length: 64 }, () => ({}));
for (const id of ids) shards[Number(id) % 64][id] = byPlace.get(id);
for (const [index, shard] of shards.entries()) writeFileSync(`${directory}bucket-${index}.json`, JSON.stringify(shard) + '\n');
writeFileSync(fileURLToPath(new URL('../src/pages/place/coursePlaceIds.json', import.meta.url)), JSON.stringify(ids) + '\n');
console.log(`${courses.length} source courses; ${ids.length} linked attractions`);
