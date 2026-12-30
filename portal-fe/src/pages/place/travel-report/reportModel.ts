import {representativeCenter,siteAttractionId} from '../../../lib/placeCenters';
import {projectVisitRoute} from '../PlaceVisitExtrasData';
import {kstDay,type TravelRecord} from '../travel-records/records';
import {observationKst,publicMapLinks} from '../travel-records/exportRecords';
import {recordCopy} from '../travel-records/copy';
import {regionLabel} from '../tour3d/regionLabel';
import type {VisitStamp} from '../visitPassportStore';
import type {TravelLang} from '../travel/paths';
export interface ReportEntry {key:string;placeKey:string;placeId:string;label:string;lang:'ko'|'en';timestamp:number;observedAt?:number;stampedAt?:number;latitude:number|null;longitude:number|null;region?:string}
export function reportEntries(records:TravelRecord[],stamps:VisitStamp[]=[]):ReportEntry[]{
 const merged=new Map<string,ReportEntry>();
 for(const record of records){const center=representativeCenter({id:record.placeId});if(!center)continue;const id=siteAttractionId(center.siteId)!;const key=`${id}/${kstDay(record.observedAt)}`;merged.set(key,{key,placeKey:id,placeId:id,label:record.label,lang:'ko',timestamp:record.observedAt,observedAt:record.observedAt,latitude:center.lat,longitude:center.lon,region:center.region});}
 for(const stamp of stamps){
  const center=representativeCenter(stamp),timestamp=Date.parse(stamp.visitedAt);if(!Number.isFinite(timestamp))continue;
  const id=center?siteAttractionId(center.siteId)!:stamp.id,placeKey=center?id:`${stamp.lang}:${id}`,key=`${placeKey}/${kstDay(timestamp)}`;
  const previous=merged.get(key);
  if(previous){merged.set(key,{...previous,stampedAt:timestamp});continue;}
  merged.set(key,{key,placeKey,placeId:id,label:stamp.name,lang:stamp.lang,timestamp,stampedAt:timestamp,latitude:center?.lat??null,longitude:center?.lon??null,region:center?.region});
 }
 return [...merged.values()].sort((a,b)=>a.timestamp-b.timestamp||a.key.localeCompare(b.key));
}
export const reportSignature=(entries:ReportEntry[])=>entries.map(entry=>`${entry.key}:${entry.observedAt??''}:${entry.stampedAt??''}:${entry.label}`).join('|');
export function reportDays(entries:ReportEntry[]){return [...new Set(entries.map(entry=>kstDay(entry.timestamp)))].map(day=>({day,entries:entries.filter(entry=>kstDay(entry.timestamp)===day)}));}
export function reportSummary(entries:ReportEntry[]){return {days:reportDays(entries).length,places:new Set(entries.map(entry=>entry.placeKey)).size,regions:new Set(entries.flatMap(entry=>entry.region?[entry.region]:[])).size};}
export function reportSummaryText(entries:ReportEntry[],lang:TravelLang){
 const summary=reportSummary(entries),regionCodes=[...new Set(entries.flatMap(entry=>entry.region?[entry.region]:[]))];
 const region=regionCodes.length===1?regionLabel(regionCodes[0],lang):summary.regions?lang==='ko'?`${summary.regions}개 시·도`:lang==='en'?`${summary.regions} regions`:lang==='ja'?`${summary.regions}地域`:`${summary.regions}个地区`:'';
 const counts=lang==='ko'?`${summary.days}일 · ${summary.places}곳`:lang==='en'?`${summary.days} ${summary.days===1?'day':'days'} · ${summary.places} ${summary.places===1?'place':'places'}`:lang==='ja'?`${summary.days}日 · ${summary.places}か所`:`${summary.days}天 · ${summary.places}处`;
 return `${counts}${region?` · ${region}`:''}`;
}
export function reportMap(entries:ReportEntry[]){
 const known=entries.flatMap((entry,index)=>entry.latitude!=null&&entry.longitude!=null?[{entry,index,point:[entry.latitude,entry.longitude] as [number,number]}]:[]);
 const projected=known.length===1?[[150,80]]:projectVisitRoute(known.map(item=>item.point));
 const plotted=new Map(known.map((item,index)=>[item.index,{x:projected[index][0],y:projected[index][1]}]));
 const groups=new Map<string,{x:number;y:number;numbers:number[];labels:string[]}>();
 for(const item of known){const point=plotted.get(item.index)!,key=item.point.join('/'),group=groups.get(key)??{...point,numbers:[],labels:[]};group.numbers.push(item.index+1);group.labels.push(item.entry.label);groups.set(key,group);}
 const lines=entries.flatMap((_entry,index)=>{const a=plotted.get(index-1),b=plotted.get(index);return a&&b&&Math.hypot(a.x-b.x,a.y-b.y)>0.1?[{a,b}]:[];});
 return {pins:[...groups.values()],lines};
}
export function reportMapLinks(entries:ReportEntry[]){
 const links:string[]=[];let run:TravelRecord[]=[];
 const flush=()=>{links.push(...publicMapLinks(run));run=[];};
 for(const entry of entries){if(entry.latitude==null||entry.longitude==null){flush();continue;}run.push({placeId:entry.placeId,label:entry.label,latitude:entry.latitude,longitude:entry.longitude,observedAt:entry.timestamp});}
 flush();return links;
}
const safe=(value:string)=>value.replace(/[\u0000-\u001f\u007f]/g,' ').replace(/[\\`*_{}\[\]()<>#!|]/g,'\\$&');
export function reportMarkdown(entries:ReportEntry[],lang:TravelLang,words:{title:string;note:string;observation:string;stamp:string;mapNote:string},captions:Record<string,string>={}){
 return [`# ${words.title}`,'',words.note,'',...reportDays(entries).flatMap(({day,entries:rows})=>[`## ${day}`,'',...rows.map(entry=>`${entries.indexOf(entry)+1}. ${safe(entry.label)}${entry.region?` · ${regionLabel(entry.region,lang)}`:''}\n${entry.observedAt?`   - ${words.observation}: ${observationKst(entry.observedAt)}\n`:''}${entry.stampedAt?`   - ${words.stamp}: ${observationKst(entry.stampedAt)}\n`:''}${captions[entry.key]?`   - ${safe(captions[entry.key])}\n`:''}`)]),'',words.mapNote,'',...reportMapLinks(entries).map((url,index)=>`- [Google Maps ${index+1}](${url})`),'',recordCopy[lang].google,'',recordCopy[lang].exportNote,''].join('\n');
}
