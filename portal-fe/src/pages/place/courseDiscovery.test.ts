import { describe, expect, it } from 'vitest';
import { restoreCourseState, rememberCourseState, courseDistance, nearbyCourses, regionalCourses, validCourseCenter, type DiscoveryCourse } from './courseDiscoveryData';
const center = { latitude: 37.564, longitude: 127.016 };
const row = (id: string, latitude = center.latitude, placeIds: string[] = []): DiscoveryCourse => ({
  id, title: '서울 골목 여행', latitude, longitude: center.longitude, region: '11', stopCount: 4, placeIds,
});
describe('offline course discovery', () => {
  it('rejects own/exact courses and bounds distance and result count', () => {
    const rows = [row('42'), row('2', 37.565, ['42']), row('3', 37.566), row('4', 37.567), row('5', 37.568), row('6', 37.569), row('7', 38)];
    expect(nearbyCourses(rows, center, '42').map(c => c.course.id)).toEqual(['3', '4', '5']);
    expect(courseDistance(center, center)).toBe(0);
    expect(nearbyCourses([row('8', 38)], center, '42')).toEqual([]);
  });
  it('rejects missing, invalid and foreign coordinates', () => {
    expect(validCourseCenter()).toBe(false);
    expect(validCourseCenter({ latitude: NaN, longitude: 127 })).toBe(false);
    expect(validCourseCenter({ latitude: 0, longitude: 0 })).toBe(false);
    expect(nearbyCourses([row('1')], { latitude: 0, longitude: 0 }, '42')).toEqual([]);
  });
  it('filters by administrative code and literal normalized course title', () => {
    const rows = [row('1'), { ...row('2'), title: '바다 여행', region: '26' }];
    expect(regionalCourses(rows, '26', '').map(c => c.id)).toEqual(['2']);
    expect(regionalCourses(rows, '', ' 골목 ').map(c => c.id)).toEqual(['1']);
    expect(regionalCourses(rows, '26', '서울')).toEqual([]);
  });
});

it('retains the complete published index and finds three courses around Sindang-dong (42)', async () => {
  const { default: snapshot } = await import('../../../public/place-courses/discovery.json');
  const courses = snapshot as DiscoveryCourse[];
  expect(courses).toHaveLength(1020);
  expect(new Set(courses.map(c => c.id)).size).toBe(1020);
  const nearest = nearbyCourses(courses, { latitude: 37.563058077, longitude: 127.0146067184 }, '42');
  expect(nearest.map(c => c.course.id)).toEqual(['61338', '61001', '61023']);
  expect(nearest.map(c => c.course.stopCount)).toEqual([4, 5, 6]);
  expect(nearest.every(c => c.distance <= 5 && !c.course.placeIds.includes('42'))).toBe(true);
});


it('exposes exact linked 3D stops in course order and distinguishes narration', async () => {
  const { default: snapshot } = await import('../../../public/place-courses/discovery.json');
  const { default: sites } = await import('./tour3d/sites.json');
  const courses = snapshot as DiscoveryCourse[];
  expect(courses.filter(c => c.tours?.length)).toHaveLength(238);
  expect(regionalCourses(courses, '', '', true)).toHaveLength(74);
  for (const course of courses) {
    const tours = course.tours ?? [];
    expect(new Set(tours.map(t => t.siteId)).size).toBe(tours.length);
    for (const tour of tours) {
      const site = sites.find(site => site.id === tour.siteId)!;
      expect(String(site.attractionId)).toBe(tour.stopId);
      expect(course.placeIds).toContain(tour.stopId);
      expect(tour.narrated).toBe(site.points.length > 0);
    }
  }
  expect(courses.find(c => c.id === '61001')?.tours?.[0]).toMatchObject({ siteId: 'tour-2470006', stopId: '9856', narrated: true });
  expect(courses.find(c => c.id === '61023')?.tours?.map(t => t.stopId)).toEqual(['10937', '4']);
  expect(courses.find(c => c.id === '61338')?.tours?.map(t => t.stopId)).toEqual(['7166', '9856']);
  expect(courses.find(c => c.id === '61001')?.schedule).toBe('5시간');
  expect(courses.find(c => c.id === '61698')?.schedule).toBe('7시간');
  expect(courses.find(c => c.id === '61338')?.schedule).toBeUndefined();
});

it('includes only the nine reviewed half-day courses with linked endpoints and published facts', async () => {
  const { default: snapshot } = await import('../../../public/place-courses/discovery.json');
  const courses = snapshot as DiscoveryCourse[];
  const halfDays = regionalCourses(courses, '', '', false, true);
  expect(halfDays.map(c => c.id).sort()).toEqual(['60767', '60883', '60985', '60986', '61039', '61126', '61270', '61383', '61441']);
  for (const course of halfDays) {
    expect(course.halfDay?.duration).toMatch(/^[34]시간$/);
    expect(Number.parseFloat(course.halfDay!.distance)).toBeGreaterThan(0);
    expect(Number.parseFloat(course.halfDay!.distance)).toBeLessThanOrEqual(5);
    expect(course.halfDay?.firstStop).toBeTruthy();
    expect(course.halfDay?.lastStop).toBeTruthy();
    expect(course.halfDay?.caveat).toBeTruthy();
    expect(course.placeIds.length).toBeGreaterThanOrEqual(2);
  }
  expect(regionalCourses(courses, '11', '', false, true)).toHaveLength(2);
  expect(regionalCourses(courses, '26', '', false, true)).toEqual([]);
});

it('uses exact Gongju linked-stop region and retains distance-inconsistent courses outside half-day', async () => {
  const { default: snapshot } = await import('../../../public/place-courses/discovery.json');
  const courses = snapshot as DiscoveryCourse[];
  expect(regionalCourses(courses, '44', '', false, true).some(course => course.id === '60767')).toBe(true);
  expect(regionalCourses(courses, '36', '').some(course => course.id === '60767')).toBe(false);
  for (const id of ['61022', '61124']) {
    expect(courses.find(course => course.id === id)).toBeDefined();
    expect(courses.find(course => course.id === id)?.halfDay).toBeUndefined();
  }
});

it('scopes hub selections to the initial region and safely ignores invalid session state', () => {
  const state = { region: '26', title: '바다', halfDayOnly: true, narratedOnly: false, shown: 18 };
  rememberCourseState('test.course.hub.11', state);
  expect(restoreCourseState('test.course.hub.11', '11')).toEqual(state);
  expect(restoreCourseState('test.course.hub.26', '26')).toMatchObject({ region: '26', title: '', shown: 6 });
  sessionStorage.setItem('test.course.invalid', JSON.stringify({ ...state, shown: Infinity }));
  expect(restoreCourseState('test.course.invalid', '11')).toMatchObject({ region: '11', shown: 6 });
  expect(restoreCourseState(undefined, '11')).toMatchObject({ region: '11', shown: 6 });
});
