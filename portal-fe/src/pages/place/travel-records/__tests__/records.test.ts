import checkpoints from '../../../../data/placeRecordCheckpoints.json';
import sites from '../../tour3d/sites.json';
import {afterEach,expect,it} from 'vitest';
import {candidateRecord,pruneRecords,kstDay,RECORD_RETENTION_MS,TRAVEL_RECORD_KEY,readTravelRecords,type TravelRecord} from '../records';
import {publicMapLinks,travelRecordsMarkdown} from '../exportRecords';
import centers from '../../../../data/placeCenters.json';
const now=Date.parse('2026-12-30T12:00:00Z');
const fix={latitude:37.5797,longitude:126.9771,accuracy:10,timestamp:now};
const record=()=>candidateRecord({id:'1'},'경복궁',fix,[],now)!;
afterEach(()=>localStorage.clear());
it('accepts only accurate fresh nearby fixes and persists reviewed public coordinates',()=>{
 const row=record();expect(row).toMatchObject({placeId:'1',latitude:37.5796,longitude:126.977,observedAt:now});
 expect(Object.keys(row).sort()).toEqual(['label','latitude','longitude','observedAt','placeId']);
 for(const extra of [{accuracy:36},{accuracy:-1},{timestamp:now-30001},{timestamp:now+1},{latitude:38},{longitude:NaN}])expect(candidateRecord({id:'1'},'Palace',{...fix,...extra},[],now)).toBeNull();
 expect(candidateRecord({id:'999999'},'Unknown',fix,[],now)).toBeNull();
 expect(candidateRecord({id:'1'},'Palace',{...fix,latitude:37.5803,longitude:126.977,accuracy:35},[],now)).toBeNull();
});
it('allows a verified point near the visitor while storing the public site center',()=>{
 const point={latitude:37.5759259,longitude:126.976816,accuracy:10,timestamp:now};
 expect(candidateRecord({id:'1'},'Palace',point,[],now)).toBeNull();
 expect(candidateRecord({id:'1'},'Palace',point,[[point.latitude,point.longitude]],now)).toMatchObject({latitude:37.5796,longitude:126.977});
});
it('deduplicates locale records by canonical place and KST day and expires after seven days',()=>{
 const first=record(),second={...first,observedAt:now+1000,label:'English name'};
 expect(pruneRecords([first,second],now+1000)).toEqual([first]);
 expect(kstDay(Date.parse('2026-12-30T15:00:00Z'))).toBe('2026-12-31');
 expect(pruneRecords([first],now+RECORD_RETENTION_MS)).toEqual([]);
 const next={...first,observedAt:now+86400000};expect(pruneRecords([first,next],next.observedAt)).toHaveLength(2);
});
it('cleans stale/tampered storage on read and never retains raw fixes or arbitrary fields',()=>{
 localStorage.setItem(TRAVEL_RECORD_KEY,JSON.stringify([{...record(),latitude:fix.latitude,longitude:fix.longitude,rawFix:fix,token:'private'}, {...record(),observedAt:Date.now()-RECORD_RETENTION_MS-1}]));
 const result=readTravelRecords(now);expect(result.error).toBe(false);expect(result.records).toEqual([record()]);
 const stored=localStorage.getItem(TRAVEL_RECORD_KEY)!;expect(stored).not.toContain('rawFix');expect(stored).not.toContain('private');expect(stored).not.toContain(String(fix.latitude));
});
it('splits maps into overlapping segments with at most three intermediate public places',()=>{
 const records:TravelRecord[]=centers.slice(0,12).map((center,index)=>({placeId:center.ids[0],label:`Place ${index}`,latitude:0,longitude:0,observedAt:now+index}));
 const links=publicMapLinks(records);expect(links).toHaveLength(3);expect(links[0]).toContain('%7C');
 for(const text of links){const url=new URL(text);expect(url.origin).toBe('https://www.google.com');expect(url.pathname).toBe('/maps/dir/');expect((url.searchParams.get('waypoints')??'').split('|').filter(Boolean).length).toBeLessThanOrEqual(3);expect([...url.searchParams.keys()].sort()).toEqual(['api','destination','origin','waypoints'].filter(key=>url.searchParams.has(key)).sort());expect(text).not.toContain(String(now));}
 for(let i=1;i<links.length;i++)expect(new URL(links[i]).searchParams.get('origin')).toBe(new URL(links[i-1]).searchParams.get('destination'));
 expect(new URL(publicMapLinks([record()])[0]).pathname).toBe('/maps/search/');
 expect(publicMapLinks([{...record(),placeId:'unknown'}])).toEqual([]);
});
it('exports chronological UTF-8 text with KST times, selected public map links and no raw fix',()=>{
 const first=record(),later={...first,placeId:'4666',label:'서울숲 <script>',observedAt:now+60000};
 const text=travelRecordsMarkdown([later,first],'ko');expect(text.indexOf('경복궁')).toBeLessThan(text.indexOf('서울숲'));expect(text).toContain('— 서울 — 2026-12-30 21:00 KST');expect(text).not.toContain('<script>');expect(text).not.toContain(String(fix.latitude));expect(text).toContain('자동 삭제');
});

it('derives lightweight checkpoints solely from existing verified point coordinates',()=>{
 for(const row of checkpoints){const site=sites.find(site=>site.id===row.siteId)!;expect(row.points).toEqual(site.points.map(point=>[point.lat,point.lon]));}
});
