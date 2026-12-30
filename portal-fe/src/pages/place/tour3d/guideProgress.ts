import {useEffect,useState} from 'react';
import type {Site} from './types';
const eventName='tour-guide-progress';
export function useGuideProgress(site:Site) {
 const key=`tour-guide-visited:${site.id}`;
 const read=():string[]=>{try{const value:unknown=JSON.parse(localStorage.getItem(key)??'[]');return Array.isArray(value)?value.filter((id):id is string=>typeof id==='string'&&site.points.some(p=>p.id===id)):[];}catch{return [];}};
 const [state,setState]=useState(()=>({key,ids:read()}));
 useEffect(()=>{
  const update=()=>setState({key,ids:read()});update();
  window.addEventListener(eventName,update);window.addEventListener('storage',update);
  return()=>{window.removeEventListener(eventName,update);window.removeEventListener('storage',update);};
  // Only the current site's reviewed points may enter progress.
  // eslint-disable-next-line react-hooks/exhaustive-deps
 },[key,site.points]);
 const visited=state.key===key?state.ids:[];
 const toggleVisited=(id:string)=>{
  if(!site.points.some(point=>point.id===id))return;
  const ids=visited.includes(id)?visited.filter(point=>point!==id):[...visited,id];
  setState({key,ids});
  try{localStorage.setItem(key,JSON.stringify(ids));window.dispatchEvent(new Event(eventName));}catch{/* Keep manual progress for this session if storage is blocked. */}
 };
 return {visited,toggleVisited};
}
