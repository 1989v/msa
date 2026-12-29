import { requestedDuration } from './searchIntent';
import type { Attraction } from '../../api/placeApi';
export function courseSchedule(raw?: string | null): string {
  try {
    const info = JSON.parse(raw ?? '{}');
    const usable = (value: unknown) => typeof value === 'string' && value.trim() !== '기타' ? value.trim() : '';
    return usable(info.schedule) || usable(info.taketime);
  } catch { return ''; }
}
/** Stable partition within each server page; never discard other published schedules. */
export function prioritizeCourseDuration(items: Attraction[], duration: string | null): Attraction[] {
  if (!duration) return items;
  const exact = (item: Attraction) => item.category === 'course' && requestedDuration(courseSchedule(item.introRaw)) === duration;
  return [...items.filter(exact), ...items.filter(item => !exact(item))];
}
