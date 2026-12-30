import { useEffect, useState } from 'react';
import { nearestParking, parkingShardKeys, type ParkingRow } from '../PlaceVisitExtrasData';
import { nearestAmenities, type Amenity } from '../PlaceAmenitiesData';
import type { PreviewPlace } from './previewProjection';
type Kind = 'parking' | 'toilet';
type Facility = PreviewPlace & { id: string; kind: Kind; distance: number };
/** Public snapshots only; no map SDK activation. Switching attractions clears toggles. */
export function usePreviewFacilities(anchor?: PreviewPlace) {
 const anchorKey = `${anchor?.latitude}/${anchor?.longitude}`;
 const [choice,setChoice]=useState({anchorKey,parking:false,toilet:false});
 const enabled=choice.anchorKey===anchorKey?choice:{parking:false,toilet:false};
 const key=`${anchorKey}/${enabled.parking}/${enabled.toilet}`;
 const [result,setResult]=useState<{key:string;rows:Facility[];loading:boolean;error:boolean}>({key:'',rows:[],loading:false,error:false});
 const lat=anchor?.latitude,lon=anchor?.longitude;
 useEffect(()=>{
  if(lat==null||lon==null||(!enabled.parking&&!enabled.toilet))return;
  const controller=new AbortController();setResult({key,rows:[],loading:true,error:false});
  const load=async<T,>(path:string):Promise<T>=>{const r=await fetch(path,{signal:controller.signal});if(!r.ok)throw Error('Unavailable');return r.json();};
  void Promise.allSettled([
   enabled.parking?(async():Promise<Facility[]>=>{const m=await load<{parkingShards:string[]}>('/place-visit/manifest.json');const keys=parkingShardKeys(lat,lon).filter(k=>m.parkingShards.includes(k));const rows=(await Promise.all(keys.map(k=>load<ParkingRow[]>(`/place-visit/parking/${k}.json`)))).flat();return nearestParking(rows,lat,lon).map(({p,distance})=>({id:`parking:${p[0]}`,title:p[3]||p[0],latitude:p[1],longitude:p[2],kind:'parking',distance}));})():Promise.resolve([] as Facility[]),
   enabled.toilet?(async():Promise<Facility[]>=>{const rows=await load<Amenity[]>('/place-osm/toilets.json');return nearestAmenities(rows,lat,lon,'toilet','').map(({row,distance})=>({id:`toilet:${row.id}`,title:row.name||'WC',latitude:row.lat,longitude:row.lon,kind:'toilet',distance}));})():Promise.resolve([] as Facility[]),
  ]).then(results=>{if(!controller.signal.aborted)setResult({key,rows:results.flatMap(r=>r.status==='fulfilled'?r.value:[]),loading:false,error:results.some(r=>r.status==='rejected')});});
  return()=>controller.abort();
 },[key,lat,lon,enabled.parking,enabled.toilet]);
 return {enabled,toggle:(kind:Kind)=>setChoice({anchorKey,parking:enabled.parking,toilet:enabled.toilet,[kind]:!enabled[kind]}),rows:result.key===key?result.rows:[],loading:result.key===key&&result.loading,error:result.key===key&&result.error};
}
