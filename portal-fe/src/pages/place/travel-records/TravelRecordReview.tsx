import {useEffect,useState} from 'react';
import type {TravelLang} from '../travel/paths';
import {recordCopy} from './copy';
import {clearTravelRecords,deleteTravelRecord,readTravelRecords,type TravelRecord} from './records';
import {downloadTravelRecords,observationKst,publicMapLinks} from './exportRecords';
import {setRecordingEnabled,useRecordSession} from './recordSession';
import './travelRecords.css';
export default function TravelRecordReview({lang}:{lang:TravelLang}){
 const t=recordCopy[lang],enabled=useRecordSession();
 const [mapLinks,setMapLinks]=useState<string[]>([]);
 const [open,setOpen]=useState(false),[records,setRecords]=useState<TravelRecord[]>([]),[error,setError]=useState(false),[excluded,setExcluded]=useState<Set<string>>(new Set());
 const key=(record:TravelRecord)=>`${record.placeId}/${record.observedAt}`;
 const load=()=>{const state=readTravelRecords();setRecords(state.records);setError(state.error);};
 useEffect(()=>{if(!open)return;load();window.addEventListener('nearby-travel-records-changed',load);return()=>window.removeEventListener('nearby-travel-records-changed',load);},[open]);
 const selected=records.filter(record=>!excluded.has(key(record)));
 const selectionKey=selected.map(key).join('|');
 useEffect(()=>setMapLinks([]),[selectionKey,open]);
 return <details className="travel-record-review" onToggle={event=>setOpen(event.currentTarget.open)}><summary>{t.title} · {enabled?t.on:t.off}</summary>{open&&<>
  <p>{t.local}</p><p>{t.candidate}</p><p>{t.retention}</p>
  {enabled&&<button type="button" onClick={()=>setRecordingEnabled(false)}>{t.stop}</button>}
  {error&&<p role="alert">{t.storage}</p>}{!error&&!records.length&&<p>{t.empty}</p>}
  <fieldset><legend>{t.select}</legend><ul>{records.map(record=><li key={key(record)}><label><input type="checkbox" checked={!excluded.has(key(record))} onChange={()=>setExcluded(current=>{const next=new Set(current);if(next.has(key(record)))next.delete(key(record));else next.add(key(record));return next;})}/><span>{record.label}<small>{observationKst(record.observedAt)}</small></span></label><button type="button" onClick={()=>{if(!deleteTravelRecord(record.placeId,record.observedAt))setError(true);else load();}} aria-label={`${record.label} · ${t.remove}`}>{t.remove}</button></li>)}</ul></fieldset>
  <div className="travel-record-actions"><button type="button" disabled={!selected.length} onClick={()=>setMapLinks(publicMapLinks(selected))}>{t.maps}</button><button type="button" disabled={!selected.length} onClick={()=>downloadTravelRecords(selected,lang)}>{t.export} ({selected.length})</button><button type="button" onClick={()=>{if(!clearTravelRecords())setError(true);else{setExcluded(new Set());load();}}}>{t.clear}</button></div>
  {mapLinks.length>0&&<label className="travel-record-map-text">{t.mapText}<textarea readOnly rows={Math.min(6,mapLinks.length+1)} value={mapLinks.join('\n')} onFocus={event=>event.currentTarget.select()} /></label>}
  <p>{t.google}</p><p>{t.exportNote}</p>
 </>}</details>;
}
