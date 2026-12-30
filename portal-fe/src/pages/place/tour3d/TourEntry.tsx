import './tour3d.css';
import { regionLabel } from './regionLabel';
import {
  lazy,
  Suspense,
  useCallback,
  useEffect,
  useState,
  useSyncExternalStore,
} from 'react';
import type { Attraction, PlaceLang } from '../../../api/placeApi';
import { siteInRegion } from './search';
import { matchingSite, sites } from './catalogue';
import type { Site } from './types';
import type {GuideLang} from './regionLabel';
const TourViewer = lazy(() => import('./TourViewer'));
const hosts = new Set<symbol>();
const subscribers = new Set<() => void>();
let version = 0;
function notify() {
  version++;
  subscribers.forEach((listener) => listener());
}
function subscribe(listener: () => void) {
  if (!subscribers.size) window.addEventListener('popstate', notify);
  subscribers.add(listener);
  return () => {
    subscribers.delete(listener);
    if (!subscribers.size) window.removeEventListener('popstate', notify);
  };
}
export function openTourPoint(site: Site, point?: string) {
  const url = new URL(window.location.href);
  url.searchParams.set('tour3d', site.id);
  if (point) url.searchParams.set('point', point);
  else url.searchParams.delete('point');
  window.history.pushState({ ...window.history.state, tourOverlay: true }, '', url);
  notify();
}
function useTour() {
  const [host] = useState(() => Symbol('tour-host'));
  useSyncExternalStore(subscribe, () => version);
  useEffect(() => {
    hosts.add(host);
    notify();
    return () => {
      hosts.delete(host);
      notify();
    };
  }, [host]);
  const close = useCallback(() => {
    const url = new URL(window.location.href);
    if (window.history.state?.tourOverlay) { window.history.back(); return; }
    url.searchParams.delete('tour3d');
    url.searchParams.delete('point');
    window.history.replaceState(window.history.state, '', url);
    notify();
  }, []);
  const open = (site: Site) => openTourPoint(site);
  const id = new URLSearchParams(window.location.search).get('tour3d');
  return {
    site:
      hosts.values().next().value === host
        ? sites.find((site) => site.id === id)
        : undefined,
    open,
    close,
  };
}
function Viewer({
  site,
  lang,
  close,
}: {
  site?: Site;
  lang: GuideLang;
  close: () => void;
}) {
  return site ? (
    <Suspense
      fallback={
        <p role="status">
          {lang === 'ja' ? '3D地図を読み込み中…' : lang === 'zh-CN' ? '正在加载3D地图…' : lang === 'en' ? 'Loading 3D map…' : '3D 지도를 불러오는 중…'}
        </p>
      }
    >
      <TourViewer site={site} lang={lang} onClose={close} />
    </Suspense>
  ) : null;
}
/** Host for localized detail routes that do not render the KO/EN attraction launcher. */
export function LocalizedTourHost({lang}:{lang:GuideLang}){const tour=useTour();return <Viewer site={tour.site} lang={lang} close={tour.close}/>;}
export function TourEntryIcon() {
  return (
    <svg
      aria-hidden="true"
      width="16"
      height="16"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
    >
      <path d="m12 3 9 5v8l-9 5-9-5V8zM3 8l9 5 9-5M12 13v8" />
    </svg>
  );
}
function Launch({ site, lang }: { site: Site; lang: PlaceLang }) {
  const tour = useTour();
  return (
    <>
      <button
        className="place-tour-action"
        type="button"
        aria-label={`${lang === 'en' ? site.titleEn || site.title : site.title} · ${site.points.length ? (lang === 'en' ? '3D guide' : '3D 해설') : lang === 'en' ? '3D map' : '3D 지도'}`}
        onClick={() => tour.open(site)}
      >
        <span className="place-tour-action-label">
          <TourEntryIcon />
          <span>
            {site.points.length
              ? lang === 'en'
                ? '3D guide'
                : '3D 해설'
              : lang === 'en'
                ? '3D map'
                : '3D 지도'}
          </span>
        </span>
      </button>
      <Viewer site={tour.site} lang={lang} close={tour.close} />
    </>
  );
}
export function TourAttractionEntry({
  attraction,
  lang,
}: {
  attraction: Attraction;
  lang: PlaceLang;
}) {
  const site = matchingSite(attraction);
  return site ? <Launch site={site} lang={lang} /> : null;
}
export default function TourDirectory({
  lang,
  sidoCode,
  visible = true,
}: {
  lang: PlaceLang;
  sidoCode?: string;
  visible?: boolean;
}) {
  const [query, setQuery] = useState('');
  const [region, setRegion] = useState('');
  const [expanded, setExpanded] = useState(false);
  const tour = useTour();
  const available = sites.filter(
    (site) => siteInRegion(site.sidoCode, sidoCode),
  );

  return (
    <section className="place-diorama tour3d-directory">
      <details hidden={!visible || !available.length} onToggle={(event) => setExpanded(event.currentTarget.open)}>
        <summary>
          {lang === 'en' ? 'Explore places in 3D' : '관광지 3D 둘러보기'}
        </summary>
        {expanded && (
          <>
            <div className="tour3d-directory-filters">
              <label>
                {lang === 'en' ? 'Region' : '지역'}{' '}
                <select
                  value={region}
                  onChange={(e) => setRegion(e.target.value)}
                >
                  <option value="">
                    {lang === 'en' ? 'All regions' : '전체 지역'}
                  </option>
                  {[...new Set(available.map((site) => site.region))].map(
                    (name) => (
                      <option key={name} value={name}>{regionLabel(available.find(site => site.region === name)!.sidoCode, lang)}</option>
                    ),
                  )}
                </select>
              </label>{' '}
              <label>
                {lang === 'en' ? 'Find a place' : '관광지 찾기'}{' '}
                <input
                  type="search"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                />
              </label>
            </div>
            <ul className="tour3d-results">
              {available
                .filter(
                  (site) =>
                    (!region || site.region === region) &&
                    [site.title, site.titleEn || '', ...site.aliases].some(
                      (name) =>
                        name.toLowerCase().includes(query.toLowerCase()),
                    ),
                )
                .map((site) => (
                  <li key={site.id}>
                    <button
                      type="button"
                      className="place-diorama-link"
                      onClick={() => tour.open(site)}
                    >
                      {lang === 'en' ? site.titleEn || site.title : site.title}
                    </button>{' '}
                    <small>
                      {site.level === 'landmark'
                        ? lang === 'en'
                          ? 'Landmark model'
                          : '관광지 모형'
                        : lang === 'en'
                          ? 'Surrounding 3D map'
                          : '주변 3D 지도'}
                    </small>
                  </li>
                ))}
            </ul>
          </>
        )}
      </details>
      <Viewer site={tour.site} lang={lang} close={tour.close} />
    </section>
  );
}
