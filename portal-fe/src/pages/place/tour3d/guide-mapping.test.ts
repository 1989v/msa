import { filterGuides } from './guide-filter';
import { describe, it, expect } from 'vitest';
import { containsFootprint, guideFootprints, osmKey } from './guide-mapping';
import type { Site, TourPoint } from './types';
const point = { id:'way-123', title:'근정전', titleEn:'Geunjeongjeon', kind:'building', lat:37, lon:127 } as TourPoint;
const site = { lat:37, lon:127, points:[point] } as Site;
const b = { osm:'way/123', ring:[-10,-10,10,-10,10,10,-10,10] };
describe('guide mapping', () => {
 it('normalizes complete OSM identifiers without prefix collisions', () => {
  expect(osmKey('way-123')).toBe('way/123');
  expect(osmKey('relation-123')).toBe('relation/123');
  expect(guideFootprints(site,{buildings:[b]}).get(point.id)).toBe(b);
 });
 it('rejects duplicate matches and shared footprints', () => {
  expect(guideFootprints(site,{buildings:[b,b]}).size).toBe(0);
  expect(guideFootprints({...site,points:[point,{...point,id:'other'}]},{buildings:[b]}).size).toBe(0);
 });
 it('excludes holes and outdoor guides', () => {
  expect(containsFootprint({...b,holes:[[-2,-2,2,-2,2,2,-2,2]]},0,0)).toBe(false);
  expect(guideFootprints({...site,points:[{...point,id:'outdoor',kind:'feature'}]},{buildings:[b]}).size).toBe(0);
  expect(guideFootprints({...site,points:[{...point,kind:'feature'}]},{buildings:[b]}).get(point.id)).toBe(b);
  expect(guideFootprints({...site,points:[{...point,id:'way-999'}]},{buildings:[b]}).size).toBe(0);
 });
 it('searches both languages and filters categories without changing selection', () => {
  expect(filterGuides([point], 'geunjeong', 'all')).toEqual([point]);
  expect(filterGuides([point], '근정', 'building')).toEqual([point]);
  expect(filterGuides([point], '', 'feature')).toEqual([]);
 });
});
