import {invalidateObservations} from './recordLifecycle';
import {publicDistanceKm,representativeCenter,siteAttractionId,type PlaceIdentity} from '../../../lib/placeCenters';
export const TRAVEL_RECORD_KEY='place.nearbyTravel.v1';
export const RECORD_RETENTION_MS=7*86400000;
export const RECORD_LIMIT=200;
export interface TravelRecord {placeId:string;label:string;latitude:number;longitude:number;observedAt:number}
export interface ObservationFix {latitude:number;longitude:number;accuracy:number;timestamp:number}
export const kstDay=(timestamp:number)=>new Date(timestamp+9*3600000).toISOString().slice(0,10);
export function pruneRecords(value:unknown,now=Date.now()):TravelRecord[]{
 if(!Array.isArray(value))return [];
 const records=new Map<string,TravelRecord>();
 for(const raw of value.slice(0,RECORD_LIMIT*2)){
  if(!raw||typeof raw!=='object')continue;
  const row=raw as Record<string,unknown>;
  if(typeof row.placeId!=='string'||typeof row.label!=='string'||!row.label.trim()||row.label.length>300||typeof row.observedAt!=='number'||!Number.isFinite(row.observedAt)||row.observedAt>now||now-row.observedAt>=RECORD_RETENTION_MS)continue;
  const center=representativeCenter({id:row.placeId});
  if(!center)continue;
  const placeId=siteAttractionId(center.siteId);if(!placeId)continue;
  const key=`${placeId}/${kstDay(row.observedAt)}`;
  // Public coordinates are reconstructed from reviewed identities, never trusted from storage.
  const record={placeId,label:row.label.replace(/[\u0000-\u001f\u007f]/g,' ').trim(),latitude:center.lat,longitude:center.lon,observedAt:row.observedAt};
  if(!records.has(key)||records.get(key)!.observedAt>record.observedAt)records.set(key,record);
 }
 return [...records.values()].sort((a,b)=>a.observedAt-b.observedAt).slice(-RECORD_LIMIT);
}
/** Transient fix in, public site record out. No raw device coordinate survives. */
export function candidateRecord(identity:PlaceIdentity,label:string,fix:ObservationFix,checkpoints:readonly (readonly number[])[],now=Date.now()):TravelRecord|null{
 const center=representativeCenter(identity),age=now-fix.timestamp;
 if(!center||!label.trim()||label.length>300||![fix.latitude,fix.longitude,fix.accuracy,fix.timestamp].every(Number.isFinite)||Math.abs(fix.latitude)>90||Math.abs(fix.longitude)>180||fix.accuracy<0||fix.accuracy>35||age<0||age>30000)return null;
 const points=[[center.lat,center.lon],...checkpoints];
 const near=points.some(([lat,lon])=>Number.isFinite(lat)&&Number.isFinite(lon)&&publicDistanceKm({lat:fix.latitude,lon:fix.longitude},{lat,lon})*1000+fix.accuracy<=100);
 const placeId=siteAttractionId(center.siteId);if(!near||!placeId)return null;
 return {placeId,label:label.replace(/[\u0000-\u001f\u007f]/g,' ').trim(),latitude:center.lat,longitude:center.lon,observedAt:fix.timestamp};
}
export function readTravelRecords(now=Date.now()):{records:TravelRecord[];error:boolean}{
 try{
  const raw=localStorage.getItem(TRAVEL_RECORD_KEY);if(!raw)return {records:[],error:false};
  const records=pruneRecords(JSON.parse(raw),now);
  if(JSON.stringify(records)!==raw)localStorage.setItem(TRAVEL_RECORD_KEY,JSON.stringify(records));
  return {records,error:false};
 }catch{return {records:[],error:true};}
}
export function writeTravelRecords(records:TravelRecord[],now=Date.now()):boolean{
 try{localStorage.setItem(TRAVEL_RECORD_KEY,JSON.stringify(pruneRecords(records,now)));window.dispatchEvent(new Event('nearby-travel-records-changed'));return true;}catch{return false;}
}
export function appendTravelRecord(record:TravelRecord,now=Date.now()):boolean{
 const current=readTravelRecords(now);if(current.error)return false;
 return writeTravelRecords([...current.records,record],now);
}
export function clearTravelRecords():boolean{
 invalidateObservations();
 try{localStorage.removeItem(TRAVEL_RECORD_KEY);window.dispatchEvent(new Event('nearby-travel-records-changed'));return true;}catch{return false;}
}

export function deleteTravelRecord(placeId:string,observedAt:number):boolean{
 invalidateObservations();const current=readTravelRecords();if(current.error)return false;
 return writeTravelRecords(current.records.filter(record=>record.placeId!==placeId||record.observedAt!==observedAt));
}
