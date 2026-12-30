import {useCallback,useEffect,useState} from 'react';
import {readTravelRecords,RECORD_RETENTION_MS,TRAVEL_RECORD_KEY} from './records';
/** Read-only subscriptions while a review is open; never starts location or renews consent. */
export function useTravelRecords(active:boolean){
 const [state,setState]=useState<ReturnType<typeof readTravelRecords>>({records:[],error:false});
 const reload=useCallback(()=>setState(readTravelRecords()),[]);
 useEffect(()=>{
  if(!active)return;
  const storage=(event:StorageEvent)=>{if(event.key===null||event.key===TRAVEL_RECORD_KEY)reload();};
  const visible=()=>{if(document.visibilityState==='visible')reload();};
  reload();window.addEventListener('nearby-travel-records-changed',reload);window.addEventListener('storage',storage);document.addEventListener('visibilitychange',visible);
  return()=>{window.removeEventListener('nearby-travel-records-changed',reload);window.removeEventListener('storage',storage);document.removeEventListener('visibilitychange',visible);};
 },[active,reload]);
 useEffect(()=>{
  if(!active||!state.records.length)return;
  const until=Math.min(...state.records.map(record=>record.observedAt+RECORD_RETENTION_MS))-Date.now();
  const timer=setTimeout(reload,Math.max(0,until)+1);return()=>clearTimeout(timer);
 },[active,state.records,reload]);
 return {...state,reload};
}
