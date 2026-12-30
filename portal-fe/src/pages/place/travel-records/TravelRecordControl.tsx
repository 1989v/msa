import {lazy,Suspense,useState} from 'react';
import {representativeCenter} from '../../../lib/placeCenters';
import {onsiteCopy} from '../onsite/copy';
import type {PlaceIdentity} from '../../../lib/placeCenters';
import type {TravelLang} from '../travel/paths';
import {useTravelObservation} from './useTravelObservation';
import {recordCopy} from './copy';
import './travelRecords.css';
const OnsitePanel=lazy(()=>import('../onsite/OnsitePanel'));
export default function TravelRecordControl({identity,label,lang}:{identity:PlaceIdentity;label:string;lang:TravelLang}){
 const state=useTravelObservation(identity,label),t=recordCopy[lang],o=onsiteCopy[lang],center=representativeCenter(identity);
 const [onsite,setOnsite]=useState(false);
 if(!state.supported)return null;
 const status=state.status==='saved'?t.saved:state.status==='idle'?'':t[state.status];
 return <div className="place-onsite"><button type="button" aria-expanded={onsite} onClick={()=>setOnsite(value=>!value)}>{onsite?o.close:o.title}</button>{onsite&&center&&<Suspense fallback={<p role="status">{o.wait}</p>}><OnsitePanel center={center} label={label} lang={lang} canRetry={state.canRetry} retry={state.retry} saved={state.status==='saved'} onRecords={()=>window.dispatchEvent(new CustomEvent('place-open-records',{detail:{lang},cancelable:true}))}/></Suspense>}<details className="travel-record-control"><summary>{t.title} · {state.enabled?t.on:t.off}</summary>
  <p>{t.disclosure}</p><p>{t.retention}</p><p>{t.exportNote}</p>
  <button type="button" onClick={state.enabled?state.stop:state.enable}>{state.enabled?t.stop:t.enable}</button>
  {status&&<p role="status">{status}</p>}
 </details></div>;
}
