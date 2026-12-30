import {useState} from 'react';
import type {NearbyPlace} from '../../api/placeApi';
import type {TravelLang} from './travel/paths';
import {TripPlanner} from './TripPlanner';
import {nearbyScheduledEvents,regionalEventsHref,eventRegion,type EventWindow} from './nearbyEventWindow';
import './AttractionEvents.css';
const copy={
 ko:{title:'행사 함께 보기',today:'오늘',weekend:'이번 주말',month:'이번 달',period:'행사 기간',regional:'이 지역 행사 전체',national:'전국 행사 전체',source:'행사 목록과 상세는 한국어입니다.',nearby:'주변 행사 보기',loading:'주변 행사를 불러오는 중…',error:'주변 행사를 불러오지 못했습니다.',retry:'다시 불러오기',empty:'선택한 기간에 확인된 주변 행사가 없습니다.',note:'이 장소 대표 위치에서 직선거리 20km 안의 행사입니다. 실제 이동 거리와 운영 여부는 별도로 확인하세요.',reverse:'이 행사 주변 관광지 둘러보기'},
 en:{title:'Events for your trip',today:'Today',weekend:'This weekend',month:'This month',period:'Event period',regional:'All events in this region',national:'Events across Korea',source:'The regional event service is in Korean.',nearby:'Show nearby events',loading:'Loading nearby events…',error:'Could not load nearby events.',retry:'Retry',empty:'No confirmed nearby events for this period.',note:'Events within 20 km straight line from this site location. Check travel routes and current operations separately.',reverse:'Explore attractions near this event'},
 ja:{title:'旅行とあわせて楽しむイベント',today:'今日',weekend:'今週末',month:'今月',period:'イベント期間',regional:'この地域のイベント一覧',national:'全国のイベント一覧',source:'地域のイベントサービスと詳細は韓国語です。',nearby:'周辺のイベントを見る',loading:'周辺イベントを読み込み中…',error:'周辺イベントを読み込めませんでした。',retry:'再試行',empty:'選択した期間の周辺イベントは確認できません。',note:'代表位置から直線距離20km以内のイベントです。移動経路と運営状況は別途ご確認ください。',reverse:'このイベント周辺の観光地を見る'},
 'zh-CN':{title:'旅途中的活动',today:'今天',weekend:'本周末',month:'本月',period:'活动期间',regional:'本地区全部活动',national:'韩国全国活动',source:'地区活动服务及详情为韩语。',nearby:'查看附近活动',loading:'正在加载附近活动…',error:'无法加载附近活动。',retry:'重试',empty:'所选期间暂无已确认的附近活动。',note:'活动位于代表位置直线距离20公里以内，请另行确认交通路线及运营情况。',reverse:'探索此活动附近的景点'},
};
export default function AttractionEvents({lang,region,events,center,today,selfId,loading=false,error=false,onOpen,onRetry,nearbySection}:{lang:TravelLang;region?:string;events?:NearbyPlace[];center:{lat:number;lon:number}|null;today:string;selfId?:string;loading?:boolean;error?:boolean;onOpen?:()=>void;onRetry?:()=>void;nearbySection?:string}){
 const t=copy[lang];const [period,setPeriod]=useState<EventWindow>('today');const [open,setOpen]=useState(false);
 const rows=nearbyScheduledEvents(events??[],center,today,period,selfId);
 return <section className="attraction-events" aria-label={t.title}>
  <div className="attraction-events-heading"><h2>{t.title}</h2><label>{t.period}<select value={period} onChange={event=>setPeriod(event.target.value as EventWindow)}>{(['today','weekend','month'] as const).map(value=><option key={value} value={value}>{t[value]}</option>)}</select></label></div>
  <a href={regionalEventsHref(region,period)}>{eventRegion(region)?t.regional:t.national} ↗</a><small>{t.source}</small>
  {nearbySection&&<a href={`#${nearbySection}`}>{t.reverse}</a>}
  {center&&<details onToggle={event=>{setOpen(event.currentTarget.open);if(event.currentTarget.open)onOpen?.();}}><summary>{t.nearby}</summary>{open&&<>
   <p>{t.note}</p>{loading&&<p role="status">{t.loading}</p>}{error&&<p role="alert">{t.error}{onRetry&&<button type="button" onClick={onRetry}>{t.retry}</button>}</p>}
   {!loading&&!error&&!rows.length&&<p>{t.empty}</p>}
   <ul>{rows.map(({event,distance,period:dates})=><li key={event.id}><a href={`${event.lang==='en'?'/en':''}/attractions/${event.id}`}>{event.title}</a><span>{dates.start}{dates.start!==dates.end?` – ${dates.end}`:''} · {distance.toFixed(1)} km</span><TripPlanner singlePlace lang={lang} itinerary={[{id:event.id,name:event.title,lang:event.lang==='en'?'en':'ko',latitude:event.latitude,longitude:event.longitude}]} /></li>)}</ul>
  </>}</details>}
 </section>;
}
