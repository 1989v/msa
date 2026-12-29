import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { describe, expect, it } from 'vitest';
import evidence from '../../../scripts/course-discovery-stop-evidence.json';
const exporter = resolve('scripts/build-course-discovery.mjs');
function run(change?: (rows: ReturnType<typeof fixtures>) => void) {
  const directory = mkdtempSync(resolve(tmpdir(), 'course-export-'));
  try {
    const rows = fixtures(); change?.(rows);
    const anchors = resolve(directory, 'anchors.json'), regions = resolve(directory, 'regions.json'), output = resolve(directory, 'output.json');
    writeFileSync(anchors, JSON.stringify(rows));
    writeFileSync(regions, JSON.stringify(Object.fromEntries(rows.map(row => [row.id, row.id === '60767' ? '36' : '11']))));
    execFileSync(process.execPath, [exporter, anchors, regions, output], { stdio: 'pipe' });
    return JSON.parse(readFileSync(output, 'utf8')) as { id: string; region: string; halfDay?: unknown }[];
  } finally { rmSync(directory, { recursive: true, force: true }); }
}
function fixtures() {
  return Object.entries(evidence.courses).map(([id, stops]) => ({ id, title: `Course ${id}`, latitude: stops[0].latitude, longitude: stops[0].longitude,
    introRaw: JSON.stringify({ schedule: '기타', taketime: '4시간', distance: id === '61022' ? '1.18km' : id === '61124' ? '2.89km' : '5km' }),
    courseStops: stops.map((stop, order) => ({ order, attractionId: stop.id, contentId: stop.contentId, name: `Stop ${stop.id}` })) }));
}
describe('linked-stop course export evidence', () => {
  it('corrects only Gongju and keeps distance anomalies searchable without half-day labels', () => {
    const rows = run();
    expect(rows).toHaveLength(11);
    expect(rows.filter(row => row.halfDay)).toHaveLength(9);
    expect(rows.find(row => row.id === '60767')?.region).toBe('44');
    expect(rows.find(row => row.id === '60883')?.region).toBe('11');
    for (const id of ['61022', '61124']) expect(rows.find(row => row.id === id)?.halfDay).toBeUndefined();
  });
  it('rejects changed content identities and missing linked evidence', () => {
    expect(() => run(rows => { rows[0].courseStops[0].contentId = '999999'; })).toThrow();
    expect(() => run(rows => { rows[0].courseStops.pop(); })).toThrow();
  });
});
