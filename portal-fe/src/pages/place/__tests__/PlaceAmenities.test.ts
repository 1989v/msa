import { describe,it,expect } from 'vitest';
import { currentShelter, nearestAmenities, type Amenity } from '../PlaceAmenitiesData';
const row:Amenity={id:'1',lat:37.5,lon:127,name:'test',address:'',phone:'',date:'2026-12-29'};
describe('seasonal amenities',()=>{
 it('uses June–September and expires source after a year, without open claims',()=>{
  expect(currentShelter(row,'2026-12-30')).toBe(false);
  expect(currentShelter(row,'2027-06-01')).toBe(true);
  expect(currentShelter(row,'2028-06-01')).toBe(false);
  expect(currentShelter(row,'2027-10-01')).toBe(false);
  expect(currentShelter({...row,date:''},'2027-06-01')).toBe(false);
 });
 it('limits to nearest two inside 1km and drops invalid coordinates',()=>{
  const rows=[row,{...row,id:'2',lat:37.501},{...row,id:'3',lat:37.502},{...row,id:'4',lat:38},{...row,id:'bad',lat:NaN}];
  expect(nearestAmenities(rows,37.5,127,'toilet','').map(p=>p.row.id)).toEqual(['1','2']);
  expect(nearestAmenities(rows,37.5,127,'shelter','2026-12-30')).toEqual([]);
 });
});
