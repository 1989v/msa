import type { WeatherOutlook } from '../../api/placeApi';
import { courseDistance, validCourseCenter } from './courseDiscoveryData';
export type IndoorCandidate = { id: string; title: string; alternateId?: string; latitude: number; longitude: number; closedWeekdays: string[] };
export type WetPeriod = { date: string; period: 'am' | 'pm' | 'allDay'; pop: number | null; sky: string; issuedAt: string; source: 'SHORT' | 'MID' };
const validDate = (date: string) => /^\d{4}-\d{2}-\d{2}$/.test(date) && Number.isFinite(Date.parse(`${date}T00:00Z`)) && new Date(`${date}T00:00Z`).toISOString().slice(0, 10) === date;
/** Forecast dates and source timestamps are KST; today's finished morning is never proposed. */
export function wetPeriods(weather: WeatherOutlook | undefined, now = Date.now()): WetPeriod[] {
  if (!weather) return [];
  const kst = new Date(now + 9 * 3600000);
  const today = kst.toISOString().slice(0, 10), tomorrow = new Date(now + 33 * 3600000).toISOString().slice(0, 10);
  return weather.days.flatMap(day => {
    if (!validDate(day.date) || ![today, tomorrow].includes(day.date) || !['SHORT', 'MID'].includes(day.source)) return [];
    const issue = day.source === 'SHORT' ? weather.shortBaseAt : weather.midTmFc;
    if (!issue || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$/.test(issue) || !validDate(issue.slice(0, 10)) || Number(issue.slice(11, 13)) > 23 || Number(issue.slice(14, 16)) > 59 || Number(issue.slice(17, 19) || 0) > 59) return [];
    const age = now - Date.parse(`${issue}+09:00`);
    if (!Number.isFinite(age) || age < 0 || age > (day.source === 'SHORT' ? 24 : 30) * 3600000) return [];
    return (['am', 'pm', 'allDay'] as const).flatMap(period => {
      if (day.date === today && period === 'am' && kst.getUTCHours() >= 12) return [];
      const half = day[period];
      if (!half || (half.pop !== null && (!Number.isFinite(half.pop) || half.pop < 0 || half.pop > 100))) return [];
      if (!(half.pop !== null && half.pop >= 60) && !/^(?:(?:구름많고|흐리고) )?(?:비|눈|비\/눈|소나기|빗방울|눈날림|빗방울눈날림)$/.test(half.sky)) return [];
      return [{ date: day.date, period, pop: half.pop, sky: half.sky, issuedAt: issue, source: day.source }];
    });
  }).sort((a, b) => a.date.localeCompare(b.date) || ['am', 'pm', 'allDay'].indexOf(a.period) - ['am', 'pm', 'allDay'].indexOf(b.period));
}
export function nearestIndoor(rows: IndoorCandidate[], center: { latitude: number; longitude: number; id: string; alternateId?: string | null }, date: string) {
  if (!validCourseCenter(center) || !validDate(date)) return [];
  const weekday = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'][new Date(`${date}T00:00Z`).getUTCDay()];
  return rows.filter(row => row.id !== center.id && row.alternateId !== center.id && row.id !== center.alternateId && validCourseCenter(row) && !row.closedWeekdays.includes(weekday))
    .map(place => ({ place, distance: courseDistance(center, place) })).filter(row => row.distance <= 5)
    .sort((a, b) => a.distance - b.distance || Number(a.place.id) - Number(b.place.id)).slice(0, 3);
}
let pending: Promise<IndoorCandidate[]> | undefined;
export function loadIndoorCandidates() {
  return pending ??= fetch('/place-courses/indoor.json').then(async response => {
    if (!response.ok) throw new Error('Indoor catalogue unavailable');
    const value = await response.json();
    if (!Array.isArray(value.items) || value.items.length > 500 || value.items.some((row: IndoorCandidate) => !row || typeof row.id !== 'string' || !/^\d{1,19}$/.test(row.id) || typeof row.title !== 'string' || !row.title.trim() || row.title.length > 300 || !validCourseCenter(row) || !Array.isArray(row.closedWeekdays) || row.closedWeekdays.some(day => !['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'].includes(day)) || (row.alternateId !== undefined && !/^\d{1,19}$/.test(row.alternateId)))) throw new Error('Invalid indoor catalogue');
    return value.items as IndoorCandidate[];
  }).catch(error => { pending = undefined; throw error; });
}
