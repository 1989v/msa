import { describe, expect, it } from 'vitest';
import { courseSchedule } from './CoursePreview';
import { parsePlaceHubState } from './placeHubState';
describe('local itinerary and return state', () => {
  it('uses only the published schedule', () => {
    expect(courseSchedule('{"schedule":"1박2일","taketime":"3시간"}')).toBe('1박2일');
    expect(courseSchedule('{"taketime":"3시간"}')).toBe('');
    expect(courseSchedule('broken')).toBe('');
  });
  it('validates private map return state', () => {
    const raw = { keyword: '', attributes: [], page: 0, createdAt: 1000, mobileView: 'map', mapCamera: { lat: 37, lng: 127, zoom: 12 }, listScrollY: 300 };
    const known = { categories: [], attributes: [], eventStatuses: [], conditionParams: [] };
    expect(parsePlaceHubState(raw, known, 1000)?.mapCamera?.zoom).toBe(12);
    expect(parsePlaceHubState({ ...raw, mapCamera: { lat: 999, lng: 127, zoom: 12 } }, known, 1000)).toBeNull();
  });
});
