import { describe, expect, it } from 'vitest';
import { searchTourPoints, siteInRegion } from './search';
import { activityRegion, itineraryIntent } from '../searchIntent';
describe('local guide discovery', () => {
  it('resolves Korean and English exact point names to the same guide', () => {
    const ko = searchTourPoints('근정전')[0];
    const en = searchTourPoints('Geunjeongjeon')[0];
    expect(ko.point.id).toBe(en.point.id);
    expect(ko.site.id).toBe(en.site.id);
    expect(ko.point.title).toContain('근정전');
  });
  it('includes Gwangju and Jeonnam in the merged region', () => {
    expect(siteInRegion('29', '12')).toBe(true);
    expect(siteInRegion('46', '12')).toBe(true);
    expect(siteInRegion('41', '12')).toBe(false);
  });
  it('only infers explicit unambiguous activity regions', () => {
    expect(activityRegion('서울 아이와 실내')).toBe('서울');
    expect(activityRegion('경주 야경')).toBe('경주');
    expect(activityRegion('광주 야경')).toBeNull();
    expect(activityRegion('서울랜드')).toBeNull();
    expect(itineraryIntent('부산 1박2일')).toBe(true);
  });
});
