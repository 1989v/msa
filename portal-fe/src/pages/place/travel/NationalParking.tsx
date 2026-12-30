import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { nearestParking, parkingShardKeys, validVisitCoordinate, type ParkingRow } from '../PlaceVisitExtrasData';
import type { NationalLang } from './national';
async function local<T>(file:string,signal:AbortSignal):Promise<T> { const response = await fetch(`/place-visit/${file}.json`,{signal}); if (!response.ok) throw new Error('Parking unavailable'); return response.json(); }
export default function NationalParking({lang,lat,lon}:{lang:NationalLang;lat?:number;lon?:number}) {
  const ja = lang === 'ja'; const [open,setOpen] = useState(false);
  const parking = useQuery({queryKey:['travel-parking',lat,lon],enabled:open && validVisitCoordinate(lat,lon),staleTime:Infinity,retry:false,queryFn:async({signal})=>{
    const manifest = await local<{parkingShards:string[]}>('manifest',signal);
    const keys = parkingShardKeys(lat!,lon!).filter(key=>manifest.parkingShards.includes(key));
    return nearestParking((await Promise.all(keys.map(key=>local<ParkingRow[]>(`parking/${key}`,signal)))).flat(),lat!,lon!);
  }});
  if (!validVisitCoordinate(lat,lon)) return null;
  return <details className="travel-parking" onToggle={event=>setOpen(event.currentTarget.open)}><summary>{ja ? '近くの公共駐車場' : '附近公共停车场'}</summary>{open && <>
    <p>{ja ? '直線距離1km以内、最大2か所。名称と住所は韓国語です。入口・進入路・空き状況は未確認です。' : '直线距离1公里内，最多2处。名称和地址为韩语，入口、行车路线及空位情况未确认。'}</p>
    {parking.isPending && <p role="status">{ja ? '駐車場を読み込み中…' : '正在加载停车场…'}</p>}
    {parking.isError && <p role="alert">{ja ? '駐車場情報を読み込めませんでした。' : '无法加载停车场信息。'} <button onClick={()=>void parking.refetch()}>{ja ? '再試行' : '重试'}</button></p>}
    {parking.data?.length === 0 && <p>{ja ? '1km以内の公共駐車場データはありません。' : '暂无1公里内的公共停车场记录。'}</p>}
    {!!parking.data?.length && <ul>{parking.data.map(({p,distance})=><li key={p[0]}><strong lang="ko">{p[3]}</strong> · {Math.round(distance)}m {ja ? '直線距離' : '直线距离'}<p lang="ko">{p[4] || p[5]}</p><p>{ja ? '料金（韓国語原文）' : '费用（韩语原文）'}: <span lang="ko">{p[6] || (ja ? '情報なし' : '暂无信息')}</span>{p[7] && p[8] && ` · ${p[7]}${ja ? '分' : '分钟'} / ₩${p[8]}`}{p[9] && p[10] && ` · +${p[9]}${ja ? '分' : '分钟'} / ₩${p[10]}`}</p><small>{ja ? '資料基準日' : '数据日期'}: {p[18] || '—'} · <span lang="ko">{p[19]}</span></small></li>)}</ul>}
    <a href="https://www.data.go.kr/data/15012896/standard.do" target="_blank" rel="noopener noreferrer">{ja ? '全国駐車場情報標準データ' : '全国停车场信息标准数据'} ↗</a>
  </>}</details>;
}
