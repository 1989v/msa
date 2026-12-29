import { requestedDuration } from './searchIntent';
import type { Attraction, PlaceLang } from '../../api/placeApi';
export function courseSchedule(raw?: string | null): string {
  try { const value = JSON.parse(raw ?? '{}').schedule; return typeof value === 'string' ? value.trim() : ''; } catch { return ''; }
}
/** Stable partition within each server page; never discard other published schedules. */
export function prioritizeCourseDuration(items: Attraction[], duration: string | null): Attraction[] {
  if (!duration) return items;
  const exact = (item: Attraction) => item.category === 'course' && requestedDuration(courseSchedule(item.introRaw)) === duration;
  return [...items.filter(exact), ...items.filter(item => !exact(item))];
}
export default function CoursePreview({ attraction, lang }: { attraction: Attraction; lang: PlaceLang }) {
  if (attraction.category !== 'course') return null;
  const schedule = courseSchedule(attraction.introRaw);
  const stops = attraction.courseStops?.slice().sort((a, b) => a.order - b.order) ?? [];
  return <div className="place-course-preview">
    {schedule && <p>{lang === 'en' ? 'Published schedule: ' : '안내 일정: '}{schedule}</p>}
    {stops.length > 0 && <p>{lang === 'en' ? 'Stops: ' : '경유지: '}{stops.slice(0, 3).map(s => s.name).join(' → ')}{stops.length > 3 ? ` · +${stops.length - 3}` : ''}</p>}
    {!schedule && <p>{lang === 'en' ? 'Duration not provided' : '일정 정보 없음'}</p>}
  </div>;
}
