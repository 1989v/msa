import PlaceOpenToilets from './PlaceOpenToilets';
import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { parkingShardKeys, validVisitCoordinate } from './PlaceVisitExtrasData';
import { nearestAmenities, currentShelter, type Amenity } from './PlaceAmenitiesData';
import './PlaceAmenities.css';
const texts = {
 ko: ['주변 화장실·무더위쉼터', '2024년 서울 지하철 화장실 자료 보기', '주변 시설을 불러오는 중…', '시설 정보를 불러오지 못했습니다.', '직선거리 1km 안에 등록된 자료가 없습니다. 시설이 없다는 뜻은 아닙니다.', '개방시간', '장애인용 대변기 수', '어린이용 대변기 수', '미확인', '자료 기준일', '공식 자료', '전화 문의', '서울교통공사 1~8호선의 2024년 자료입니다. 직선거리 1km 안의 가까운 2곳이며 현재 운영 여부와 진입 경로는 미확인입니다. 방문 전에 전화로 확인하세요.', '현재 운영기간을 확인할 수 있는 여름 무더위쉼터 자료가 없습니다.', '시설명과 상세 위치는 한국어 원문입니다.'],
 en: ['Nearby toilets & heat shelters', 'View 2024 Seoul subway toilet records', 'Loading facilities…', 'Could not load facilities.', 'No records within 1 km. This does not mean there are no facilities.', 'Opening hours', 'Accessible toilet bowls', 'Children’s toilet bowls', 'Unconfirmed', 'Data as of', 'Official data', 'Call facility', '2024 Seoul Metro lines 1–8 records. Two nearest within 1 km straight line. Current operation and access routes are unverified. Call before visiting.', 'No summer heat shelter records with verified current operating dates.', 'Names and location details are in Korean.'],
 ja: ['周辺のトイレ・暑さ避難施設', '2024年ソウル地下鉄トイレ資料を見る', '施設を読み込み中…', '施設情報を読み込めませんでした。', '直線距離1km以内に資料がありません。施設がないという意味ではありません。', '開放時間', '障害者用便器数', '子ども用便器数', '未確認', '資料基準日', '公式資料', '電話で問い合わせ', 'ソウル交通公社1～8号線の2024年資料です。直線距離1km以内の近い2件です。現在の営業と経路は未確認です。訪問前に電話でご確認ください。', '現在の運営期間を確認できる夏の暑さ避難施設の資料はありません。', '名称と詳細位置は韓国語原文です。'],
 'zh-CN': ['附近公厕与避暑场所', '查看2024年首尔地铁公厕资料', '正在加载设施…', '无法加载设施信息。', '直线距离1公里内暂无资料，并不表示没有设施。', '开放时间', '无障碍坐便器数量', '儿童坐便器数量', '未确认', '数据基准日', '官方资料', '电话咨询', '首尔交通公社1至8号线2024年资料。显示直线距离1公里内最近的2处。当前运营及路线未经确认，出发前请电话确认。', '暂无可核实当前运营日期的夏季避暑场所资料。', '名称及详细位置为韩语原文。'],
};
type Lang=keyof typeof texts;
export default function PlaceAmenities({lang,lat,lon}:{lang:Lang;lat?:number|null;lon?:number|null}) {
 const t=texts[lang];const [expanded,setExpanded]=useState(false);const [open,setOpen]=useState(false);const [shelters,setShelters]=useState(false);
 const today=new Intl.DateTimeFormat("sv-SE",{timeZone:"Asia/Seoul",year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date());
 const seoul=typeof lat==='number' && typeof lon==='number' && lat>=37.42 && lat<=37.70 && lon>=126.76 && lon<=127.18;
 const summer=seoul && currentShelter({date:'2026-12-29'} as Amenity,today);
 const title=summer?t[0]:({ko:'주변 화장실',en:'Nearby toilets',ja:'周辺のトイレ','zh-CN':'附近公厕'}[lang]);
 const q=useQuery({queryKey:['place-amenities',lat,lon,shelters,today],enabled:expanded&&seoul&&(open||(shelters&&summer))&&validVisitCoordinate(lat,lon),retry:false,staleTime:Infinity,queryFn:async()=>{
  const load=async<T,>(path:string):Promise<T>=>{const r=await fetch(`/place-visit/amenities/${path}.json`);if(!r.ok)throw Error('Amenity data unavailable');return r.json();};
  const m=await load<{datasets:Record<string,{shards:string[]}>}>('manifest');const kind=shelters?'shelter':'toilet';
  const keys=parkingShardKeys(lat!,lon!).filter(k=>m.datasets[kind].shards.includes(k));
  return nearestAmenities((await Promise.all(keys.map(k=>load<Amenity[]>(`${kind}/${k}`)))).flat(),lat!,lon!,kind,today);
 }});
 if(!validVisitCoordinate(lat,lon))return null;
 return <details className="place-amenities" onToggle={e=>setExpanded(e.currentTarget.open)}><summary>{title}</summary>{expanded&&<PlaceOpenToilets lang={lang} lat={lat!} lon={lon!} />}{seoul&&<button type="button" aria-expanded={open} onClick={()=>{setShelters(false);setOpen(!open);}}>{t[1]}</button>}{seoul&&(open||(shelters&&summer))&&<><p>{shelters ? ({ko:"서울시 무더위쉼터 등록 자료(2026-12-29)입니다. 6~9월에 수집 후 1년 이내 자료만 표시합니다. 실제 운영 여부와 이용 조건은 공식 안내에서 확인하세요.",en:"Seoul heat shelter registry (2026-12-29). Listings appear June–September for up to one year after the source date. Confirm current operation and access with the official source.",ja:"ソウル市の暑さ避難施設登録資料（2026-12-29）です。6～9月に資料日から1年以内のみ表示します。運営状況と利用条件は公式案内でご確認ください。", "zh-CN":"首尔市避暑场所登记资料（2026-12-29）。仅6至9月显示资料日期一年内的记录。请向官方确认当前运营及使用条件。"}[lang]) : t[12]}</p><p>{t[14]}</p>{q.isPending&&<p role="status">{t[2]}</p>}{q.isError&&<p role="alert">{t[3]}</p>}{q.data?.length===0&&<p>{t[4]}</p>}<ul>{q.data?.map(({row:p,distance})=><li key={p.id}><strong>{p.name}</strong> · {Math.round(distance)}m<p>{p.address}</p><dl>{(shelters?[[t[5],p.hours||t[8]]]:[[t[5],p.hours||t[8]],[t[6],p.accessible??t[8]],[t[7],p.children??t[8]]]).map(([label,value])=><div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl><small>{t[9]}: {p.date}</small>{p.phone&&/^[+\d ()-]+$/.test(p.phone)&&<a href={`tel:${p.phone.replace(/[^+\d]/g,'')}`}>{t[11]} · {p.phone}</a>}</li>)}</ul><a href={`https://data.seoul.go.kr/dataList/${shelters?"OA-21065":"OA-22501"}/S/1/datasetView.do`} target="_blank" rel="noreferrer">{t[10]} · {shelters?"서울특별시 · 2026-12-29":"서울교통공사 · 2024"} · 2026-12-30</a></>}{summer&&<button type="button" aria-expanded={shelters} onClick={()=>{setOpen(false);setShelters(!shelters);}}>{({ko:"여름 무더위쉼터 자료 보기",en:"View summer heat shelter records",ja:"夏の暑さ避難施設資料を見る","zh-CN":"查看夏季避暑场所资料"}[lang])}</button>}</details>;
}
