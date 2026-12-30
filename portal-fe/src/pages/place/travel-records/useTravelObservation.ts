import {observationRevision} from './recordLifecycle';
import {useEffect,useRef,useState} from 'react';
import {representativeCenter,type PlaceIdentity} from '../../../lib/placeCenters';
import {appendTravelRecord,candidateRecord} from './records';
import {recordingEnabled,setRecordingEnabled,useRecordSession} from './recordSession';
export type ObservationStatus='idle'|'checking'|'saved'|'outside'|'denied'|'unavailable'|'permission'|'storage'|'hidden';
export function useTravelObservation(identity:PlaceIdentity,label:string){
 const enabled=useRecordSession();
 const center=representativeCenter(identity),key=`${identity.id??identity.siteId??''}/${center?.siteId??''}`;
 const explicit=useRef(false),generation=useRef(0),checked=useRef({key,done:false});
 const retried=useRef(false);
 const [attempt,setAttempt]=useState(0);
 const [status,setStatus]=useState<ObservationStatus>('idle');
 const [visible,setVisible]=useState(document.visibilityState==='visible');
 useEffect(()=>{
  const change=()=>{const active=document.visibilityState==='visible';if(!active){generation.current++;explicit.current=false;setStatus('hidden');}setVisible(active);};
  const leave=()=>{generation.current++;explicit.current=false;setVisible(false);setStatus('hidden');};
  document.addEventListener('visibilitychange',change);window.addEventListener('pagehide',leave);return()=>{document.removeEventListener('visibilitychange',change);window.removeEventListener('pagehide',leave);};
 },[]);
 useEffect(()=>{
  const token=++generation.current,revision=observationRevision();
  if(checked.current.key!==key){checked.current={key,done:false};retried.current=false;}
  if(!enabled){setStatus('idle');return;}
  if(!visible||!center||checked.current.done)return;
  const mayPrompt=explicit.current;explicit.current=false;
  const current=()=>generation.current===token&&revision===observationRevision()&&recordingEnabled()&&document.visibilityState==='visible'&&!document.querySelector('dialog[open], [aria-modal="true"]');
  void (async()=>{
   if(!current())return;
   if(!navigator.geolocation){if(current())setStatus('unavailable');return;}
   if(!mayPrompt){
    if(!navigator.permissions?.query){if(current())setStatus('permission');return;}
    try{const permission=await navigator.permissions.query({name:'geolocation'});if(!current())return;if(permission.state!=='granted'){setStatus(permission.state==='denied'?'denied':'permission');return;}}catch{if(current())setStatus('permission');return;}
   }
   const points=await import('../../../data/placeRecordCheckpoints.json');if(!current())return;
   checked.current.done=true;setStatus('checking');
   navigator.geolocation.getCurrentPosition(position=>{
    if(!current())return;
    const fix={latitude:position.coords.latitude,longitude:position.coords.longitude,accuracy:position.coords.accuracy,timestamp:position.timestamp};
    const record=candidateRecord(identity,label,fix,points.default.find(site=>site.siteId===center.siteId)?.points??[]);
    if(!record){setStatus('outside');return;}
    setStatus(appendTravelRecord(record)?'saved':'storage');
   },error=>{if(current())setStatus(error.code===1?'denied':'unavailable');},{enableHighAccuracy:true,maximumAge:0,timeout:10000});
  })().catch(()=>{if(current())setStatus('unavailable');});
  return()=>{generation.current++;};
  // Identity keys bind one fresh check to each opened public attraction.
  // eslint-disable-next-line react-hooks/exhaustive-deps
 },[enabled,visible,key,attempt]);
 const canRetry=enabled&&visible&&!retried.current&&['outside','unavailable','permission','denied','hidden'].includes(status);
 const retry=()=>{if(!canRetry||!recordingEnabled()||document.visibilityState!=='visible')return;retried.current=true;explicit.current=false;checked.current={key,done:false};setAttempt(value=>value+1);};
 return {enabled,status,canRetry,retry,supported:!!center,enable:()=>{checked.current={key,done:false};explicit.current=true;setRecordingEnabled(true);},stop:()=>{explicit.current=false;generation.current++;setRecordingEnabled(false);}};
}
