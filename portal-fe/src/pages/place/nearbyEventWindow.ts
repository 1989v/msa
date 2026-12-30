import type {NearbyPlace} from '../../api/placeApi';
import {effectivePeriod,eventRange,rangeContains} from '../../seo/eventSchedule';
import {publicDistanceKm} from '../../lib/placeCenters';
export type EventWindow='today'|'weekend'|'month';
const regions=new Set(['11','26','27','28','29','30','31','36','41','43','44','46','47','48','50','51','52']);
export const eventRegion=(region?:string)=>region&&regions.has(region)?region:undefined;
export function regionalEventsHref(region?:string,period:EventWindow='today'){
 const query=new URLSearchParams({period});if(region&&regions.has(region))query.set('region',region);
 return `https://rank.1989v.com/events?${query}`;
}
export function nearbyScheduledEvents(events:NearbyPlace[],center:{lat:number;lon:number}|null,today:string,window:EventWindow,selfId?:string){
 if(!center)return [];
 const range=eventRange(window==='today'?'ONGOING':window==='weekend'?'WEEKEND':'THIS_MONTH',today);
 const validDate=(value:string)=>{const date=new Date(`${value}T00:00:00Z`);return /^\d{4}-\d{2}-\d{2}$/.test(value)&&Number.isFinite(date.getTime())&&date.toISOString().slice(0,10)===value;};
 return events.flatMap(event=>{
  if(event.id===selfId||!Number.isFinite(event.latitude)||!Number.isFinite(event.longitude)||event.latitude<32||event.latitude>39.5||event.longitude<124||event.longitude>132)return [];
  const period=effectivePeriod(event.eventStart,event.eventEnd);
  if(!period||![period.start,period.end].every(validDate)||!rangeContains(range,period))return [];
  const distance=publicDistanceKm(center,{lat:event.latitude,lon:event.longitude});
  return distance<=20?[{event,distance,period}]:[];
 }).sort((a,b)=>a.distance-b.distance).slice(0,5);
}
