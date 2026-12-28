import { filterGuides } from './guide-filter';
import { attractionPath } from '../../../seo/copy.mjs';
import NearbyGuide from './NearbyGuide';
import { koreaSeason } from './season';
import { pointTitle } from './heading';
import { lazy, Suspense, useCallback, useRef, useState } from 'react';
import KhSheet from '../../../components/shell/KhSheet';
import type { PlaceLang } from '../../../api/placeApi';
import type { Site } from './types';
import { hasTerrainElevation } from './elevation-sites';
import { insideMap, distanceBearing, localMeters, useLiveLocation } from './location';
import './tour3d.css';
import './tour3d-viewer.css';
const TourCanvas = lazy(() => import('./TourCanvas'));
export default function TourViewer({
  site,
  lang,
  onClose,
}: {
  site: Site;
  lang: PlaceLang;
  onClose: () => void;
}) {
  const [displayLang, setDisplayLang] = useState(lang);
  const en = displayLang === 'en';
  const detailId = en && site.alternateId ? site.alternateId : site.attractionId;
  const detailLang = en && site.alternateId ? 'en' : 'ko';
  const terrainSupported = hasTerrainElevation(site.id);
  const siteTitle = en ? site.titleEn || site.title : site.title;
  const [selected, select] = useState('');
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('all');
  const filtered = filterGuides(site.points, query, category);
  const selectedIndex = filtered.findIndex(p => p.id === selected);
  const [locationOpen, setLocationOpen] = useState(false);
  const locationSection = useRef<HTMLElement>(null);
  const article = useRef<HTMLElement>(null);
  const search = useRef<HTMLInputElement>(null);
  const onSelect = useCallback((id: string) => {
    const target = site.points.find(point => point.id === id);
    if (target) {
      setQuery(current => filterGuides([target], current, 'all').length ? current : '');
      setCategory(current => current === 'all' || current === target.kind ? current : 'all');
    }
    select(id);
    requestAnimationFrame(() => {
      const behavior = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
      article.current?.scrollIntoView?.({ block: 'nearest', behavior });
      article.current?.focus({ preventScroll: true });
    });
  }, [site.points]);
  const [hasBuildingGuides, setHasBuildingGuides] = useState(false);
  const [recommended, setRecommended] = useState('');
  const [reset, setReset] = useState(0);
  const [season, setSeason] = useState(() => koreaSeason());
  const [hour, setHour] = useState(() => new Date().getHours());
  const location = useLiveLocation();
  const point = site.points.find((item) => item.id === selected);
  const direction = location.fix ? distanceBearing(location.fix, point ?? site) : null;
  const relative = location.fix ? localMeters(location.fix, site) : null;
  const outside = location.fix ? !insideMap(location.fix, site) : false;
  const range = relative
    ? Math.max(site.radius, Math.abs(relative.x), Math.abs(relative.z), location.fix!.accuracy) *
      1.3
    : site.radius;
  return (
    <KhSheet label={`${siteTitle} 3D`} onClose={onClose} className="kh-sheet--dialog tour3d-dialog tour3d-viewer">
      <header className="tour3d-header">
      <h2>{siteTitle}</h2>
      <div className="tour3d-header-actions">
      <label className="tour3d-language">
        <span className="tour3d-visually-hidden">{en ? 'Guide language' : '해설 언어'}</span>
        <select
          aria-label={en ? 'Guide language' : '해설 언어'}
          value={displayLang}
          onChange={(event) => setDisplayLang(event.target.value === 'en' ? 'en' : 'ko')}
        >
          <option value="ko">한국어</option>
          <option value="en">English</option>
        </select>
      </label>
      <button type="button" className="place-btn" onClick={onClose}>
        {en ? 'Close' : '닫기'}
      </button>
      </div>
      </header>
      <nav className="tour3d-navigation">
      {site.points.length > 0 && <button type="button" onClick={() => {
        search.current?.scrollIntoView?.({ block: 'center' });
        search.current?.focus({ preventScroll: true });
      }}>{en ? 'Find a place' : '장소 찾기'}</button>}
      <button
        type="button"
        onClick={() => {
          setLocationOpen(true);
          requestAnimationFrame(() => {
            locationSection.current?.scrollIntoView?.({ block: 'nearest' });
            locationSection.current?.focus({ preventScroll: true });
          });
        }}
      >
        {site.points.length
          ? en
            ? 'Nearby guides'
            : '내 주변 해설'
          : en
            ? 'My location'
            : '내 위치'}
      </button>
      </nav>
      <div className="tour3d-context">
      {detailId && (
        <a lang={en ? 'en' : 'ko'} href={attractionPath(detailLang, detailId)}>
          {en
            ? detailLang === 'en'
              ? 'Read the attraction introduction'
              : 'Read the attraction introduction (Korean)'
            : '관광지 상세 소개 보기'}
        </a>
      )}
      <details className="tour3d-about">
      <summary>{en ? 'About this map' : '지도 안내'}</summary>
      <p>
        {terrainSupported
          ? en
            ? 'A 3D map with approximate terrain based on sampled elevation data. Landmark platforms are simplified. Building heights and details may differ from the site.'
            : '지형은 높이 자료를 바탕으로 표현했으며, 건물 주변의 평지는 단순화했습니다. 건물 높이와 세부 모습은 실제와 다를 수 있습니다.'
          : site.level === 'map'
            ? en
              ? 'A 3D map of nearby buildings and paths. Terrain elevation is not represented. Building details may differ from the site.'
              : '주변 건물과 길의 배치를 보여 주는 지도입니다. 지형의 높낮이는 반영하지 않았습니다. 건물의 세부 모습은 실제와 다를 수 있습니다.'
            : en
              ? 'Landmark model. Unmeasured details are interpreted.'
              : '관광지 모형입니다. 실측하지 않은 세부는 실제와 다를 수 있습니다.'}
      </p>
      </details>
      </div>
      <div className="tour3d-explorer">
      <div className="tour3d-map-panel">
      <Suspense fallback={<p role="status">{en ? 'Loading 3D…' : '3D 지도를 불러오는 중…'}</p>}>
        <TourCanvas
          site={site}
          selected={selected}
          recommended={recommended}
          onSelect={onSelect}
          fix={location.fix}
          reset={reset}
          season={season}
          hour={hour}
          english={en}
          onBuildingGuides={setHasBuildingGuides}
        />
      </Suspense>
      <p className="tour3d-map-help">{site.points.length ? (en ? `${hasBuildingGuides ? 'Tap a building or name' : 'Tap a name'} for its guide · Drag to rotate · Pinch to zoom` : `${hasBuildingGuides ? '건물이나 이름' : '이름'}을 눌러 설명 보기 · 끌어서 회전 · 두 손가락으로 확대`) : (en ? 'Drag to rotate · Pinch to zoom' : '끌어서 회전 · 두 손가락으로 확대')}</p>
      <div className="tour3d-map-tools">
      <button
        type="button"
        className="place-btn"
        onClick={() => {
          select('');
          setReset((value) => value + 1);
        }}
      >
        {en ? 'Whole site' : '전체 보기'}
      </button>{' '}
      <details>
      <summary>{en ? 'Season and time' : '계절과 시간'}</summary>
      <label>
        {en ? 'Season' : '계절'}{' '}
        <select value={season} onChange={(e) => setSeason(Number(e.target.value))}>
          {(en ? ['Spring', 'Summer', 'Autumn', 'Winter'] : ['봄', '여름', '가을', '겨울']).map(
            (name, i) => (
              <option key={name} value={i}>
                {name}
              </option>
            ),
          )}
        </select>
      </label>{' '}
      <label>
        {en ? 'Hour' : '시간'}{' '}
        <input
          type="range"
          min="0"
          max="23"
          value={hour}
          onChange={(e) => setHour(Number(e.target.value))}
        />{' '}
        {hour}:00
      </label>
      </details>
      </div>
      </div>
      <div className="tour3d-guide-panel">
      {site.points.length > 0 && <section className="tour3d-place-list" aria-label={en ? 'Explore places' : '장소 둘러보기'}>
        <h3>{en ? `Explore places (${filtered.length})` : `장소 둘러보기 (${filtered.length})`}</h3>
        <label>{en ? 'Search in Korean or English' : '한국어 또는 영어로 검색'}
          <input ref={search} type="search" value={query} onChange={e => setQuery(e.target.value)} />
        </label>
        {site.points.some(p => p.kind === 'building') && site.points.some(p => p.kind === 'feature') && <label>
          {en ? 'Category' : '종류'}{' '}
          <select value={category} onChange={e => setCategory(e.target.value)}>
            <option value="all">{en ? 'All places' : '전체 장소'}</option>
            <option value="building">{en ? 'Buildings' : '건물'}</option>
            <option value="feature">{en ? 'Other sights' : '그 밖의 볼거리'}</option>
          </select>
        </label>}
        {!filtered.length && <p role="status">{en ? 'No matching places.' : '검색한 장소가 없습니다.'}</p>}
      <ul className="tour3d-points">
        {filtered.map((item) => (
          <li key={item.id}>
            <button
              type="button"
              aria-pressed={selected === item.id}
              onClick={() => onSelect(item.id)}
            >
              {pointTitle(item, en)}
            </button>
          </li>
        ))}
      </ul>
      </section>}
      {point && (
        <article
          ref={article}
          tabIndex={-1}
          aria-label={en ? 'Selected place guide' : '선택한 장소 설명'}
        >
          <p>{en ? 'Selected place' : '선택한 장소'}</p>
          <h3>{pointTitle(point, en)}</h3>
          <nav aria-label={en ? 'Browse filtered guides' : '검색한 장소 둘러보기'}>
            <button type="button" disabled={selectedIndex <= 0} onClick={() => onSelect(filtered[selectedIndex - 1].id)}>{en ? 'Previous' : '이전'}</button>{' '}
            <button type="button" disabled={selectedIndex < 0 || selectedIndex >= filtered.length - 1} onClick={() => onSelect(filtered[selectedIndex + 1].id)}>{en ? 'Next' : '다음'}</button>
          </nav>
          <p>{en ? point.descriptionEn || point.description : point.description}</p>
          {en && !point.descriptionEn && (
            <p>English text is not available for this place yet.</p>
          )}
          {point.sourceUrl !== (en ? point.audioUrlEn : point.audioUrl) && (
            <a href={point.sourceUrl} target="_blank" rel="noopener noreferrer">
              {en ? 'Official source' : '공식 안내'}
            </a>
          )}
          {(en ? point.audioUrlEn : point.audioUrl) && (
            <a
              href={en ? point.audioUrlEn : point.audioUrl}
              target="_blank"
              rel="noopener noreferrer"
            >
              {en ? 'Listen to the guide on Odii' : '오디에서 해설 듣기'}
            </a>
          )}
        </article>
      )}
      {!point && <p className="tour3d-guide-empty">{site.points.length ? (en ? 'Choose a name on the map or in the place list to read about it. Audio links appear where available.' : '지도나 목록에서 장소를 고르면 설명을 볼 수 있습니다. 오디오 해설이 있는 곳은 듣기 링크도 표시됩니다.') : (en ? 'Explore the buildings and paths on this map. Place descriptions are not available here yet; read the attraction introduction for more information.' : '지도에서 건물과 길의 배치를 살펴보세요. 장소별 설명은 아직 준비되지 않았습니다. 관광지 상세 소개에서 더 알아볼 수 있습니다.')}</p>}

      </div>
      </div>
      <p className="tour3d-attribution">
        ©{' '}
        <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">
          OpenStreetMap contributors
        </a>{' '}
        ·{' '}
        <a
          href="https://opendatacommons.org/licenses/odbl/1-0/"
          target="_blank"
          rel="noopener noreferrer"
        >
          ODbL 1.0
        </a>
        {terrainSupported && <>{' · '}
          <a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md" target="_blank" rel="noopener noreferrer">
            {en ? 'Terrain: USGS SRTM / GMTED2010 via AWS' : '지형 출처: USGS SRTM / GMTED2010, AWS'}
          </a>
        </>}
      </p>
      <details className="tour3d-location-details" open={locationOpen} onToggle={(event) => setLocationOpen(event.currentTarget.open)}>
      <summary>{site.points.length ? (en ? 'My location and nearby guides' : '내 위치와 주변 해설') : (en ? 'My location' : '내 위치')}</summary>
      <section ref={locationSection} tabIndex={-1} aria-label={en ? 'My location' : '내 위치'}>
        <h3>{en ? 'My location' : '내 위치'}</h3>
        <p>
          {en
            ? 'Location is used only on this screen and is not saved or sent.'
            : '위치는 이 화면에서만 사용하며 저장하거나 전송하지 않습니다.'}
        </p>
        <button
          type="button"
          className="place-btn"
          onClick={location.active ? location.stop : location.start}
        >
          {location.active
            ? en
              ? 'Stop location'
              : '위치 확인 중지'
            : en
              ? 'Use my location'
              : '내 위치 확인'}
        </button>
        <div role="status" aria-live="polite">
          {location.active && !location.fix && (
            <p>{en ? 'Waiting for location…' : '위치를 확인하는 중…'}</p>
          )}
          {location.error !== null && (
            <p>
              {en
                ? location.error === 1
                  ? 'Location permission was denied.'
                  : location.error === 3
                    ? 'Location request timed out. Try again.'
                    : 'Location is unavailable. Try again.'
                : location.error === 1
                  ? '위치 권한이 허용되지 않았습니다.'
                  : location.error === 3
                    ? '위치 확인 시간이 초과되었습니다. 다시 시도해 주세요.'
                    : '위치를 확인할 수 없습니다. 다시 시도해 주세요.'}
            </p>
          )}
        </div>
        {location.fix && relative && direction && (
          <>
            <p>
              WGS84 {location.fix.lat.toFixed(6)}, {location.fix.lon.toFixed(6)} ·{' '}
              {en ? 'Horizontal accuracy' : '수평 오차'} ±{Math.round(location.fix.accuracy)} m
            </p>
            <p>
              {en ? 'Distance / bearing' : '거리 / 방위각'}:{' '}
              {Math.round(direction.distance).toLocaleString()} m / {Math.round(direction.bearing)}°
            </p>
            {outside && (
              <p>
                {en
                  ? 'You are outside the 3D map. Your actual position is shown below.'
                  : '3D 지도 범위 밖에 있습니다. 아래 지도에 실제 상대 위치를 표시합니다.'}
              </p>
            )}
            <svg
              className="tour3d-location-map"
              viewBox="-110 -110 220 220"
              role="img"
              aria-label={
                en
                  ? 'Relative location and accuracy. North is up.'
                  : '북쪽이 위인 상대 위치와 오차 범위 지도'
              }
            >
              <rect
                className="tour3d-area"
                x={(-site.radius / range) * 100}
                y={(-site.radius / range) * 100}
                width={(site.radius / range) * 200}
                height={(site.radius / range) * 200}
              />
              <text x="0" y="-96" textAnchor="middle">
                N
              </text>
              <text x="0" y="14" textAnchor="middle">
                {site.title}
              </text>
              <circle
                className="tour3d-accuracy"
                cx={(relative.x / range) * 100}
                cy={(relative.z / range) * 100}
                r={(location.fix.accuracy / range) * 100}
              />
              <circle
                className="tour3d-location"
                cx={(relative.x / range) * 100}
                cy={(relative.z / range) * 100}
                r="3"
              />
            </svg>
          </>
        )}
      </section>
      {site.points.length > 0 && (
        <NearbyGuide
          site={site}
          fix={location.fix}
          locationActive={location.active}
          en={en}
          onSelect={onSelect}
          onRecommend={setRecommended}
        />
      )}
      </details>
    </KhSheet>
  );
}
