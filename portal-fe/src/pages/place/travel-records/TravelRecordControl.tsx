import type {PlaceIdentity} from '../../../lib/placeCenters';
import type {TravelLang} from '../travel/paths';
import {useTravelObservation} from './useTravelObservation';
import {recordCopy} from './copy';
import './travelRecords.css';
export default function TravelRecordControl({identity,label,lang}:{identity:PlaceIdentity;label:string;lang:TravelLang}){
 const state=useTravelObservation(identity,label),t=recordCopy[lang];
 if(!state.supported)return null;
 const status=state.status==='saved'?t.saved:state.status==='idle'?'':t[state.status];
 return <details className="travel-record-control"><summary>{t.title} · {state.enabled?t.on:t.off}</summary>
  <p>{t.disclosure}</p><p>{t.retention}</p><p>{t.exportNote}</p>
  <button type="button" onClick={state.enabled?state.stop:state.enable}>{state.enabled?t.stop:t.enable}</button>
  {status&&<p role="status">{status}</p>}
 </details>;
}
