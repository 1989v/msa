import {expect,it} from 'vitest';
import {reportEntries,reportMap,reportMapLinks,reportSummaryText,type ReportEntry} from '../reportModel';
import {candidateRecord} from '../../travel-records/records';
const now=Date.now();
const row=(key:string,lat:number|null=37.5):ReportEntry=>({key,placeKey:key,placeId:key,label:key,lang:'ko',timestamp:now,latitude:lat,longitude:lat===null?null:127});
it('merges only explicitly supplied stamps by reviewed site and KST day, preserving source times',()=>{
 const record=candidateRecord({id:'1'},'Palace',{latitude:37.5796,longitude:126.977,accuracy:10,timestamp:now},[])!;
 expect(reportEntries([record])).toHaveLength(1);
 const entries=reportEntries([record],[{id:'1',name:'Manual',lang:'ko',visitedAt:new Date(now-1000).toISOString()}]);expect(entries).toHaveLength(1);expect(entries[0]).toMatchObject({observedAt:now,stampedAt:now-1000});expect(reportSummaryText(entries,'ko')).toBe('1일 · 1곳 · 서울');
});
it('breaks both local and external public routes at unknown locations and groups repeated pins',()=>{
 const entries=[row('1'),row('missing',null),row('1')];expect(reportMap(entries).lines).toHaveLength(0);expect(reportMap(entries).pins[0].numbers).toEqual([1,3]);
 const links=reportMapLinks(entries);expect(links).toHaveLength(2);expect(links.every(link=>link.includes('/maps/search/'))).toBe(true);expect(links.join()).not.toContain(String(now));
});
it('does not infer a location for an unknown manual stamp',()=>{expect(reportEntries([],[{id:'unreviewed',name:'Custom',lang:'en',visitedAt:new Date(now).toISOString()}])[0]).toMatchObject({latitude:null,longitude:null});});
