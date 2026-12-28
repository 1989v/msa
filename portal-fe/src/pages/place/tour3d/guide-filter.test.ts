import { describe, expect, it } from 'vitest';
import { filterGuides } from './guide-filter';
import type { TourPoint } from './types';

const points: TourPoint[] = [
  { id: 'gate', title: '광화문', titleEn: 'Gwanghwa Gate', kind: 'building', lat: 0, lon: 0, description: '', sourceUrl: '' },
  { id: 'garden', title: '정원', titleEn: 'Garden', kind: 'feature', lat: 0, lon: 0, description: '', sourceUrl: '' },
];
describe('guide title search', () => {
  it.each([' 광 화 문 ', 'ＧＷＡＮＧＨＷＡ　ＧＡＴＥ', 'gwanghwa  gate', 'GWANGHWAGATE', '광화문'])('normalizes %s without changing content', query => {
    expect(filterGuides(points, query, 'all')).toEqual([points[0]]);
    expect(points[0].titleEn).toBe('Gwanghwa Gate');
  });
  it('combines category with either title and treats whitespace as an empty query', () => {
    expect(filterGuides(points, 'gate', 'feature')).toEqual([]);
    expect(filterGuides(points, '  \t', 'feature')).toEqual([points[1]]);
  });
});
