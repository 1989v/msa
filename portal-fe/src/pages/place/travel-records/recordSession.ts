import {useSyncExternalStore} from 'react';
import {invalidateObservations} from './recordLifecycle';
export const RECORD_OPT_IN_KEY='place.travelRecord.optInUntil';
export const RECORD_OPT_IN_MS=4*3600000;
function restoredExpiry(){
 try{const expiry=Number(sessionStorage.getItem(RECORD_OPT_IN_KEY));if(Number.isFinite(expiry)&&expiry>Date.now()&&expiry-Date.now()<=RECORD_OPT_IN_MS)return expiry;sessionStorage.removeItem(RECORD_OPT_IN_KEY);}catch{/* Memory-only consent if session storage is unavailable. */}
 return 0;
}
let expires=restoredExpiry();
let timer:ReturnType<typeof setTimeout>|undefined;
const listeners=new Set<()=>void>();
export const recordingEnabled=()=>expires>Date.now();
export function setRecordingEnabled(value:boolean){
 clearTimeout(timer);invalidateObservations();expires=value?Date.now()+RECORD_OPT_IN_MS:0;
 try{if(value)sessionStorage.setItem(RECORD_OPT_IN_KEY,String(expires));else sessionStorage.removeItem(RECORD_OPT_IN_KEY);}catch{/* Never persist consent outside this tab. */}
 if(value)timer=setTimeout(()=>setRecordingEnabled(false),RECORD_OPT_IN_MS);
 listeners.forEach(listener=>listener());
}
if(expires)timer=setTimeout(()=>setRecordingEnabled(false),Math.max(0,expires-Date.now()));
const subscribe=(listener:()=>void)=>{listeners.add(listener);return()=>{listeners.delete(listener);};};
/** Only an expiring consent timestamp is kept in tab-scoped storage. */
export const useRecordSession=()=>useSyncExternalStore(subscribe,recordingEnabled,()=>false);
