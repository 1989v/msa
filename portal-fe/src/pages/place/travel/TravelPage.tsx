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
import { prefix, searchSites, siteTitle } from './catalogue';
import './travel.css';
import BroaderSearch from './BroaderSearch';
const TourViewer = lazy(() => import('../tour3d/TourViewer'));
export default function TravelPage({ lang }: { lang: 'ja' | 'zh-CN' }) {
  const ja = lang === 'ja';
  const { id, code } = useParams();
  const location = useLocation();
  const [params, setParams] = useSearchParams();
  const q = params.get('q') ?? '';
  const region = code ?? params.get('region') ?? '';
  const site = id ? sites.find(site => [site.id, site.attractionId, site.alternateId].includes(id)) : undefined;
  const [viewer, setViewer] = useState(false);
  const base = prefix(lang);
  const title = site ? siteTitle(site, lang) : ja ? '韓国の観光スポット' : '韩国旅游景点';
  const hubMeta = placeHubMeta(lang);
  useSeo({ title: !id && !code ? hubMeta.title : `${title} | K-Travel`, description: hubMeta.description, image: hubMeta.image, lang, canonical: `https://place.1989v.com${base}${site ? `/attractions/${site.id}` : code ? `/regions/${code}` : ''}`, noindex: !!q || !!region || !!id || /\/place(?:\/|$)/.test(location.pathname), alternates: !id && !region && !q ? placeHreflangAlternates('') : [] });
  const results = searchSites(q, region);
  return <main className="travel-page" lang={lang}><TravelLanguages lang={lang} /><header><Link to={base}>{ja ? '韓国旅行' : '韩国旅行'}</Link><h1>{id && !site ? (ja ? 'スポットが見つかりません' : '未找到景点') : title}</h1><p>{ja ? '行きたい場所を見つけて、自分のペースで韓国を旅しよう。' : '寻找心仪的目的地，按自己的节奏游览韩国。'}</p></header>

    {site ? <article className="travel-detail"><p>{regionLabel(site.sidoCode, lang)} · <span lang="ko">{site.title}</span></p><p lang="en">{site.titleEn}</p><p>{ja ? '3Dガイドで建物や周辺の位置を確認できます。営業時間・料金は訪問前に公式案内をご確認ください。' : '通过3D导览了解建筑及周边位置。开放时间和费用请在出发前查询官方信息。'}</p><button onClick={() => setViewer(true)}>{ja ? '3Dガイドを開く' : '打开3D导览'}</button><a href={`https://www.google.com/maps/search/?api=1&query=${site.lat},${site.lon}`} target="_blank" rel="noopener noreferrer">{ja ? '地図・経路' : '地图与路线'}</a>{site.alternateId && <Link lang="en" to={`/en/attractions/${site.alternateId}`}>{ja ? '詳しい観光情報（英語）' : '详细旅游信息（英语）'}</Link>}<Link to={`${base}/regions/${site.sidoCode}`}>{ja ? 'この地域のスポット' : '查看本地区景点'}</Link><Link to={base}>{ja ? '検索に戻る' : '返回搜索'}</Link></article> : !id ? <>
    <form className="travel-search" onSubmit={event => {event.preventDefault(); const data = new FormData(event.currentTarget); const next = new URLSearchParams(); const value = String(data.get('q') ?? '').trim(); if (value) next.set('q', value); if (region) next.set('region', region); setParams(next);}}><label htmlFor="travel-query">{ja ? 'スポット名' : '景点名称'}</label><input id="travel-query" name="q" type="search" defaultValue={q} key={q} placeholder={ja ? '景福宮・海雲台' : '景福宫、海云台'} /><button type="submit">{ja ? '検索' : '搜索'}</button><label htmlFor="travel-region">{ja ? '地域' : '地区'}</label><select id="travel-region" value={region} onChange={event => { window.location.assign(`${base}${event.target.value ? `/regions/${event.target.value}` : ''}${q ? `?q=${encodeURIComponent(q)}` : ''}`); }}><option value="">{ja ? 'すべての地域' : '所有地区'}</option>{[...new Set(sites.map(site => site.sidoCode))].map(code => <option value={code} key={code}>{regionLabel(code, lang)}</option>)}</select></form>
    <p role="status">{ja ? `${results.length}件のスポット` : `${results.length}个景点`}</p>{!results.length && <p>{ja ? '別の名前や地域で検索してください。英語の観光カタログでも探せます。' : '请尝试其他名称或地区，也可在英语旅游目录中查找。'}</p>}<div className="travel-results">{results.map(site => <article key={site.id}><p>{regionLabel(site.sidoCode, lang)}</p><h2><Link to={`${base}/attractions/${site.id}`}>{siteTitle(site, lang)}</Link></h2><p lang="ko">{site.title}</p><p lang="en">{site.titleEn}</p><Link to={`${base}/attractions/${site.id}`}>{ja ? '詳細・3Dガイド' : '详情与3D导览'} →</Link></article>)}</div>
    <aside><h2>{ja ? 'もっと多くの旅行先を探す' : '查找更多旅行目的地'}</h2><p>{ja ? 'ここでは主要105スポットを日本語で案内しています。より広い観光カタログは英語で検索できます。検索語を英語で入力してください。' : '这里提供105个主要景点的中文名称。更多旅游地点可在英语目录中查询，请用英语输入关键词。'}</p><BroaderSearch ja={ja} /></aside></> : <Link to={base}>{ja ? '検索に戻る' : '返回搜索'}</Link>}
    <aside><VisitPassport lang={lang} place={site?.attractionId ? { id: site.attractionId, name: siteTitle(site, lang), lang: 'ko', alternateId: site.alternateId } : undefined} /><TripPlanner lang={lang} itinerary={site ? [{id: site.attractionId ?? null, name: site.title, latitude: site.lat, longitude: site.lon, lang: 'ko'}] : undefined} />{site && <><p>{ja ? 'おすすめコースの説明は英語です。旅程は日本語で共有できます。' : '推荐路线介绍为英语，行程可用中文分享。'}</p><CuratedCourses placeId={site.alternateId ?? site.attractionId} /></>}</aside>
    {viewer && site && <Suspense fallback={<p role="status">{ja ? '読み込み中…' : '加载中…'}</p>}><TourViewer site={site} lang={lang} onClose={() => setViewer(false)} /></Suspense>}
  </main>;
}
