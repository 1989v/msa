export interface DiscoveryCourse {
  id: string; title: string; latitude: number | null; longitude: number | null;
  halfDay?: { duration: string; distance: string; firstStop: string; lastStop: string; caveat: string };
  schedule?: string; tours?: { siteId: string; stopId: string; name: string; narrated: boolean }[];
  region: string; stopCount: number | null; placeIds: string[];
}
export const COURSE_REGIONS: Record<string, string> = {
  '11': '서울', '26': '부산', '27': '대구', '28': '인천', '29': '광주', '30': '대전',
  '31': '울산', '36': '세종', '41': '경기', '51': '강원', '43': '충북', '44': '충남',
  '52': '전북', '46': '전남', '47': '경북', '48': '경남', '50': '제주',
};
export function validCourseCenter(center?: { latitude: number; longitude: number }): boolean {
  return !!center && Number.isFinite(center.latitude) && Number.isFinite(center.longitude)
    && center.latitude >= 33 && center.latitude <= 39 && center.longitude >= 124 && center.longitude <= 132;
}
export function courseDistance(a: { latitude: number; longitude: number }, b: { latitude: number; longitude: number }): number {
  const rad = Math.PI / 180;
  const v = Math.sin((b.latitude - a.latitude) * rad / 2) ** 2
    + Math.cos(a.latitude * rad) * Math.cos(b.latitude * rad) * Math.sin((b.longitude - a.longitude) * rad / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(Math.min(1, v)));
}
export function nearbyCourses(courses: DiscoveryCourse[], center: { latitude: number; longitude: number }, id: string) {
  if (!validCourseCenter(center)) return [];
  return courses.filter(c => c.id !== id && !c.placeIds.includes(id) && c.latitude != null && c.longitude != null)
    .map(course => ({ course, distance: courseDistance(center, { latitude: course.latitude!, longitude: course.longitude! }) }))
    .filter(c => c.distance <= 5).sort((a, b) => a.distance - b.distance || Number(a.course.id) - Number(b.course.id)).slice(0, 3);
}
export function regionalCourses(courses: DiscoveryCourse[], region: string, title: string, narratedOnly = false, halfDayOnly = false) {
  const query = title.trim().normalize('NFKC').toLocaleLowerCase('ko');
  return courses.filter(c => (!halfDayOnly || !!c.halfDay) && (!narratedOnly || c.tours?.some(t => t.narrated)) && (!region || c.region === region) && (!query || c.title.normalize('NFKC').toLocaleLowerCase('ko').includes(query)));
}
let cached: Promise<DiscoveryCourse[]> | undefined;
export function loadCourseDiscovery(): Promise<DiscoveryCourse[]> {
  return cached ??= fetch('/place-courses/discovery.json').then(response => {
    if (!response.ok) throw new Error('Course index unavailable');
    return response.json() as Promise<DiscoveryCourse[]>;
  }).catch(error => { cached = undefined; throw error; });
}

export type CourseDiscoveryState = { region: string; title: string; halfDayOnly: boolean; narratedOnly: boolean; shown: number };
const courseStates = new Map<string, CourseDiscoveryState>();
export function initialCourseState(initialRegion: string): CourseDiscoveryState {
  return { region: COURSE_REGIONS[initialRegion] ? initialRegion : '', title: '', halfDayOnly: false, narratedOnly: false, shown: 6 };
}
export function restoreCourseState(key: string | undefined, initialRegion: string): CourseDiscoveryState {
  const fallback = initialCourseState(initialRegion);
  if (!key) return fallback;
  try {
    const raw = sessionStorage.getItem(key);
    if (!raw) return courseStates.get(key) ?? fallback;
    if (raw.length > 2000) return fallback;
    const value = JSON.parse(raw);
    if (typeof value.region !== 'string' || (value.region !== '' && !COURSE_REGIONS[value.region]) || typeof value.title !== 'string' || value.title.length > 300
      || typeof value.halfDayOnly !== 'boolean' || typeof value.narratedOnly !== 'boolean' || !Number.isInteger(value.shown) || value.shown < 6 || value.shown > 1200 || value.shown % 6 !== 0) return fallback;
    return { region: value.region, title: value.title, halfDayOnly: value.halfDayOnly, narratedOnly: value.narratedOnly, shown: value.shown };
  } catch { return courseStates.get(key) ?? fallback; }
}
export function rememberCourseState(key: string | undefined, state: CourseDiscoveryState) {
  if (!key) return;
  courseStates.set(key, state);
  try { sessionStorage.setItem(key, JSON.stringify(state)); } catch { /* Keep selection in memory when session storage is unavailable. */ }
}
