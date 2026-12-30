import TravelRecordControl from '../travel-records/TravelRecordControl';
import VisitPassport from '../VisitPassport';
import { placeHubMeta, placeHreflangAlternates } from '../../../seo/copy.mjs';
import { lazy, Suspense, useState } from 'react';
import { Link, useLocation, useParams, useSearchParams } from 'react-router-dom';
import { sites } from '../tour3d/catalogue';
import { regionLabel } from '../tour3d/regionLabel';
import { TripPlanner } from '../TripPlanner';
import CuratedCourses from '../CuratedCourses';
import { useSeo } from '../../../seo/useSeo';
import { TravelLanguages } from './TravelLanguages';
import { prefix, siteTitle } from './catalogue';
import './travel.css';
import NationalSearch from './NationalSearch';
import NationalDetail, { NationalOfficialLink } from './NationalDetail';
const TourViewer = lazy(() => import('../tour3d/TourViewer'));
export default function TravelPage({ lang }: { lang: 'ja' | 'zh-CN' }) {
  const ja = lang === 'ja';
  const { id, code } = useParams();
  const location = useLocation();
  const [params] = useSearchParams();
  const q = params.get('q') ?? '';
  const region = code ?? params.get('region') ?? '';
  const site = id && !/^\d+$/.test(id) ? sites.find(site => [site.id, site.attractionId, site.alternateId].includes(id)) : undefined;
  const [viewer, setViewer] = useState(false);
  const base = prefix(lang);
  const title = site ? siteTitle(site, lang) : ja ? '韓国の観光スポット' : '韩国旅游景点';
  const hubMeta = placeHubMeta(lang);
  useSeo({ title: !id && !code ? hubMeta.title : `${title} | K-Travel`, description: hubMeta.description, image: hubMeta.image, lang, canonical: `https://place.1989v.com${base}${id?.startsWith('kto-') ? `/attractions/${id}` : site ? `/attractions/${site.id}` : code ? `/regions/${code}` : ''}`, noindex: !!q || !!region || !!id || /\/place(?:\/|$)/.test(location.pathname), alternates: !id && !region && !q ? placeHreflangAlternates('') : [] });
  const national = id?.startsWith('kto-') || (!!id && !site && /^\d+$/.test(id));
  return <main className="travel-page" lang={lang}>{!national && <TravelLanguages lang={lang} />}{!national && <header><Link to={base}>{ja ? '韓国旅行' : '韩国旅行'}</Link><h1>{id && !site && !national ? (ja ? 'スポットが見つかりません' : '未找到景点') : title}</h1><TripPlanner lang={lang}/><p>{ja ? '行きたい場所を見つけて、自分のペースで韓国を旅しよう。' : '寻找心仪的目的地，按自己的节奏游览韩国。'}</p></header>}

    {national ? <NationalDetail lang={lang} id={id!.replace(/^kto-/, '')} /> : site ? <article className="travel-detail"><NationalOfficialLink lang={lang} siteId={site.id} /><p>{regionLabel(site.sidoCode, lang)} · <span lang="ko">{site.title}</span></p><p lang="en">{site.titleEn}</p><p>{ja ? '3Dガイドで建物や周辺の位置を確認できます。営業時間・料金は訪問前に公式案内をご確認ください。' : '通过3D导览了解建筑及周边位置。开放时间和费用请在出发前查询官方信息。'}</p><button onClick={() => setViewer(true)}>{ja ? '3Dガイドを開く' : '打开3D导览'}</button><a href={`https://www.google.com/maps/search/?api=1&query=${site.lat},${site.lon}`} target="_blank" rel="noopener noreferrer">{ja ? '地図・経路' : '地图与路线'}</a>{site.alternateId && <Link lang="en" to={`/en/attractions/${site.alternateId}`}>{ja ? '詳しい観光情報（英語）' : '详细旅游信息（英语）'}</Link>}<Link to={`${base}/regions/${site.sidoCode}`}>{ja ? 'この地域のスポット' : '查看本地区景点'}</Link><Link to={base}>{ja ? '検索に戻る' : '返回搜索'}</Link></article> : !id ? <>
    <NationalSearch lang={lang} region={region} /></> : <Link to={base}>{ja ? '検索に戻る' : '返回搜索'}</Link>}
    {site&&<TravelRecordControl key={site.id} identity={{siteId:site.id}} label={siteTitle(site,lang)} lang={lang}/>}
    {site&&<aside><VisitPassport mode="action" lang={lang} place={site?.attractionId ? { id: site.attractionId, name: siteTitle(site, lang), lang: 'ko', alternateId: site.alternateId } : undefined} /><TripPlanner lang={lang} itinerary={site ? [{id: site.attractionId ?? null, name: site.title, latitude: site.lat, longitude: site.lon, lang: 'ko'}] : undefined} />{site && <><p>{ja ? 'おすすめコースの説明は英語です。旅程は日本語で共有できます。' : '推荐路线介绍为英语，行程可用中文分享。'}</p><CuratedCourses placeId={site.alternateId ?? site.attractionId} /></>}</aside>}
    {viewer && site && <Suspense fallback={<p role="status">{ja ? '読み込み中…' : '加载中…'}</p>}><TourViewer site={site} lang={lang} onClose={() => setViewer(false)} /></Suspense>}
  </main>;
}
