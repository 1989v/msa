import './tour3d.css';
import { lazy, Suspense, useCallback, useEffect, useState } from 'react';
import type { Attraction, PlaceLang } from '../../../api/placeApi';
import { matchingSite, sites } from './catalogue';
import type { Site } from './types';
const TourViewer = lazy(() => import('./TourViewer'));
function useTour(initialSites: Site[]) {
  const [id, setId] = useState(() => new URLSearchParams(window.location.search).get('tour3d'));
  const close = useCallback(() => {
    setId(null); const url = new URL(window.location.href); url.searchParams.delete('tour3d');
    window.history.replaceState(window.history.state, '', url);
  }, []);
  useEffect(() => { const pop = () => setId(new URLSearchParams(window.location.search).get('tour3d')); window.addEventListener('popstate', pop); return () => window.removeEventListener('popstate', pop); }, []);
  const open = (site: Site) => { const url = new URL(window.location.href); if (url.searchParams.get('tour3d') !== site.id) { url.searchParams.set('tour3d', site.id); window.history.pushState(window.history.state, '', url); } setId(site.id); };
  return { site: initialSites.find(site => site.id === id), open, close };
}
function Viewer({ site, lang, close }: { site?: Site; lang: PlaceLang; close: () => void }) {
  return site ? <Suspense fallback={<p role="status">{lang === 'en' ? 'Loading 3D map…' : '3D 지도를 불러오는 중…'}</p>}><TourViewer site={site} lang={lang} onClose={close} /></Suspense> : null;
}
function Launch({ site, lang }: { site: Site; lang: PlaceLang }) {
  const tour = useTour([site]);
  return <><button className="place-diorama-link" type="button" onClick={() => tour.open(site)}>{site.title} {lang === 'en' ? '3D map (Korean)' : '3D 지도 보기'}</button><Viewer site={tour.site} lang={lang} close={tour.close} /></>;
}
export function TourAttractionEntry({ attraction, lang }: { attraction: Attraction; lang: PlaceLang }) { const site = matchingSite(attraction); return site ? <Launch site={site} lang={lang} /> : null; }
export default function TourDirectory({ lang, sidoCode }: { lang: PlaceLang; sidoCode?: string }) {
  const [query, setQuery] = useState(''); const [region, setRegion] = useState('');
  const tour = useTour(sites);
  const available = sites.filter(site => !sidoCode || site.sidoCode === sidoCode);
  if (!available.length) return null;
  return <section className="place-diorama"><details><summary>{lang === 'en' ? 'Explore places in 3D' : '관광지 3D 둘러보기'}</summary><label>{lang === 'en' ? 'Region' : '지역'} <select value={region} onChange={e => setRegion(e.target.value)}><option value="">{lang === 'en' ? 'All regions' : '전체 지역'}</option>{[...new Set(available.map(site => site.region))].map(name => <option key={name}>{name}</option>)}</select></label> <label>{lang === 'en' ? 'Find a place' : '관광지 찾기'} <input value={query} onChange={e => setQuery(e.target.value)} /></label><ul className="tour3d-results">{available.filter(site => (!region || site.region === region) && [site.title, ...site.aliases].some(name => name.toLowerCase().includes(query.toLowerCase()))).map(site => <li key={site.id}><button type="button" className="place-diorama-link" onClick={() => tour.open(site)}>{site.title}</button> <small>{site.level === 'landmark' ? (lang === 'en' ? 'Landmark model' : '관광지 모형') : (lang === 'en' ? 'Surrounding 3D map' : '주변 3D 지도')}</small></li>)}</ul></details><Viewer site={tour.site} lang={lang} close={tour.close} /></section>;
}
