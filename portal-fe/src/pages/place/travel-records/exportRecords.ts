import {regionLabel} from '../tour3d/regionLabel';
import {representativeCenter} from '../../../lib/placeCenters';
import type {TravelRecord} from './records';
import type {TravelLang} from '../travel/paths';
export function publicMapLinks(records:TravelRecord[]):string[]{
 records=records.flatMap(record=>{const center=representativeCenter({id:record.placeId});return center?[{...record,latitude:center.lat,longitude:center.lon}]:[];});
 const point=(record:TravelRecord)=>`${record.latitude},${record.longitude}`;
 if(!records.length)return [];
 if(records.length===1){const url=new URL('https://www.google.com/maps/search/');url.searchParams.set('api','1');url.searchParams.set('query',point(records[0]));return [url.href];}
 const links:string[]=[];
 for(let index=0;index<records.length-1;){
  const chunk=records.slice(index,index+5),url=new URL('https://www.google.com/maps/dir/');
  url.searchParams.set('api','1');url.searchParams.set('origin',point(chunk[0]));url.searchParams.set('destination',point(chunk[chunk.length-1]));
  if(chunk.length>2)url.searchParams.set('waypoints',chunk.slice(1,-1).map(point).join('|'));
  links.push(url.href);index+=chunk.length-1;
 }
 return links;
}
export const observationKst=(timestamp:number)=>`${new Date(timestamp+9*3600000).toISOString().slice(0,16).replace('T',' ')} KST`;
const safe=(value:string)=>value.replace(/[\u0000-\u001f\u007f]/g,' ').replace(/[\\`*_{}\[\]()<>#!|]/g,'\\$&');
const words={ko:['여행 기록','근처에서 확인한 장소 후보입니다. 실제 방문이나 체류 시간을 뜻하지 않습니다.','선택한 공개 장소의 지도 링크','Google 지도 링크를 열면 선택한 공개 장소 위치가 Google로 전달됩니다. 실제 이동 경로가 아닙니다.','이 파일은 별도 사본이며 자동 삭제되지 않습니다. 브라우저의 7일 정리 대상에 포함되지 않습니다.'],en:['Travel records','Nearby candidates observed at these times, not verified visits or stay durations.','Map links for selected public places','Opening Google Maps sends the selected public places to Google. These are not recorded travel paths.','This exported copy is separate from the browser’s seven-day cleanup.'],ja:['旅行記録','その時刻に近くで確認した場所の候補です。訪問や滞在時間を確定するものではありません。','選択した公開スポットの地図リンク','Googleマップを開くと、選択した公開スポットがGoogleに送られます。実際の移動履歴ではありません。','保存したファイルはブラウザ内の7日間の整理対象には含まれません。'],'zh-CN':['旅行记录','这些是在相应时间附近确认的候选地点，不代表已确认到访或停留时长。','所选公共景点的地图链接','打开Google地图会向Google发送所选公共景点，并非实际移动轨迹。','导出文件为独立副本，不在浏览器的7天清理范围内。']};
export function travelRecordsMarkdown(records:TravelRecord[],lang:TravelLang):string{
 const sorted=[...records].sort((a,b)=>a.observedAt-b.observedAt),t=words[lang];
 return [`# ${t[0]}`,'',t[1],'',...sorted.map((record,index)=>{const code=representativeCenter({id:record.placeId})?.region;const region=code?regionLabel(code,lang):undefined;return `${index+1}. ${safe(record.label)}${region?` — ${safe(region)}`:''} — ${observationKst(record.observedAt)}`;}),'',`## ${t[2]}`,'',...publicMapLinks(sorted).map((url,index)=>`- [Google Maps ${index+1}](${url})`),'',t[3],'',t[4],''].join('\n');
}
export function downloadTravelRecords(records:TravelRecord[],lang:TravelLang){
 const url=URL.createObjectURL(new Blob([travelRecordsMarkdown(records,lang)],{type:'text/markdown;charset=utf-8'}));
 const link=document.createElement('a');link.href=url;link.download='travel-records.md';link.click();window.setTimeout(()=>URL.revokeObjectURL(url),1000);
}
