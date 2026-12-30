import {TripPlanner} from '../TripPlanner';
import TravelRecordControl from '../travel-records/TravelRecordControl';
import {useState} from 'react';
import AttractionEvents from '../AttractionEvents';
import {fetchAttractionNearby} from '../../../api/placeApi';
import {representativeCenter,siteAttractionId} from '../../../lib/placeCenters';
import {todayKst} from '../../../seo/eventSchedule';
import { lazy, Suspense } from 'react';
import PlaceAmenities from '../PlaceAmenities';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Link, useSearchParams } from 'react-router-dom';
import { PHOTO_LICENSES } from '../photoRights';
import { TravelLanguages } from './TravelLanguages';
import { languagePath, type TravelLang } from './paths';
import NationalParking from './NationalParking';
import { prefix } from './catalogue';
import { loadNational, NationalLoadError, nationalShard, nationalKey, validCoordinates, nationalImage, plainNational, type NationalIndex, type NationalInfo, type NationalLang } from './national';
const TravelMap = lazy(() => import('./TravelMap'));
export default function NationalDetail({lang,id}: {lang: NationalLang; id: string}) {
  const ja = lang === 'ja'; const [params] = useSearchParams();
  const client = useQueryClient();
  const shard = nationalShard(id);
  const cached = client.getQueryData<NationalIndex>(nationalKey(lang));
  const catalogue = useQuery({queryKey:['travel-national-shard',lang,shard ?? id],placeholderData:cached,queryFn:async ({signal}) => {
    if (!shard) return {asOf:'',items:[]};
    try { return await loadNational<NationalIndex>(lang,`places/${shard}`,signal); }
    catch(error) {
      if (!(error instanceof NationalLoadError) || error.status !== 404) throw error;
      return loadNational<NationalIndex>(lang,'index',signal);
    }
  },staleTime:3600000,retry:1});
  const place = catalogue.data?.items.find(item => item.id === id);
  const [eventsFor,setEventsFor]=useState('');
  const linkedId=place?.siteId?siteAttractionId(place.siteId):undefined;
  const nearby=useQuery({queryKey:['attraction-nearby',linkedId],queryFn:()=>fetchAttractionNearby(linkedId!),enabled:eventsFor===id&&!!linkedId,staleTime:10*60_000,retry:false});
  const detail = useQuery({queryKey:['travel-national-detail',lang,id],queryFn:({signal}) => loadNational<NationalInfo>(lang,`details/${encodeURIComponent(id)}`,signal),enabled:!!place?.detail,retry:1});
  const info = detail.data; const image = nationalImage(info?.image ?? place?.image);
  const facts = [[ja ? '利用時間' : '开放时间',info?.hours],[ja ? '休業日' : '休息日',info?.closed],[ja ? '料金' : '费用',info?.fee],[ja ? '駐車場' : '停车场',info?.parking],[ja ? '駐車料金' : '停车费用',info?.parkingFee],[ja ? '対象年齢' : '适合年龄',info?.age],[ja ? '所要時間' : '游览时长',info?.duration],[ja ? 'お問い合わせ' : '咨询方式',info?.phone ?? place?.phone]].map(([label,value])=>[label,plainNational(value)]).filter(([,value])=>!!value);
  const overrides: Partial<Record<TravelLang,string>> = {};
  if(place?.siteId) for(const target of ['ko','en'] as const) overrides[target]=languagePath(`${prefix(lang)}/attractions/${place.siteId}`,target);
  if(place?.otherId) overrides[ja ? 'zh-CN' : 'ja']=`${ja ? '/zh-cn' : '/ja'}/attractions/kto-${place.otherId}`;
  return <article className="travel-national-detail"><div className="travel-detail-nav"><TravelLanguages lang={lang} overrides={overrides}/><TripPlanner lang={lang}/></div><Link to={`${prefix(lang)}${params.size ? `?${params}` : ''}`}>← {ja ? '検索に戻る' : '返回搜索'}</Link>
    {catalogue.isPending && <p role="status">{ja ? '読み込み中…' : '加载中…'}</p>}
    {catalogue.isError && <p role="alert">{ja ? '観光情報を読み込めませんでした。' : '无法加载旅游信息。'} <button onClick={() => void catalogue.refetch()}>{ja ? '再試行' : '重试'}</button></p>}
    {catalogue.data && !place && <h2>{ja ? 'スポットが見つかりません' : '未找到景点'}</h2>}
    {place && <><h1>{plainNational(place.title)}</h1><p>{place.address || (ja ? '住所の情報はありません。' : '暂无地址信息。')}</p>{(validCoordinates(place) || place.siteId) && <div className="travel-detail-actions">
      {validCoordinates(place) && <a target="_blank" rel="noopener noreferrer" href={`https://www.google.com/maps/search/?api=1&query=${place.lat},${place.lon}`}>{ja ? '地図・経路' : '地图与路线'} ↗</a>}
      {place.siteId && <Link to={`${prefix(lang)}/attractions/${place.siteId}?${params}`}>{ja ? '3Dガイドを開く' : '打开3D导览'}</Link>}
    </div>}
    <TravelRecordControl key={`record:${place.id}`} identity={{siteId:place.siteId}} label={place.title} lang={lang} />
    {place.siteId && <p className="attraction-center-note">{ja ? '地図・経路はスポットの代表位置です。入口や駐車場は別途ご確認ください。' : '地图与路线以景点代表位置为准，请另行确认入口与停车场。'}</p>}
    {detail.isFetching && <p role="status">{ja ? '詳細を読み込み中…' : '正在加载详细信息…'}</p>}
    {detail.isError && <p role="alert">{ja ? '詳細を読み込めませんでした。' : '无法加载详细信息。'} <button onClick={() => void detail.refetch()}>{ja ? '再試行' : '重试'}</button></p>}
    {facts.length > 0 && <dl className="travel-visit-info">{facts.map(([label,value]) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>}
    {plainNational(info?.experience) && <details className="travel-parking"><summary>{ja ? '体験プログラムを見る' : '查看体验项目'}</summary><p className="travel-overview">{plainNational(info?.experience)}</p></details>}
    {validCoordinates(place) && <Suspense fallback={null}><TravelMap key={`map-${place.id}`} lang={lang} title={plainNational(place.title) ?? place.title ?? ''} lat={place.lat!} lon={place.lon!} /></Suspense>}
    <AttractionEvents key={`events:${place.id}`} lang={lang} region={place.siteId?representativeCenter({siteId:place.siteId})?.region:place.region} events={nearby.data?.events} center={linkedId&&validCoordinates(place)?{lat:place.lat!,lon:place.lon!}:null} selfId={linkedId} today={todayKst()} loading={nearby.isPending} error={nearby.isError} onOpen={()=>setEventsFor(id)} onRetry={()=>void nearby.refetch()} />
    <PlaceAmenities key={`amenities-${place.id}`} lang={lang} lat={place.lat} lon={place.lon} />
    <NationalParking key={`parking-${place.id}`} lang={lang} lat={place.lat} lon={place.lon} />
    {plainNational(info?.overview) && <section><h3>{ja ? 'スポット紹介' : '景点介绍'}</h3><p className="travel-overview">{plainNational(info?.overview)}</p></section>}
    {image && <figure key={image}><img onError={event => { event.currentTarget.closest('figure')?.setAttribute('hidden', ''); }} src={image} alt={place.title} loading="lazy" referrerPolicy="no-referrer" /><figcaption>{ja ? '写真：韓国観光公社' : '图片：韩国旅游发展局'} · <a href={PHOTO_LICENSES.Type1.url} target="_blank" rel="noopener noreferrer">KOGL Type 1</a></figcaption></figure>}
    <p className="travel-provenance">{ja ? '出典：韓国観光公社' : '来源：韩国旅游发展局'} · {info?.modified ?? catalogue.data?.asOf}<br />{ja ? '営業時間や料金は変更される場合があります。訪問前に最新の公式案内をご確認ください。' : '开放时间及费用可能变更，出发前请确认最新官方信息。'}</p>
    <a href={ja ? 'https://japanese.visitkorea.or.kr/' : 'https://chinese.visitkorea.or.kr/'} target="_blank" rel="noopener noreferrer">{ja ? '韓国観光公社の公式サイト' : '韩国旅游发展局官网'} ↗</a></>}
  </article>;
}

export function NationalOfficialLink({lang, siteId}: {lang: NationalLang; siteId: string}) {
  const ja = lang === 'ja';
  const [params] = useSearchParams();
  const catalogue = useQuery({queryKey:nationalKey(lang),queryFn:({signal}) => loadNational<NationalIndex>(lang,'index',signal),staleTime:3600000,retry:1});
  const place = catalogue.data?.items.find(item => item.siteId === siteId);
  return place ? <Link to={`${prefix(lang)}/attractions/kto-${place.id}?${params}`}>{ja ? '公式の観光情報' : '官方旅游信息'}</Link> : null;
}
