import {useState} from 'react';
import picks from './seasonPicks.json';
import type {TravelLang} from './travel/paths';
import './SeasonDiscovery.css';
export type SeasonTopic='spring'|'summer'|'autumn'|'winter'|'indoor'|'night'|'scenic'|'budget';
const topics:SeasonTopic[]=['spring','summer','autumn','winter','indoor','night','scenic','budget'];
const copy={
 ko:{short:'계절·상황별',title:'계절·상황으로 둘러보기',spring:'봄',summer:'여름',autumn:'가을',winter:'겨울',indoor:'비 오는 날·실내',night:'야경 후보',scenic:'경관',budget:'비용 아끼기',note:'추천은 시·도만 반영합니다. 입력한 검색어와 방문 조건은 바꾸지 않으며, 이 추천에 적용되지 않습니다.',fallback:'한국어 안내',broaden:'다른 지역 추천도 보기',empty:'선택한 시·도에 준비된 추천이 없습니다. 다른 지역 추천도 볼 수 있습니다.',caveat:'계절별 여행 후보입니다. 개화·적설·야간 개장·혼잡을 보장하지 않습니다. 운영·요금·유료 특별전과 출입 조건은 방문 전에 확인하세요.',free:'입장 무료 조건 켜기',freeOff:'입장 무료 조건 끄기'},
 en:{short:'Season & occasion',fallback:'Korean information',title:'Explore by season or occasion',spring:'Spring',summer:'Summer',autumn:'Autumn',winter:'Winter',indoor:'Rainy day · indoors',night:'Night-view candidates',scenic:'Scenery',budget:'Budget ideas',note:'Suggestions follow the selected province only. Your search text and visitor filters stay unchanged and do not apply to these suggestions.',broaden:'Include other regions',empty:'No prepared suggestions in this province. You can include other regions.',caveat:'Seasonal ideas do not confirm blooms, snow, night opening or crowd levels. Check operations, fees, special exhibitions and access before visiting.',free:'Enable free-admission filter',freeOff:'Disable free-admission filter'},
 ja:{short:'季節・シーン',fallback:'韓国語の案内',title:'季節・シーンで探す',spring:'春',summer:'夏',autumn:'秋',winter:'冬',indoor:'雨の日・屋内',night:'夜景の候補',scenic:'景観',budget:'費用を抑える',note:'おすすめは選択中の広域地域のみを反映します。検索語や訪問条件は変更せず、このおすすめには適用しません。',broaden:'ほかの地域も見る',empty:'選択中の地域におすすめがありません。ほかの地域も表示できます。',caveat:'季節の旅行候補です。開花・積雪・夜間開放・混雑状況を保証しません。営業時間、料金、有料特別展、立ち入り条件は訪問前にご確認ください。',free:'無料入場の条件を使う',freeOff:'無料入場の条件を解除'},
 'zh-CN':{short:'季节与场景',fallback:'韩语信息',title:'按季节与场景探索',spring:'春季',summer:'夏季',autumn:'秋季',winter:'冬季',indoor:'雨天与室内',night:'夜景候选',scenic:'景观',budget:'节省开支',note:'推荐仅参考所选广域地区。不会更改搜索词或到访条件，这些条件不适用于推荐。',broaden:'也查看其他地区',empty:'所选地区暂无已整理推荐，可查看其他地区。',caveat:'这些是季节旅行候选，不代表花期、积雪、夜间开放或人流实况。出发前请确认运营、费用、收费特展及进入条件。',free:'启用免费入场条件',freeOff:'关闭免费入场条件'},
};
export function seasonalPicks(topic:SeasonTopic,region:string,broad=false){
 const normalized=region==='42'?'51':region==='45'?'52':region;
 return picks.filter(pick=>pick.topics.includes(topic)&&(!normalized||broad||(normalized==='12'?pick.region==='29'||pick.region==='46':pick.region===normalized)));
}
export function seasonPickPath(pick:typeof picks[number],lang:TravelLang){
 if(lang==='ko'||(lang==='en'&&!pick.enId))return `/attractions/${pick.koId}`;
 return lang==='en'?`/en/attractions/${pick.enId}`:`/${lang==='ja'?'ja':'zh-cn'}/attractions/${pick.siteId}`;
}
export default function SeasonDiscovery({lang,region='',free=false,onFree,onBeforeNavigate}:{lang:TravelLang;region?:string;free?:boolean;onFree?:()=>void;onBeforeNavigate?:()=>void}){
 const [topic,setTopic]=useState<SeasonTopic>('spring');const [broad,setBroad]=useState(false);const t=copy[lang];
 const rows=seasonalPicks(topic,region,broad);
 return <details className="place-hub-disclosure season-discovery"><summary aria-label={t.title}>{t.short}</summary><div className="place-hub-disclosure-content">
  <div className="season-topics" role="group" aria-label={t.title}>{topics.map(value=><button type="button" key={value} className="place-chip" aria-pressed={topic===value} onClick={()=>setTopic(value)}>{t[value]}</button>)}</div>
  <p className="season-discovery-note">{t.note}</p>
  {region&&<label className="season-broaden"><input type="checkbox" checked={broad} onChange={event=>setBroad(event.target.checked)}/>{t.broaden}</label>}
  {!rows.length&&<p>{t.empty}</p>}
  <ul>{rows.map(pick=><li key={pick.siteId}><a onClick={onBeforeNavigate} href={seasonPickPath(pick,lang)}>{pick.titles[lang]}{lang==='en'&&!pick.enId?` (${t.fallback})`:''}</a><p>{pick.reasons[lang]}</p></li>)}</ul>
  {topic==='budget'&&onFree&&<button type="button" className="place-chip" aria-pressed={free} onClick={onFree}>{free?t.freeOff:t.free}</button>}
  <p className="season-discovery-note">{t.caveat}</p>
 </div></details>;
}
