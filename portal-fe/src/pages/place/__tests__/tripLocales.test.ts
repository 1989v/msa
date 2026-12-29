import { describe, expect, it } from 'vitest';
import pairs from '../tripLocalePairs.json';
import { containsCourse, localizedStop, sameTripStop, tripShareText, type TripStop } from '../tripPlan';
const ko: TripStop = { id: '1', name: '경복궁', lang: 'ko', latitude: 37.57, longitude: 126.97 };
const en: TripStop = { ...ko, id: '21', name: 'Gyeongbokgung Palace', lang: 'en' };
describe('verified trip language projection', () => {
  it('translates display and shared links without mutating saved originals', () => {
    expect(localizedStop(ko, 'en', pairs)).toMatchObject(en);
    expect(ko.id).toBe('1');
    expect(tripShareText([ko], 'en', pairs)).toContain('/en/attractions/21');
    expect(tripShareText([en], 'ko', pairs)).toContain('/attractions/1');
  });
  it('retains unmatched originals safely', () => {
    const unknown = { ...ko, id: '999999' };
    expect(localizedStop(unknown, 'en', pairs)).toBe(unknown);
    expect(tripShareText([unknown], 'en', pairs)).toContain('/attractions/999999');
  });
  it('recognizes mixed languages while preserving revisit counts', () => {
    expect(sameTripStop(ko, en, pairs)).toBe(true);
    expect(containsCourse([en], [ko], pairs)).toBe(true);
    expect(containsCourse([en], [ko, ko], pairs)).toBe(false);
    expect(containsCourse([ko, en], [ko, ko], pairs)).toBe(true);
  });
});
