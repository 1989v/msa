import { describe, expect, it } from 'vitest';
import type { Attraction } from '../../api/placeApi';
import { itineraryRegion } from './searchIntent';
import { courseSchedule, prioritizeCourseDuration } from './coursePreviewData';
import { parsePlaceHubState } from './placeHubState';
describe('local itinerary and return state', () => {
  it('uses only the published schedule', () => {
    expect(courseSchedule('{"schedule":"1박2일","taketime":"3시간"}')).toBe('1박2일');
    expect(courseSchedule('{"taketime":"3시간"}')).toBe('3시간');
    expect(courseSchedule('{"schedule":"기타","taketime":"4시간"}')).toBe('4시간');
    expect(courseSchedule('{"schedule":" ","taketime":"기타"}')).toBe('');
    expect(courseSchedule('{"title":"4시간 여행"}')).toBe('');
    expect(courseSchedule('broken')).toBe('');
  });
  it('recognizes only complete regional itinerary requests', () => {
    expect(itineraryRegion('부산 1박2일')).toBe('부산');
    expect(itineraryRegion('서울 2박 3일')).toBe('서울');
    expect(itineraryRegion('제주 여행코스')).toBe('제주');
    expect(itineraryRegion('경주 일정')).toBe('경주');
    expect(itineraryRegion('서울 당일치기')).toBe('서울');
    expect(itineraryRegion('부산 해운대 여행코스')).toBeNull();
    expect(itineraryRegion('서울랜드')).toBeNull();
  });
  it('stably prioritizes published durations without dropping unknown or other schedules', () => {
    const items = ['당일', '1박2일', '', '1박 2일'].map((schedule, id) => ({ id: String(id), category: 'course', introRaw: JSON.stringify({ schedule }) } as Attraction));
    expect(prioritizeCourseDuration(items, '1박2일').map(item => item.id)).toEqual(['1', '3', '0', '2']);
    expect(items.map(item => item.id)).toEqual(['0', '1', '2', '3']);
  });
  it('validates private map return state', () => {
    const raw = { keyword: '', attributes: [], page: 0, createdAt: 1000, mobileView: 'map', mapCamera: { lat: 37, lng: 127, zoom: 12 }, listScrollY: 300 };
    const known = { categories: [], attributes: [], eventStatuses: [], conditionParams: [] };
    expect(parsePlaceHubState(raw, known, 1000)?.mapCamera?.zoom).toBe(12);
    expect(parsePlaceHubState({ ...raw, mapCamera: { lat: 999, lng: 127, zoom: 12 } }, known, 1000)).toBeNull();
  });
});
