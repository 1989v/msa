import {useEffect,useState} from 'react';
import type {RepresentativeCenter} from '../../../lib/placeCenters';
import {representativeCenter} from '../../../lib/placeCenters';
import {useTravelRecords} from '../travel-records/useTravelRecords';
import type {TravelLang} from '../travel/paths';
import {usePreviewFacilities} from '../maps/usePreviewFacilities';
import {TRIP_KEY,validateTrip,tripPresentation,type TripStop} from '../tripPlan';
import {sites} from '../tour3d/catalogue';
import {guideSequences} from '../tour3d/guideSequences';
import {localizedPointTitle} from '../tour3d/guide-locales';
import {useGuideProgress} from '../tour3d/guideProgress';
import MapPreview from '../maps/MapPreview';
import '../placeMap.css';
import {openTourPoint,LocalizedTourHost} from '../tour3d/TourEntry';
import type {Site} from '../tour3d/types';
import {onsiteCopy} from './copy';
function PointGuides({site,lang}:{site:Site;lang:TravelLang}){
 const t=onsiteCopy[lang],{visited}=useGuideProgress(site),sequence=guideSequences(site)[0]?.pointIds??site.points.map(point=>point.id),first=site.points.find(point=>point.id===sequence[0]);
 const current=new URLSearchParams(window.location.search).get('point');
 const next=site.points.find(point=>point.id===sequence.slice(Math.max(0,sequence.indexOf(current??''))+1).find(id=>!visited.includes(id)));
 const title=(point:NonNullable<typeof first>)=>localizedPointTitle(point.id,lang)??(lang==='ko'?point.title:point.titleEn??point.title);
 return <div><h4>{t.guide}</h4>{first?<><div className="place-onsite-actions"><button type="button" onClick={()=>openTourPoint(site,first.id)}>{t.first} · {title(first)}</button>{next&&<button type="button" onClick={()=>openTourPoint(site,next.id)}>{t.next} · {title(next)}</button>}</div><small>{t.guideNote}</small></>:<p>{t.noGuide}</p>}</div>;
}
export default function OnsitePanel({center,label,lang,canRetry,retry,saved,onRecords}:{center:RepresentativeCenter;label:string;lang:TravelLang;canRetry:boolean;retry:()=>void;saved:boolean;onRecords:()=>void}){
 const {records}=useTravelRecords(true);
 const hasSaved=saved&&records.some(record=>representativeCenter({id:record.placeId})?.siteId===center.siteId);
 const t=onsiteCopy[lang],facilities=usePreviewFacilities({title:label,latitude:center.lat,longitude:center.lon});
 const [stops,setStops]=useState<TripStop[]>([]),[selectedFacility,setSelectedFacility]=useState<string>();
 const chosen=facilities.rows.find(row=>row.id===selectedFacility);
 useEffect(()=>{const read=()=>{try{setStops(validateTrip(JSON.parse(localStorage.getItem(TRIP_KEY)??'[]')));}catch{setStops([]);}};read();window.addEventListener('storage',read);window.addEventListener('focus',read);window.addEventListener('place-trip-changed',read);return()=>{window.removeEventListener('storage',read);window.removeEventListener('focus',read);window.removeEventListener('place-trip-changed',read);};},[]);
 const index=stops.findIndex(stop=>stop.id&&representativeCenter({id:stop.id})?.siteId===center.siteId),next=index>=0?stops[index+1]:undefined,display=next?tripPresentation(next,lang):undefined,site=sites.find(site=>site.id===center.siteId);
 return <section className="place-onsite-panel" aria-label={t.title}>{(lang==='ja'||lang==='zh-CN')&&<LocalizedTourHost lang={lang}/>}<p>{t.intro}</p><div className="place-onsite-actions">{(['toilet','parking'] as const).map(kind=><button type="button" key={kind} aria-pressed={facilities.enabled[kind]} onClick={()=>facilities.toggle(kind)}>{t[kind]}</button>)}</div>
 {(facilities.enabled.parking||facilities.enabled.toilet)&&<><small>{t.distance}</small>{facilities.loading&&<p role="status">{t.loading}</p>}{facilities.error&&<p role="alert">{t.error}</p>}{!facilities.loading&&!facilities.error&&!facilities.rows.length&&<p>{t.empty}</p>}<ul className="place-onsite-facilities">{(['toilet','parking'] as const).flatMap(kind=>facilities.rows.filter(row=>row.kind===kind).slice(0,2).map((row,index)=><li key={row.id}><button type="button" aria-pressed={selectedFacility===row.id} onClick={()=>setSelectedFacility(row.id)}>{kind==='toilet'?`W${index+1} · ${t.toilet}`:`P${index+1} · ${row.title||t.parking}`}</button><strong>{row.distance<1000?`${Math.round(row.distance)} m`:`${(row.distance/1000).toFixed(1)} km`}</strong></li>))}</ul><small>{t.source}: {facilities.enabled.toilet&&<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap</a>}{facilities.enabled.toilet&&facilities.enabled.parking&&' · '}{facilities.enabled.parking&&<a href="/place-visit/manifest.json">{t.parking}</a>}</small>{chosen&&<div className="place-onsite-map"><MapPreview key={chosen.id} places={[{...chosen,title:chosen.kind==='toilet'?t.toilet:chosen.title,current:true}]} lang={lang} showFacilities={false}/></div>}</>}
 {site?<PointGuides site={site} lang={lang}/>:<p>{t.noGuide}</p>}
 <div><h4>{t.trip}</h4>{display?<p>{display.href?<a href={display.href}>{display.name}</a>:<>{display.name} · {t.noLink}</>}</p>:<p>{t.noTrip}</p>}</div>
 {canRetry&&<div><button type="button" onClick={retry}>{t.retry}</button><small>{t.retryNote}</small></div>}{hasSaved&&<div><p>{t.saved}</p><button type="button" onClick={onRecords}>{t.records}</button></div>}
 </section>;
}
