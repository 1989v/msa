import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
// Offline export inputs only. Never calls TourAPI or a geocoder.
// Region discovery filters: representative coordinates matched against Natural Earth
// admin-1 10m polygons; coastal exceptions use confirmed source sidoCode or a verified
// linked stop region (first linked stop, second for 61077). These are browsing areas,
// not a guarantee of official administrative membership.
// https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-1-states-provinces/
const [anchorsPath, regionsPath, outputPath = 'public/place-courses/discovery.json'] = process.argv.slice(2);
if (!anchorsPath || !regionsPath) throw new Error('Usage: node scripts/build-course-discovery.mjs anchors.json regions.json [output.json]');
const anchors = JSON.parse(readFileSync(anchorsPath, 'utf8'));
const regions = JSON.parse(readFileSync(regionsPath, 'utf8'));
const sites = JSON.parse(readFileSync(new URL('../src/pages/place/tour3d/sites.json', import.meta.url), 'utf8'));
const allowed = new Set(['11','26','27','28','29','30','31','36','41','51','43','44','52','46','47','48','50']);
// Reviewed candidates: docs/research/2026-12-29-place-course-opportunities.md.
// Revalidate eligibility on every export; unreviewed short courses stay out.
const halfDayCandidates = {
  '61441': '경복궁·종묘의 관람 조건과 입장 시각을 확인해 주세요.',
  '61270': '사라봉에는 경사와 계단이 있습니다. 이동 경로를 확인해 주세요.',
  '61383': '박물관 휴관일과 유적 출입구를 확인해 주세요.',
  '61124': '식사 장소의 영업 여부와 관람 시간을 확인해 주세요.',
  '61126': '북촌의 방문 제한 구역과 시간을 확인해 주세요.',
  '60767': '왕릉의 현재 명칭과 장소 사이 이동 경로를 확인해 주세요.',
  '60883': '두 방문지 중 한 곳은 식사 장소입니다. 영업 여부를 확인해 주세요.',
  '60985': '다른 김해 코스와 방문지가 겹칩니다. 방문 순서를 확인해 주세요.',
  '60986': '시설 내부 관람 가능 여부를 확인해 주세요.',
  '61022': '등산 구간이 안내 거리에 포함됐는지 확인해 주세요.',
  '61039': '전시관의 현재 명칭과 시장까지 이동 경로를 확인해 주세요.',
};
const stopEvidence = JSON.parse(readFileSync(new URL('./course-discovery-stop-evidence.json', import.meta.url), 'utf8'));
const ids = new Set();
const rows = anchors.map(course => {
  const id = String(course.id);
  if (ids.has(id)) throw new Error(`Duplicate course ${id}`);
  ids.add(id);
  let region = String(regions[id] ?? '');
  if (region && !allowed.has(region)) throw new Error(`Missing or invalid region for ${id}`);
  let intro = {};
  try { intro = JSON.parse(course.introRaw ?? '{}'); } catch { /* Optional source text. */ }
  const concise = value => typeof value === 'string' ? value.replace(/<[^>]*>/g, '').replace(/&[^;\s]+;/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 80) : '';
  const schedule = concise(intro.schedule);
  const publishedSchedule = schedule && schedule !== '기타' ? schedule : concise(intro.taketime);
  let halfDay;
  if (Object.hasOwn(halfDayCandidates, id)) {
    const duration = publishedSchedule.match(/^(?:약\s*)?(\d+(?:\.\d+)?)시간(?:\s*(\d+)분)?$/);
    const distanceText = concise(intro.distance);
    const distance = distanceText.match(/^(?:약\s*)?(\d+(?:\.\d+)?)\s*(?:km|㎞)$/i);
    const minutes = duration ? Number(duration[1]) * 60 + Number(duration[2] ?? 0) : 0;
    const km = distance ? Number(distance[1]) : 0;
    const stops = course.courseStops ?? [];
    if (!(minutes > 0 && minutes <= 240 && km > 0 && km <= 5 && stops.length >= 2
      && stops.every(stop => stop.attractionId != null && String(stop.name ?? '').trim()))) {
      throw new Error(`Reviewed half-day candidate no longer qualifies: ${id}`);
    }
    const linked = stopEvidence.courses[id];
    if (!Array.isArray(linked) || linked.length !== stops.length || linked.some((point, index) =>
      String(point.id) !== String(stops[index].attractionId) || String(point.contentId) !== String(stops[index].contentId)
      || !Number.isFinite(point.latitude) || point.latitude < 33 || point.latitude > 39
      || !Number.isFinite(point.longitude) || point.longitude < 124 || point.longitude > 132)) {
      throw new Error(`Missing or mismatched linked-stop evidence: ${id}`);
    }
    // Coarse admin polygons place Gongju's course centre in Sejong. All four exact
    // linked stops identify Chungnam; do not generalize legacy sido codes elsewhere.
    if (id === '60767') {
      if (!linked.every(point => point.sidoCode === '44')) throw new Error('Gongju linked regions changed');
      region = '44';
    }
    const rad = Math.PI / 180;
    const lowerBound = linked.slice(1).reduce((total, point, index) => {
      const previous = linked[index];
      const v = Math.sin((point.latitude - previous.latitude) * rad / 2) ** 2
        + Math.cos(previous.latitude * rad) * Math.cos(point.latitude * rad)
        * Math.sin((point.longitude - previous.longitude) * rad / 2) ** 2;
      return total + 6371 * 2 * Math.asin(Math.sqrt(Math.min(1, v)));
    }, 0);
    // Ordered straight segments are a lower bound, never a route-distance estimate.
    // Keep inconsistent courses searchable, but omit their reviewed half-day badge.
    if (lowerBound <= km) halfDay = { duration: publishedSchedule, distance: distanceText,
      firstStop: stops[0].name, lastStop: stops.at(-1).name, caveat: halfDayCandidates[id] };
  }
  const seenSites = new Set();
  const tours = (course.courseStops ?? []).flatMap(stop => {
    const site = sites.find(site => String(site.attractionId) === String(stop.attractionId)
      && site.contentIds.includes(String(stop.contentId)));
    if (!site || seenSites.has(site.id)) return [];
    seenSites.add(site.id);
    return [{ siteId: site.id, stopId: String(stop.attractionId), name: stop.name, narrated: site.points.length > 0 }];
  });
  return { id, title: course.title, latitude: course.latitude, longitude: course.longitude,
    region, ...(halfDay ? { halfDay } : {}), ...(publishedSchedule ? { schedule: publishedSchedule } : {}), ...(tours.length ? { tours } : {}), stopCount: course.courseStops?.length ?? null,
    placeIds: [...new Set((course.courseStops ?? []).filter(stop => stop.attractionId != null).map(stop => String(stop.attractionId)))] };
}).sort((a, b) => Number(a.id) - Number(b.id));
for (const id of Object.keys(halfDayCandidates)) {
  if (!ids.has(id)) throw new Error(`Missing reviewed half-day candidate: ${id}`);
}
writeFileSync(resolve(outputPath), `${JSON.stringify(rows)}\n`);
console.log(`Wrote ${rows.length} courses (${Buffer.byteLength(JSON.stringify(rows))} bytes)`);
