import {useEffect,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import type {TravelLang} from '../travel/paths';
import {recordCopy} from './copy';
import {clearTravelRecords,deleteTravelRecord,readTravelRecords} from './records';
import {observationKst} from './exportRecords';
import {setRecordingEnabled,useRecordSession} from './recordSession';
import {useTravelRecords} from './useTravelRecords';
import {readVisits,VISIT_KEY,type VisitResult} from '../visitPassportStore';
import {reportCopy} from '../travel-report/reportCopy';
import {reportDays,reportEntries,reportMapLinks,reportSignature,type ReportEntry} from '../travel-report/reportModel';
import {downloadReportMarkdown,downloadReportPng,PNG_ENTRY_LIMIT} from '../travel-report/exportReport';
import {useLocalPhotos} from '../travel-report/useLocalPhotos';
import TravelReportPage from '../travel-report/TravelReportPage';
import './travelRecords.css';
import '../travel-report/travelReport.css';
export default function TravelRecordReview({lang,embedded=false}:{lang:TravelLang;embedded?:boolean}){
 const t=recordCopy[lang],r=reportCopy[lang],enabled=useRecordSession();
 const [open,setOpen]=useState(embedded),[actionError,setActionError]=useState(false),[excluded,setExcluded]=useState<Set<string>>(new Set()),[includeStamps,setIncludeStamps]=useState(false);
 const [visits,setVisits]=useState<VisitResult>({entries:[]}),[mapLinks,setMapLinks]=useState<string[]>([]),[preview,setPreview]=useState(false),[notice,setNotice]=useState(''),[busy,setBusy]=useState(false);
 const {records,error:readError,reload:load}=useTravelRecords(open),photos=useLocalPhotos();
 const printRoot=useRef<HTMLDivElement>(null),version=useRef(0);
 const loadVisits=()=>setVisits(readVisits());
 useEffect(()=>{
  if(!open)return;loadVisits();const storage=(event:StorageEvent)=>{if(event.key===null||event.key===VISIT_KEY)loadVisits();};
  window.addEventListener('place-visits-changed',loadVisits);window.addEventListener('storage',storage);return()=>{window.removeEventListener('place-visits-changed',loadVisits);window.removeEventListener('storage',storage);};
 },[open]);
 const entries=reportEntries(records,includeStamps?visits.entries:[]),selected=entries.filter(entry=>!excluded.has(entry.key)),signature=reportSignature(selected);
 useEffect(()=>{version.current++;setMapLinks([]);setPreview(false);if(open)photos.prune(new Set(selected.map(entry=>entry.key)));else photos.clear();setBusy(false);},[signature,open]); // eslint-disable-line react-hooks/exhaustive-deps
 useEffect(()=>()=>{version.current++;},[]);
 const error=actionError||readError||(includeStamps&&!!visits.error);
 const closePreview=()=>{version.current++;setPreview(false);setBusy(false);};
 const freshSelection=():ReportEntry[]|null=>{
  const freshRecords=readTravelRecords(),freshVisits=includeStamps?readVisits():{entries:[]};
  const fresh=reportEntries(freshRecords.records,freshVisits.entries).filter(entry=>!excluded.has(entry.key));
  if(freshRecords.error||freshVisits.error||reportSignature(fresh)!==signature){version.current++;setNotice(r.changed);load();loadVisits();setPreview(false);photos.prune(new Set(fresh.map(entry=>entry.key)));return null;}
  return fresh;
 };
 const toggle=(keys:string[])=>setExcluded(current=>{const next=new Set(current),all=keys.every(key=>!current.has(key));keys.forEach(key=>all?next.add(key):next.delete(key));return next;});
 const print=async()=>{
  if(!freshSelection())return;const token=version.current;setBusy(true);
  try{await Promise.all([...printRoot.current?.querySelectorAll('img')??[]].map(image=>image.decode?.().catch(()=>{})));if(token===version.current&&freshSelection())window.print();}finally{if(token===version.current)setBusy(false);}
 };
 const png=async()=>{
  const fresh=freshSelection();if(!fresh)return;const token=version.current;setBusy(true);
  try{await downloadReportPng(fresh,lang,photos.photos,photos.captions,()=>token===version.current&&!!freshSelection());}catch{if(token===version.current)setNotice(r.exportError);}finally{if(token===version.current)setBusy(false);}
 };
 const checkbox=(keys:string[],label:string)=>{const count=keys.filter(key=>!excluded.has(key)).length;return <label><input type="checkbox" checked={keys.length>0&&count===keys.length} ref={node=>{if(node)node.indeterminate=count>0&&count<keys.length;}} onChange={()=>toggle(keys)} disabled={!keys.length}/>{label}</label>;};
 const content=<>
  {enabled&&<button type="button" onClick={()=>setRecordingEnabled(false)}>{t.stop}</button>}
  {notice&&<p role="status">{notice}</p>}{error&&<p role="alert">{t.storage}</p>}
  {preview?<>
   <div className="travel-report-controls"><button type="button" onClick={closePreview}>{r.close}</button><button type="button" disabled={busy} onClick={()=>void print()}>{r.print}</button><button type="button" disabled={busy||selected.length>PNG_ENTRY_LIMIT} onClick={()=>void png()}>{r.png}</button></div>
   {selected.length>PNG_ENTRY_LIMIT&&<p>{r.pngLimit}</p>}
   <TravelReportPage entries={selected} lang={lang} photos={photos.photos} captions={photos.captions}/>
   {createPortal(<div ref={printRoot} className="travel-report-print"><TravelReportPage entries={selected} lang={lang} photos={photos.photos} captions={photos.captions}/></div>,document.body)}
  </>:<>
   <p>{t.local}</p><p>{t.candidate}</p><p>{t.retention}</p>
   <label><input type="checkbox" checked={includeStamps} onChange={event=>setIncludeStamps(event.target.checked)}/>{r.manual}</label>{includeStamps&&<p>{r.manualHelp}</p>}
   {!error&&!entries.length&&<p>{t.empty}</p>}
   <fieldset><legend>{t.select}</legend>{checkbox(entries.map(entry=>entry.key),r.all)}
    <div className="travel-record-days">{reportDays(entries).map(({day,entries:rows})=><fieldset className="travel-record-day" key={day}><legend>{day} KST</legend>{checkbox(rows.map(entry=>entry.key),`${r.day} · ${day}`)}<ol>{rows.map(entry=><li key={entry.key}>
     <label><input type="checkbox" checked={!excluded.has(entry.key)} onChange={()=>toggle([entry.key])}/><span>{entries.indexOf(entry)+1}. {entry.label}{entry.observedAt&&<small>{r.observation} · {observationKst(entry.observedAt)}</small>}{entry.stampedAt&&<small>{r.stamp} · {observationKst(entry.stampedAt)}</small>}</span></label>
     {entry.observedAt&&<button type="button" onClick={()=>{if(!deleteTravelRecord(entry.placeId,entry.observedAt!))setActionError(true);else load();}} aria-label={`${entry.label} · ${t.remove}`}>{t.remove}</button>}
     {!excluded.has(entry.key)&&<details className="travel-record-photo-editor"><summary>{r.photo} · {entry.label}</summary><label>{r.photo}<input type="file" accept="image/jpeg,image/png,image/webp" onChange={event=>{const file=event.currentTarget.files?.[0];event.currentTarget.value='';if(file){const token=version.current;void photos.attach(entry.key,file).catch(()=>{if(token===version.current)setNotice(r.photoError);});}}}/></label>{photos.photos[entry.key]&&<><img src={photos.photos[entry.key].url} alt={entry.label}/><button type="button" onClick={()=>photos.remove(entry.key)}>{r.removePhoto}</button></>}<label>{r.caption}<input type="text" maxLength={160} value={photos.captions[entry.key]??''} onChange={event=>photos.caption(entry.key,event.target.value)}/></label></details>}
    </li>)}</ol></fieldset>)}</div>
   </fieldset>
   <p>{r.photoNote}</p>
   <div className="travel-record-actions"><button type="button" disabled={!selected.length} onClick={()=>{if(freshSelection()){setNotice('');setPreview(true);}}}>{r.preview} ({selected.length})</button><button type="button" disabled={!selected.length} onClick={()=>{const fresh=freshSelection();if(fresh)setMapLinks(reportMapLinks(fresh));}}>{t.maps}</button><button type="button" disabled={!selected.length} onClick={()=>{const fresh=freshSelection();if(fresh)downloadReportMarkdown(fresh,lang,photos.captions);}}>{t.export} ({selected.length})</button><button type="button" onClick={()=>{if(!clearTravelRecords())setActionError(true);else{setExcluded(new Set());load();}}}>{t.clear}</button></div>
   {mapLinks.length>0&&<label className="travel-record-map-text">{t.mapText}<textarea readOnly rows={Math.min(6,mapLinks.length+1)} value={mapLinks.join('\n')} onFocus={event=>event.currentTarget.select()}/></label>}
   <p>{t.google}</p><p>{t.exportNote}</p>
  </>}
 </>;
 return embedded?<section className="travel-record-review" aria-label={t.title}>{content}</section>:<details className="travel-record-review" onToggle={event=>setOpen(event.currentTarget.open)}><summary>{t.title} · {enabled?t.on:t.off}</summary>{open&&content}</details>;
}
