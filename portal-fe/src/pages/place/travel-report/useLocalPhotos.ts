import {useEffect,useRef,useState} from 'react';
import {disposePhoto,downsamplePhoto,PHOTO_COUNT_LIMIT,type LocalPhoto} from './localPhoto';
/** Photo state is ephemeral; async decodes cannot resurrect a closed/deleted report. */
export function useLocalPhotos(){
 const [photos,setPhotos]=useState<Record<string,LocalPhoto>>({}),[captions,setCaptions]=useState<Record<string,string>>({});
 const current=useRef(photos),generation=useRef(0),requests=useRef(new Map<string,number>());current.current=photos;
 const clear=()=>{generation.current++;requests.current.clear();Object.values(current.current).forEach(disposePhoto);current.current={};setPhotos({});setCaptions({});};
 useEffect(()=>()=>{generation.current++;requests.current.clear();Object.values(current.current).forEach(disposePhoto);},[]);
 const attach=async(key:string,file:File)=>{
  if(!current.current[key]&&Object.keys(current.current).length>=PHOTO_COUNT_LIMIT)throw Error('Photo count limit');
  const token=generation.current,request=(requests.current.get(key)??0)+1;requests.current.set(key,request);
  const photo=await downsamplePhoto(file);
  if(token!==generation.current||requests.current.get(key)!==request){disposePhoto(photo);return;}
  if(!current.current[key]&&Object.keys(current.current).length>=PHOTO_COUNT_LIMIT){disposePhoto(photo);throw Error('Photo count limit');}
  disposePhoto(current.current[key]);current.current={...current.current,[key]:photo};setPhotos(current.current);
 };
 const remove=(key:string)=>{requests.current.set(key,(requests.current.get(key)??0)+1);disposePhoto(current.current[key]);const next={...current.current};delete next[key];current.current=next;setPhotos(next);};
 const prune=(keys:Set<string>)=>{
  for(const key of requests.current.keys())if(!keys.has(key))requests.current.set(key,(requests.current.get(key)??0)+1);
  const next:Record<string,LocalPhoto>={};for(const [key,photo] of Object.entries(current.current)){if(keys.has(key))next[key]=photo;else disposePhoto(photo);}current.current=next;setPhotos(next);
  setCaptions(current=>Object.fromEntries(Object.entries(current).filter(([key])=>keys.has(key))));
 };
 return {photos,captions,attach,remove,clear,prune,caption:(key:string,value:string)=>setCaptions(current=>({...current,[key]:value.slice(0,160)}))};
}
