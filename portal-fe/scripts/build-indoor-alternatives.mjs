import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
// Offline service exports only; descriptive text is eligibility evidence, never republished.
const [directory, output = 'public/place-courses/indoor.json'] = process.argv.slice(2);
if (!directory) throw new Error('Usage: node scripts/build-indoor-alternatives.mjs export-directory [output.json]');
const files = readdirSync(directory).filter(name => /^ko-\d+\.json$/.test(name));
const pages = files.map(name => ({ name, data: JSON.parse(readFileSync(resolve(directory, name), 'utf8')) }));
const total = pages[0]?.data.total;
if (!Number.isInteger(total) || total <= 0 || pages.length !== total
  || pages.some(({ data }) => data.total !== total || !Array.isArray(data.items))
  || Array.from({ length: total }, (_, i) => `ko-${i}.json`).some(name => !files.includes(name))) throw new Error('Missing or incomplete offline pages');
const rows = pages.flatMap(page => page.data.items);
if (!rows.length) throw new Error('Empty offline catalogue');
const weekdays = { 일: 'SUN', 월: 'MON', 화: 'TUE', 수: 'WED', 목: 'THU', 금: 'FRI', 토: 'SAT' };
function weekly(row) {
  const days = (row.closedWeekdays ?? []).filter(day => Object.values(weekdays).includes(day));
  const text = row.restDate ?? '';
  const exact = text.match(/^매주\s*((?:[일월화수목금토]요일)(?:\s*[,·]\s*[일월화수목금토]요일)*)\s*(?:\/|$)/);
  if (/매주/.test(text) && !exact && !days.length) return null;
  if (exact && !/격주|매월|첫째|둘째|셋째|넷째|마지막|제외/.test(text)) {
    for (const name of exact[1].match(/[일월화수목금토]요일/g)) days.push(weekdays[name[0]]);
  }
  return [...new Set(days)];
}
const title = /(박물관|미술관|과학관|전시관|도서관|전시실|기념관|아쿠아리움)(?:$|[ (])/;
const evidence = /기획전|전시실|열람실|실내|전시 공간|전시공간|전시홀|자료실|전시동|상설전|전시장은/;
const excluded = /야외|옥외|노천|폐관|폐업|휴관 중|휴관중|임시휴관|임시 휴관|운영 중단|운영중단/;
const seen = new Set();
const items = rows.filter(row => {
  if (seen.has(row.id)) throw new Error(`Duplicate identity: ${row.id}`);
  seen.add(row.id);
  return row.source === 'TOURAPI' && row.contentTypeId === '14' && title.test(row.title) && evidence.test(row.overview ?? '')
    && !excluded.test(`${row.title} ${row.overview ?? ''} ${row.restDate ?? ''}`)
    && ['WEEKLY', 'UNKNOWN', 'ALWAYS_OPEN', 'NO_WEEKLY'].includes(row.closureState)
    && Number.isFinite(row.latitude) && row.latitude >= 33 && row.latitude <= 39 && Number.isFinite(row.longitude) && row.longitude >= 124 && row.longitude <= 132
    && /^\d{1,19}$/.test(row.id) && weekly(row) !== null;
}).map(row => ({ id: row.id, title: row.title, latitude: row.latitude, longitude: row.longitude,
  ...(row.alternateId && /^\d{1,19}$/.test(row.alternateId) ? { alternateId: row.alternateId } : {}),
  closedWeekdays: weekly(row)
})).sort((a, b) => Number(a.id) - Number(b.id));
writeFileSync(resolve(output), JSON.stringify({ asOf: '2026-12-29', source: 'https://www.data.go.kr/data/15101578/openapi.do', items }) + '\n');
console.log(`Wrote ${items.length} indoor candidates from ${rows.length} offline records`);
