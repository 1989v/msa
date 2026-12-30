import type {Attraction} from '../../../api/placeApi';
import type {GuideLang} from './regionLabel';
import {overviewText} from '../placeView';
const copy={ko:['방문 전에 확인','이용시간·입장 안내','쉬는 날','요금','주차','안내 원문입니다. 예약과 입장 조건은 방문 전에 제공기관에서 확인하세요.'],en:['Before you visit','Hours and admission','Closed dates','Fees','Parking','Source information. Confirm reservations and entry conditions with the provider before visiting.'],ja:['訪問前に確認','利用時間・入場案内','休業日','料金','駐車場','提供元の原文です。予約と入場条件は訪問前に提供機関でご確認ください。'],'zh-CN':['到访前确认','开放时间与入场说明','休息日','费用','停车','以下为资料原文。出发前请向提供机构确认预约及入场条件。']};
export default function GuideVisitTips({attraction,lang}:{attraction?:Attraction;lang:GuideLang}){
 const t=copy[lang];
 const rows=[attraction?.useTime,attraction?.restDate,attraction?.useFee,attraction?.parking].map((value,index)=>({label:t[index+1],value:overviewText(value??'')})).filter(row=>row.value);
 if(!rows.length)return null;
 return <details className="tour3d-visit-tips"><summary>{t[0]}</summary><p>{t[5]}</p><dl>{rows.map(row=><div key={row.label}><dt>{row.label}</dt><dd>{row.value}</dd></div>)}</dl></details>;
}
