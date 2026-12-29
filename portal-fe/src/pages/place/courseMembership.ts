export interface CourseStop { name: string; id: string | null; contentId: string | null }
export interface ContainingCourse { id: string; title: string; schedule?: string; stops: CourseStop[] }

/** Both identifiers must agree where the source supplies a content identifier. */
export function coursePositions(course: ContainingCourse, id: string, contentId?: string | null): number[] {
  return course.stops.flatMap((stop, index) =>
    stop.id === id && (!stop.contentId || stop.contentId === contentId) ? [index] : []);
}

export async function loadContainingCourses(id: string, contentId?: string | null): Promise<ContainingCourse[]> {
  if (!/^\d+$/.test(id)) return [];
  const { default: ids } = await import('./coursePlaceIds.json');
  if (!ids.includes(id)) return [];
  const response = await fetch(`/place-courses/bucket-${Number(id) % 64}.json`);
  if (!response.ok) return [];
  const bucket: Record<string, ContainingCourse[]> = await response.json();
  const courses = bucket[id] ?? [];
  const hours = (course: ContainingCourse) => {
    const match = course.schedule?.match(/^(?:약\s*)?(\d+(?:\.\d+)?)시간$/);
    return match ? Number(match[1]) : Infinity;
  };
  return courses.filter(course => coursePositions(course, id, contentId).length > 0)
    .sort((a, b) => hours(a) - hours(b));
}
