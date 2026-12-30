import {expect,it} from 'vitest';
import rows from '../data/placeCenters.json';
import sites from '../pages/place/tour3d/sites.json';
import {representativeCenter,withRepresentativeCoordinates,withNationalCoordinates} from './placeCenters';
import {validateTrip} from '../pages/place/tripPlan';
it('keeps the compact lookup in sync with all reviewed site centers without point geometry',()=>{
 expect(rows.map(row=>row.siteId).sort()).toEqual(sites.map(site=>site.id).sort());
 for(const row of rows){const site=sites.find(site=>site.id===row.siteId)!;expect([row.lat,row.lon]).toEqual([site.lat,site.lon]);expect(row).not.toHaveProperty('points');}
});
it('uses reviewed identities across locale records, without names or proximity matching',()=>{
 const center=representativeCenter({contentId:'126508'})!;
 expect(center.siteId).toBe('gyeongbokgung');
 for(const id of ['1','21']) expect(withRepresentativeCoordinates({id,latitude:37.5,longitude:126.9})).toMatchObject({latitude:center.lat,longitude:center.lon});
 expect(withNationalCoordinates({siteId:'gyeongbokgung',lat:37.5,lon:126.9})).toMatchObject({lat:center.lat,lon:center.lon});
 const unrelated={id:'unknown',latitude:37.5,longitude:126.9};expect(withRepresentativeCoordinates(unrelated)).toBe(unrelated);
 const provider={id:'1',lat:37.5,lon:126.9};expect(withNationalCoordinates(provider)).toBe(provider);
});
it('never rewrites device fixes, custom stops or coordinate-less imported stops',()=>{
 const gps={latitude:37.5,longitude:126.9};expect(withRepresentativeCoordinates(gps)).toBe(gps);
 const values=[{id:null,name:'Custom',lang:'ko',latitude:37.5,longitude:126.9},{id:'1',name:'Coordinate-less',lang:'ko',latitude:null,longitude:null}];
 expect(validateTrip(values)).toEqual(values);
});
