import GuideSequence from './GuideSequence';
import GuideVisitTips from './GuideVisitTips';
import destinationNames from '../travel/names.json';
import GuideMapBoundary from './GuideMapBoundary';
import { guideIntroEn } from './guide-intro-en';
import { useQuery } from '@tanstack/react-query';
import { X, RotateCcw, MapPin, SlidersHorizontal, Landmark, Trees, ChevronRight, ArrowLeft } from 'lucide-react';
import { fetchAttraction } from '../../../api/placeApi';
import { overviewText } from '../placeView';
import { OdiiStory } from './OdiiStory';
import { filterGuides } from './guide-filter';
import TourIntroduction from './TourIntroduction';
import { fieldGuideTranslations } from './fieldGuideCopy';
import NearbyGuide from './NearbyGuide';
import { koreaSeason } from './season';
import { pointTitle } from './heading';
import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react';
import openingHours from './diorama/hours.json';
import KhSheet from '../../../components/shell/KhSheet';
import type { GuideLang } from './regionLabel';
import { localizedPoint, localizedPointTitle, languageFallback } from './guide-locales';
import type { Site } from './types';
import { insideMap, distanceBearing, localMeters, useLiveLocation } from './location';
import './tour3d.css';
import './tour3d-viewer.css';
const DioramaCanvas = lazy(() => import('./DioramaCanvas'));
export default function TourViewer({
  site,
  lang,
  onClose,
}: {
  site: Site;
  lang: GuideLang;
  onClose: () => void;
}) {
  const [displayLang, setDisplayLang] = useState(lang);
  const [shareCopied, setShareCopied] = useState(false);
  const en = displayLang !== 'ko';
  const ui: Record<string, [string, string]> = {...fieldGuideTranslations,"Share guide": ["ガイドを共有", "分享解说"], "Link copied": ["リンクをコピーしました", "链接已复制"], "Guide language": ["解説の言語", "解说语言"], "Close": ["閉じる", "关闭"], "Find a place": ["場所を探す", "查找地点"], "Nearby guides": ["近くの解説", "附近解说"], "My location": ["現在地", "我的位置"], "Whole site": ["全体を見る", "查看全景"], "Season and time": ["季節と時刻", "季节和时间"], "Season": ["季節", "季节"], "Hour": ["時刻", "时间"], "Selected place guide": ["選択した場所の解説", "所选地点解说"], "All places": ["場所一覧", "地点列表"], "PLACE GUIDE": ["場所の解説", "地点解说"], "Official source": ["公式案内", "官方介绍"], "Guide text source: ": ["解説の出典：", "解说来源："], "Previous": ["前へ", "上一个"], "Next": ["次へ", "下一个"], "Explore places": ["場所を探す", "探索地点"], "Search place names": ["場所の名前で検索", "搜索地点名称"], "Category": ["種類", "类别"], "Buildings": ["建物", "建筑"], "Other sights": ["その他の見どころ", "其他景点"], "No matching places.": ["一致する場所がありません。", "没有匹配的地点。"], "About this map": ["地図について", "地图说明"]};
  const t = (english: string) => displayLang === 'ja' ? ui[english]?.[0] ?? english : displayLang === 'zh-CN' ? ui[english]?.[1] ?? english : english;
  const localized = displayLang === 'ja' || displayLang === 'zh-CN';
  const detailId = en && site.alternateId ? site.alternateId : site.attractionId;
  const detailLang = en && site.alternateId ? 'en' : 'ko';
  const { data: introduction, isPending: introPending } = useQuery({
    queryKey: ['attraction', detailId],
    queryFn: () => fetchAttraction(detailId!),
    enabled: Boolean(detailId) && (!en || detailLang === 'en'),
    staleTime: 10 * 60_000,
    retry: false,
  });
  const intro = overviewText((!en || detailLang === 'en') ? introduction?.overview ?? '' : '') || (en ? guideIntroEn[site.id] ?? '' : '');
  const siteTitle = (destinationNames as Record<string, Partial<Record<GuideLang, string>>>)[site.id]?.[displayLang] ?? (en ? site.titleEn || site.title : site.title);
  const [selected, setSelected] = useState(() => {
    const id = new URLSearchParams(window.location.search).get('point');
    return site.points.find(p => p.id === id)?.id ?? '';
  });
  const select = (id: string) => {
    setSelected(id);
    const url = new URL(window.location.href);
    if (id) url.searchParams.set('point', id); else url.searchParams.delete('point');
    window.history.replaceState(window.history.state, '', url);
  };
  useEffect(() => {
    const restore = () => setSelected(site.points.find(p => p.id === new URLSearchParams(window.location.search).get('point'))?.id ?? '');
    window.addEventListener('popstate', restore);
    return () => window.removeEventListener('popstate', restore);
  }, [site.points]);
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
  const [, setHasBuildingGuides] = useState(false);
  const [recommended, setRecommended] = useState('');
  const [reset, setReset] = useState(0);
  const [season, setSeason] = useState(() => koreaSeason());
  const [hour, setHour] = useState(() => (openingHours as Record<string, number>)[site.id] ?? 9);
  const location = useLiveLocation();
  const close = () => { location.stop(); onClose(); };
  const point = site.points.find((item) => item.id === selected);
  const direction = location.fix ? distanceBearing(location.fix, point ?? site) : null;
  const relative = location.fix ? localMeters(location.fix, site) : null;
  const outside = location.fix ? !insideMap(location.fix, site) : false;
  const range = relative
    ? Math.max(site.radius, Math.abs(relative.x), Math.abs(relative.z), location.fix!.accuracy) *
      1.3
    : site.radius;
  return (
    <KhSheet label={`${siteTitle} 3D`} onClose={close} className="kh-sheet--dialog tour3d-dialog tour3d-viewer">
      <header className="tour3d-header">
      <h2>{siteTitle}</h2>
      <button type="button" className="tour3d-share" onClick={() => {
        const url = new URL(window.location.pathname, window.location.origin);
        url.searchParams.set('tour3d', site.id);
        if (selected) url.searchParams.set('point', selected);
        if (navigator.share) void navigator.share({ title: siteTitle, url: url.href }).catch(() => {});
        else void navigator.clipboard?.writeText(url.href).then(() => setShareCopied(true)).catch(() => {});
      }}>{en ? t('Share guide') : '해설 공유'}</button>
      {shareCopied && <span role="status">{en ? t('Link copied') : '링크를 복사했습니다'}</span>}
      <div className="tour3d-header-actions">
      <div className="tour3d-language" role="group" aria-label={en ? t('Guide language') : '해설 언어'}>
        <button type="button" aria-pressed={displayLang === 'ko'} onClick={() => setDisplayLang('ko')}>KO</button>
        <button type="button" aria-pressed={displayLang === 'en'} onClick={() => setDisplayLang('en')}>EN</button>
      <button type="button" aria-pressed={displayLang === 'ja'} onClick={() => setDisplayLang('ja')}>日本語</button>
        <button type="button" aria-pressed={displayLang === 'zh-CN'} onClick={() => setDisplayLang('zh-CN')}>简体中文</button>
      </div>
      <button type="button" className="tour3d-close" aria-label={en ? t('Close') : '닫기'} onClick={close}><X size={20} /></button>
      </div>
      </header>
      <div className="tour3d-explorer">
      <div className="tour3d-map-panel">
      <GuideMapBoundary en={en}><Suspense fallback={<p role="status">{en ? 'Loading 3D…' : '3D 지도를 불러오는 중…'}</p>}>
        <DioramaCanvas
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
      </Suspense></GuideMapBoundary>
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
        {' · '}
        <a href="https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM" target="_blank" rel="noopener noreferrer">
          {en ? 'Terrain: Copernicus GLO-30 © DLR, Airbus' : '지형: Copernicus GLO-30 © DLR, Airbus'}
        </a>{' · '}
        <a href="https://esa-worldcover.org/en/data-access" target="_blank" rel="noopener noreferrer">
          {en ? 'Land cover: © ESA WorldCover 2021, CC BY 4.0' : '토지 피복: © ESA WorldCover 2021, CC BY 4.0'}
        </a>
      </p>
      <div className="tour3d-map-tools">      <nav className="tour3d-navigation">
      {site.points.length > 0 && <button type="button" onClick={() => {
        search.current?.scrollIntoView?.({ block: 'center' });
        search.current?.focus({ preventScroll: true });
      }}><MapPin size={16} aria-hidden="true" />{en ? t('Find a place') : '장소 찾기'}</button>}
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
            ? t('Nearby guides')
            : '내 주변 해설'
          : en
            ? t('My location')
            : '내 위치'}
      </button>
      </nav>

      <button
        type="button"
        className="place-btn"
        onClick={() => {
          select('');
          setReset((value) => value + 1);
        }}
      >
        <RotateCcw size={16} aria-hidden="true" />{en ? t('Whole site') : '전체 보기'}
      </button>{' '}
      <details>
      <summary><SlidersHorizontal size={16} aria-hidden="true" />{en ? t('Season and time') : '계절과 시간'}</summary>
      <label>
        {en ? t('Season') : '계절'}{' '}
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
        {en ? t('Hour') : '시간'}{' '}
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
      <GuideVisitTips attraction={introduction} lang={displayLang} />
      <GuideSequence key={site.id} site={site} lang={displayLang} selected={selected} onSelect={onSelect} />
      {point ? <article ref={article} tabIndex={-1} aria-label={en ? t('Selected place guide') : '선택한 장소 설명'}>
        <button type="button" className="tour3d-back" onClick={() => { select(''); search.current?.focus(); }}><ArrowLeft size={16} />{en ? t('All places') : '장소 목록'}</button>
        <p className="tour3d-eyebrow">{en ? t('PLACE GUIDE') : '장소 해설'}</p>
        <h3>{localizedPointTitle(point.id, displayLang) ?? pointTitle(point, en && !localized)}</h3>
        <p>{localizedPoint(point.id, displayLang)?.description ?? (en ? point.descriptionEn || point.description : point.description)}</p>
        {localized && !localizedPoint(point.id, displayLang) && <p role="status" lang={displayLang}>{languageFallback[displayLang]}</p>}
        {en && !point.descriptionEn && <p>English text is not available for this place yet.</p>}
        <OdiiStory siteId={site.id} key={`${point.id}-${displayLang}`} point={point} en={en} lang={displayLang} />
        {point.sourceUrl !== (en ? point.audioUrlEn : point.audioUrl) && <a aria-label={en ? t('Official source') : '공식 안내'} href={point.sourceUrl} target="_blank" rel="noopener noreferrer">{en ? t('Guide text source: ') : '해설 글 출처: '}{point.sourceUrl.includes('odii.kr') ? (en ? 'Korea Tourism Organization · Odii' : '한국관광공사 · 오디') : point.sourceUrl.includes('openstreetmap.org') ? 'OpenStreetMap' : point.sourceUrl.includes('1989v.com') || point.sourceUrl.includes('visitkorea') ? (en ? 'Korea Tourism Organization · TourAPI (via place service)' : '한국관광공사 · TourAPI (관광지 서비스 제공)') : point.sourceUrl.replace(/^https?:\/\//, '').split('/')[0]} ↗</a>}
        {filtered.length > 1 && <nav className="tour3d-page-nav" aria-label={en ? 'Browse filtered guides' : '검색한 장소 둘러보기'}>
          <button type="button" disabled={selectedIndex <= 0} onClick={() => onSelect(filtered[selectedIndex - 1].id)}>{en ? t('Previous') : '이전'}</button>
          <span>{selectedIndex + 1} / {filtered.length}</span>
          <button type="button" disabled={selectedIndex < 0 || selectedIndex >= filtered.length - 1} onClick={() => onSelect(filtered[selectedIndex + 1].id)}>{en ? t('Next') : '다음'}</button>
        </nav>}
      </article> : <TourIntroduction lang={displayLang} siteId={site.id} key={`${site.id}-${displayLang}`} intro={intro} en={en} pending={Boolean(introPending && detailId && (!en || detailLang === 'en'))} hasPoints={site.points.length > 0} detailId={detailId} detailLang={detailLang} />}


      {site.points.length > 0 && <section className="tour3d-place-list" aria-label={en ? t('Explore places') : '장소 둘러보기'}>
        <h3>{en ? `Explore places (${filtered.length})` : `장소 둘러보기 (${filtered.length})`}</h3>
        <label>{en ? t('Search place names') : '장소 이름으로 검색'}
          <input ref={search} type="search" value={query} onChange={e => setQuery(e.target.value)} />
        </label>
        {site.points.some(p => p.kind === 'building') && site.points.some(p => p.kind === 'feature') && <label>
          {en ? t('Category') : '종류'}{' '}
          <select value={category} onChange={e => setCategory(e.target.value)}>
            <option value="all">{en ? t('All places') : '전체 장소'}</option>
            <option value="building">{en ? t('Buildings') : '건물'}</option>
            <option value="feature">{en ? t('Other sights') : '그 밖의 볼거리'}</option>
          </select>
        </label>}
        {!filtered.length && <p role="status">{en ? t('No matching places.') : '검색한 장소가 없습니다.'}</p>}
      <ul className="tour3d-points">
        {filtered.map((item) => (
          <li key={item.id}>
            <button
              type="button"
              aria-pressed={selected === item.id}
              onClick={() => onSelect(item.id)}
            >
              <span className="tour3d-point-icon">{item.kind === 'building' ? <Landmark size={17} /> : <Trees size={17} />}</span><span>{localizedPointTitle(item.id, displayLang) ?? pointTitle(item, en && !localized)}</span><ChevronRight size={15} aria-hidden="true" />
            </button>
          </li>
        ))}
      </ul>
      </section>}

      </div>
      </div>
      <details className="tour3d-about">
      <summary>{en ? t('About this map') : '지도 안내'}</summary>
      <p>
        {en
          ? 'The ground and the layout of buildings follow open map and elevation data. The main buildings are modelled from published photographs and records; details that could not be checked may differ from the site. Where the map has streets but no building outlines, ordinary buildings fill the blocks.'
          : '지형과 건물 배치는 공개된 지도와 높이 자료를 따랐습니다. 주요 건물은 공개된 사진과 기록을 참고해 만들었으며, 확인하지 못한 세부는 실제와 다를 수 있습니다. 지도에 길만 있고 건물이 빠진 동네는 평범한 건물로 채웠습니다.'}
      </p>
      <p><a href={`/dioramas/tours/rights/${site.id}.json`}>{en ? 'Architecture references and rights review' : '건축물 출처와 권리 검토'}</a></p>
      <p><a href={`/dioramas/tours/${site.id}.json`} download>{en ? 'Download map data' : '지도 데이터 받기'}</a>{' · '}<a href="/dioramas/tours/LICENSE.txt">{en ? 'Map data licence' : '지도 데이터 이용 조건'}</a>{' · '}<a href="/dioramas/tours/index.json">{en ? 'Complete map database index' : '전체 지도 데이터 목록'}</a></p>
      <p lang="en">Elevation: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Land cover: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.</p>
      <p>{en ? 'ODbL applies to the OpenStreetMap data. Guide text and audio have their own sources and terms.' : 'ODbL은 OpenStreetMap 지도 데이터에 적용됩니다. 해설 글과 음성은 각 출처의 이용 조건을 따릅니다.'}</p>
      </details>
      <details className="tour3d-location-details" open={locationOpen} onToggle={(event) => { setLocationOpen(event.currentTarget.open); if (!event.currentTarget.open) location.stop(); }}>
      <summary>{site.points.length ? (en ? t('My location and nearby guides') : '내 위치와 주변 해설') : (en ? t('My location') : '내 위치')}</summary>
      <section ref={locationSection} tabIndex={-1} aria-label={en ? t('My location') : '내 위치'}>
        <h3>{en ? t('My location') : '내 위치'}</h3>
        <p>
          {en
            ? t('With your permission, coordinates are used in this browser for your map position, distance and nearby guides. This guide does not save or send those coordinates. Your browser or device location service may contact its own provider.')
            : '위치 권한을 허용하면 이 브라우저에서 지도 위치, 거리와 주변 해설을 계산합니다. 이 안내 화면은 좌표를 저장하거나 서버에 보내지 않습니다. 브라우저나 기기의 위치 서비스는 자체 제공업체에 접속할 수 있습니다.'}
        </p>
        <button
          type="button"
          className="place-btn"
          onClick={location.active ? location.stop : location.start}
        >
          {location.active
            ? en
              ? t('Stop location')
              : '위치 확인 중지'
            : en
              ? t('Use my location')
              : '내 위치 확인'}
        </button>
        <div role="status" aria-live="polite">
          {location.active && !location.fix && (
            <p>{en ? t('Waiting for location…') : '위치를 확인하는 중…'}</p>
          )}
          {location.error !== null && (
            <p>
              {en
                ? location.error === 1
                  ? t('Location permission was denied.')
                  : location.error === 3
                    ? t('Location request timed out. Try again.')
                    : t('Location is unavailable. Try again.')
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
              {en ? t('Horizontal accuracy') : '수평 오차'} ±{Math.round(location.fix.accuracy)} m
            </p>
            <p>
              {en ? t('Distance / bearing') : '거리 / 방위각'}:{' '}
              {Math.round(direction.distance).toLocaleString()} m / {Math.round(direction.bearing)}°
            </p>
            {outside && (
              <p>
                {en
                  ? t('You are outside the 3D map. Your actual position is shown below.')
                  : '3D 지도 범위 밖에 있습니다. 아래 지도에 실제 상대 위치를 표시합니다.'}
              </p>
            )}
            <svg
              className="tour3d-location-map"
              viewBox="-110 -110 220 220"
              role="img"
              aria-label={
                en
                  ? t('Relative location and accuracy. North is up.')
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
                {siteTitle}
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
          lang={displayLang}
          selected={selected}
          onSelect={onSelect}
          onRecommend={setRecommended}
        />
      )}
      </details>
    </KhSheet>
  );
}
