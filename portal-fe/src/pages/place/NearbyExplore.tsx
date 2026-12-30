import type { ComponentProps } from 'react';
import { useEffect, useId, useMemo, useRef, useState } from 'react';
import type { PlaceLang } from '../../api/placeApi';
import { attractionPath, placeCategoryLabel } from '../../seo/copy.mjs';
import { secureImageUrl } from './placeView';
import TrackedLink from '../../analytics/TrackedLink';
import type { TrackedItem } from '../../analytics/events';
import EventLine from './EventLine';
import { mountPlaceMap, type MapPin, type PlaceMap } from './placeMap';
import MapWaitHint from './maps/MapWaitHint';
import { canRequestMap, useMapIntent, useMapNeeded } from './maps/useMapNeeded';
import { distanceLabel } from './placeAttributes';
import { useMediaQuery } from './useMediaQuery';
import type { ExploreItem, ExploreKind } from './exploreItems';
import { TripPlanner } from './TripPlanner';
import type { TripStop } from './tripPlan';
import './NearbyExplore.css';

/**
 * 「전체」는 가까운 곳 몇 곳에만 범위를 맞춘다. 5km 안을 다 넣으면 시 단위로 물러나 가까운 마커가
 * 한 점에 겹친다(해운대 실측). 칩으로 한 종류를 고르면 그 종류 전부에 맞춘다.
 */
const ALL_FIT_NEAREST = 12;
/** 좁은 화면 목록은 처음 이만큼 — 33줄을 다 펴면 목록이 화면 여러 장이 된다. 넓은 화면은 목록 칸이 스크롤된다 */
const NARROW_ROWS = 8;
/** 상세 지도 줌 상한 — 허브와 같은 이유로 건물 단위까지 당기지 않는다 */
const MAX_ZOOM = 16;

const KINDS: ExploreKind[] = ['sight', 'food', 'stay', 'shopping', 'event', 'amenity'];

const TEXT = {
  ko: {
    title: '주변 탐색',
    all: '전체',
    kind: { sight: '명소', stay: '숙소', event: '행사', food: '음식', shopping: '쇼핑', amenity: '편의시설' } as Record<ExploreKind, string>,
    same: '같은 분류',
    self: '이 장소',
    count: (shown: number, total: number) => `주변 ${total}곳 중 ${shown}곳 표시`,
    mapAria: '주변 지도',
    noMap: '지도를 표시할 수 없어 목록만 보여 줍니다',
    more: (n: number) => `주변 장소 ${n}곳 더 보기`,
  },
  en: {
    title: 'Explore nearby',
    all: 'All',
    kind: { sight: 'Sights', stay: 'Stays', event: 'Events', food: 'Food', shopping: 'Shopping', amenity: 'Amenities' } as Record<ExploreKind, string>,
    same: 'Same type',
    self: 'This place',
    count: (shown: number, total: number) => `Showing ${shown} of ${total} nearby places`,
    mapAria: 'Nearby map',
    noMap: 'The map is unavailable, so only the list is shown',
    more: (n: number) => `Show ${n} more`,
  },
} as const;

/** 강조한 핀은 다른 핀 위에, 이 장소는 그 위에 */
const Z = { pin: 10, active: 999, self: 1000 } as const;

const pinClass = (kind: ExploreKind, active: boolean) => `place-pin--dot place-pin--${kind}${active ? ' is-active' : ''}`;

/**
 * 「주변 탐색」 — 지도에 이 장소와 주변을 번호 마커로 찍고, 같은 번호의 목록을 곁에 둔다.
 *
 * 데이터는 상세가 처음 받은 주변 목록뿐이다 — 지도를 옮겨도 다시 조회하지 않는다(요청이
 * 사용자 조작 수를 따라가지 않게). 칩은 지도와 목록을 함께 거른다. 마커를 누르면 그 줄이,
 * 줄에 마우스·포커스를 두면 그 마커가 강조된다. 줄을 누르면 그 상세로 간다.
 */
function NearbyExploreContent({
  items,
  center,
  centerTitle,
  showMap,
  lang,
  viewId,
  screenRef,
  sectionId,
}: {
  /** 절 이동 줄의 대상 id — 주면 포커스를 받을 수 있게(tabIndex -1) 한다 */
  sectionId?: string;
  items: ExploreItem[];
  center: { lat: number; lng: number } | null;
  centerTitle: string;
  /** 키가 있고 좌표가 정상일 때만 — 아니면 목록만 그린다 */
  showMap: boolean;
  lang: PlaceLang;
  viewId: string;
  screenRef: string;
}) {
  const T = TEXT[lang];
  const [filter, setFilter] = useState<ExploreKind | 'all'>('all');
  const [activeId, setActiveId] = useState<string | null>(null);
  const [mapReady, setMapReady] = useState(false);
  const [mapFailed, setMapFailed] = useState(false);
  const [rowLimit, setRowLimit] = useState(NARROW_ROWS);
  const [selection, setSelection] = useState<{ place: string; ids: string[] }>({ place: screenRef, ids: [] });
  const [planner, setPlanner] = useState<{ place: string; stops: TripStop[]; version: number } | null>(null);
  const selected = selection.place === screenRef ? selection.ids.flatMap(id => items.find(item => item.id === id) ?? []) : [];
  const canPlan = /^\d{1,19}$/.test(screenRef);
  function toggleStop(id: string) {
    setSelection(previous => {
      const ids = previous.place === screenRef ? previous.ids : [];
      return { place: screenRef, ids: ids.includes(id) ? ids.filter(value => value !== id) : [...ids, id] };
    });
  }
  function openTrip() {
    const stops: TripStop[] = [
      { id: screenRef, name: centerTitle, lang, latitude: center?.lat ?? null, longitude: center?.lng ?? null },
      ...selected.map(item => ({ id: item.id, name: item.title, lang, latitude: item.latitude, longitude: item.longitude })),
    ];
    setPlanner(previous => ({ place: screenRef, stops, version: (previous?.version ?? 0) + 1 }));
  }
  const listId = useId();
  const focusNextRow = useRef<number | null>(null);
  // CSS 의 넓은 화면 기준(64rem)과 같은 조건 — 넓으면 목록 칸이 스크롤되므로 자르지 않는다
  const wide = useMediaQuery('(min-width: 64rem)');
  const mapDivRef = useRef<HTMLDivElement | null>(null);
  const listRef = useRef<HTMLUListElement | null>(null);
  const mapRef = useRef<PlaceMap | null>(null);
  const camera = useRef<{ lat: number; lng: number; zoom: number } | null>(null);
  const restoreCamera = useRef(false);
  const markersRef = useRef<Map<string, MapPin>>(new Map());
  // 목록을 그 줄로 넘기는 것은 마커를 눌렀을 때만이다. 줄에 마우스를 올려 강조할 때도 넘기면 목록이 움직여
  // 커서 아래에 다른 줄이 오고, 그 줄이 또 강조돼 목록이 계속 흘러간다.
  const scrollToActive = useRef(false);

  const counts = useMemo(() => {
    const c: Record<ExploreKind, number> = { sight: 0, stay: 0, event: 0, food: 0, shopping: 0, amenity: 0 };
    items.forEach((i) => { c[i.kind] += 1; });
    return c;
  }, [items]);
  const selectedFilter = filter !== 'all' && counts[filter] === 0 ? 'all' : filter;
  const selectedFilterRef = useRef(selectedFilter);
  selectedFilterRef.current = selectedFilter;
  const visible = selectedFilter === 'all' ? items : items.filter((i) => i.kind === selectedFilter);
  const rows = wide ? visible : visible.slice(0, rowLimit);

  function selectFilter(next: ExploreKind | 'all') {
    setFilter(next);
    setRowLimit(NARROW_ROWS);
    setActiveId(null);
    if (listRef.current) listRef.current.scrollTop = 0;
  }

  useEffect(() => {
    if (focusNextRow.current == null) return;
    listRef.current?.querySelectorAll<HTMLAnchorElement>('a')[focusNextRow.current]?.focus();
    focusNextRow.current = null;
  }, [rowLimit]);

  const drawMap = showMap && center != null && !mapFailed;
  const retryFree = useRef(false);
  const mapIntent = useMapIntent();
  const mapNeeded = useMapNeeded(mapDivRef, drawMap && items.length > 0, mapIntent.requested);

  // 지도는 유지하고 항목이 바뀌면 아래 effect 에서 마커만 바꾼다.
  useEffect(() => {
    if (!drawMap || !mapNeeded || !center || !mapDivRef.current) return;
    const dispose = mountPlaceMap(mapDivRef.current, {
      lang, center: camera.current ?? center, zoom: camera.current?.zoom ?? MAX_ZOOM, embedded: true,
      freeOnly: retryFree.current,
      onReady: (map) => {
        mapRef.current = map;
        setMapReady(true);
      },
      onError: () => setMapFailed(true),
    });
    return () => {
      const view = mapRef.current?.view();
      if (view && mapRef.current) { camera.current = { lat: view.lat, lng: view.lng, zoom: mapRef.current.zoom() }; restoreCamera.current = true; }
      dispose();
      mapRef.current = null;
      setMapReady(false);
      markersRef.current = new Map();
    };
    // 제목은 툴팁일 뿐이라 바뀌어도 지도를 다시 그리지 않는다
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [drawMap, mapNeeded, lang]);

  useEffect(() => {
    const map = mapRef.current;
    if (!mapReady || !map || !center) return;
    markersRef.current.forEach((pin) => pin.remove());
    markersRef.current.clear();
    const self = map.addPin({ position: center, title: centerTitle, className: 'place-pin--drop is-active', box: 40, anchor: 'bottom', zIndex: Z.self });
    const currentFilter = selectedFilterRef.current;
    items.forEach((item) => {
      if (item.latitude == null || item.longitude == null) return;
      const marker = map.addPin({
        position: { lat: item.latitude, lng: item.longitude },
        title: item.title,
        text: String(item.number),
        className: pinClass(item.kind, false),
        zIndex: Z.pin,
        onClick: () => {
          scrollToActive.current = true;
          setRowLimit(items.length);
          setActiveId(item.id);
        },
      });
      marker.setVisible(currentFilter === 'all' || item.kind === currentFilter);
      markersRef.current.set(item.id, marker);
    });
    if (restoreCamera.current && camera.current) { map.setView(camera.current, camera.current.zoom); restoreCamera.current = false; }
    else fit(map, center, items, currentFilter);
    return () => { self.remove(); markersRef.current.forEach((pin) => pin.remove()); markersRef.current.clear(); };
  }, [mapReady, items, center?.lat, center?.lng, centerTitle]);

  // 칩 — 마커를 숨기고 보이는 것에 범위를 맞춘다(다시 조회하지 않는다)
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !center) return;
    items.forEach((item) => {
      markersRef.current.get(item.id)?.setVisible(selectedFilter === 'all' || item.kind === selectedFilter);
    });
    fit(map, center, items, selectedFilter);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedFilter]);

  // 강조 — 마커를 키우고, 마커를 눌렀으면 목록이 따로 스크롤되는 넓은 화면에서 그 줄을 보이게 한다
  useEffect(() => {
    items.forEach((item) => {
      const marker = markersRef.current.get(item.id);
      if (!marker) return;
      const on = item.id === activeId;
      marker.setClassName(pinClass(item.kind, on));
      marker.setZIndex(on ? Z.active : Z.pin);
    });
    if (!scrollToActive.current) return;
    scrollToActive.current = false;
    const list = listRef.current;
    if (!activeId || !list || list.scrollHeight <= list.clientHeight) return;
    const row = list.querySelector<HTMLElement>(`[data-explore-id="${CSS.escape(activeId)}"]`);
    if (row) list.scrollTo({ top: row.offsetTop - list.offsetTop - 8, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }, [activeId, items, mapReady]);

  if (items.length === 0) return null;

  return (
    <section
      className="place-explore"
      aria-label={T.title}
      data-place-section="explore"
      {...(sectionId ? { id: sectionId, tabIndex: -1 } : {})}
    >
      <h2 className="place-detail-info-title">{T.title}</h2>
      <div className="place-explore-body">
        {drawMap ? (
          <div className="place-map-frame">
            <div ref={mapDivRef} className="place-map place-explore-map" role="application" aria-label={`${centerTitle} ${T.mapAria}`} />
            <MapWaitHint onSelect={place => { if (place.id) { scrollToActive.current = true; setRowLimit(items.length); setActiveId(place.id); } }} places={[...(center ? [{ title: centerTitle, latitude: center.lat, longitude: center.lng, current: true }] : []), ...visible]} lang={lang} requested={mapIntent.requested} onRequest={mapIntent.request} />
          </div>
        ) : (
          <div className="place-map place-explore-map place-map-placeholder">{T.noMap}{mapFailed && <button type="button" className="place-btn" onClick={event => { if (!canRequestMap(event)) return; retryFree.current = true; setMapFailed(false); }}>{lang === 'ko' ? '지도 다시 불러오기' : 'Retry map'}</button>}</div>
        )}
        <div className="place-explore-side">
          <div className="place-explore-filters" role="group" aria-label={T.title}>
            <button type="button" className="place-explore-filter" aria-pressed={selectedFilter === 'all'} aria-controls={listId} onClick={() => selectFilter('all')}>
              {T.all} {items.length}
            </button>
            {KINDS.filter((k) => counts[k] > 0).map((k) => (
              <button
                type="button"
                key={k}
                className="place-explore-filter"
                data-kind={k}
                aria-pressed={selectedFilter === k}
                aria-controls={listId}
                onClick={() => selectFilter(k)}
              >
                <i aria-hidden className="place-explore-dot" data-kind={k} />
                {T.kind[k]} {counts[k]}
              </button>
            ))}
          </div>
          {canPlan && selected.length === 0 && <p className="nearby-plan-intro">{lang === 'ko' ? '들를 곳을 선택하면 내 일정에 함께 추가할 수 있습니다.' : 'Select nearby stops to add them to your trip together.'}</p>}
          <p className="nearby-distance-note">{lang === 'ko' ? '거리는 이 장소에서의 직선거리입니다.' : 'Distances are straight-line distances from this place.'}</p>
          <p role="status" aria-live="polite" aria-atomic="true">{T.count(rows.length, visible.length)}</p>
          <ul id={listId} ref={listRef} className="place-explore-list" aria-label={T.title}>
            {rows.map((item) => (
              <li
                key={item.id}
                data-explore-id={item.id}
                className="place-explore-row"
                data-active={item.id === activeId || undefined}
                onMouseEnter={() => setActiveId(item.id)}
                onFocus={() => setActiveId(item.id)}
              >
                <TrackedLink
                  className="place-explore-link"
                  to={attractionPath(lang, item.id)}
                  viewId={viewId}
                  item={trackedItem(item, screenRef)}
                >
                  <span className="place-explore-num" data-kind={item.kind} data-unmapped={item.latitude == null || undefined}>
                    {item.number}
                  </span>
                  {item.imageUrl ? (
                    <img className="place-explore-thumb" src={secureImageUrl(item.imageUrl)} alt="" loading="lazy" />
                  ) : (
                    <span className="place-explore-thumb place-card-img-empty" aria-hidden />
                  )}
                  <span className="place-explore-text">
                    <span className="place-explore-name">
                      {item.title}
                      {item.sameCategory && <span className="place-explore-tag">{T.same}</span>}
                    </span>
                    <span className="place-explore-sub">
                      {T.kind[item.kind]}
                      {item.category && item.kind !== 'sight' && item.kind !== 'food' ? ` · ${placeCategoryLabel(item.category, lang)}` : ''}
                      {item.kind === 'food' && item.source?.signatureDish?.trim() && <span> · {lang === 'ko' ? '대표 메뉴' : 'Signature dish'} · {item.source.signatureDish}</span>}
                    </span>
                    {item.kind === 'event' && item.source && <EventLine attraction={item.source} lang={lang} />}
                  </span>
                  {item.distanceMeters != null && (
                    <span className="place-explore-dist">{distanceLabel(item.distanceMeters)}</span>
                  )}
                </TrackedLink>
                {canPlan && <button type="button" className="nearby-stop-toggle" aria-pressed={selected.some(stop => stop.id === item.id)} aria-label={lang === 'ko' ? `${item.title}: 방문지 선택` : `Select ${item.title} as a stop`} onClick={() => toggleStop(item.id)}>{selected.some(stop => stop.id === item.id) ? (lang === 'ko' ? '선택됨' : 'Selected') : (lang === 'ko' ? '선택' : 'Select')}</button>}
              </li>
            ))}
          </ul>
          {rows.length < visible.length && (
            <button type="button" className="place-detail-more" aria-controls={listId} onClick={() => {
              focusNextRow.current = rows.length;
              setRowLimit((limit) => limit + NARROW_ROWS);
            }}>
              {T.more(Math.min(NARROW_ROWS, visible.length - rows.length))}
            </button>
          )}
        </div>
      </div>
      {canPlan && selected.length > 0 && (
        <div className="nearby-plan" aria-label={lang === 'ko' ? '선택한 방문지' : 'Selected stops'}>
          <div className="nearby-plan-heading">
            <strong aria-live="polite" aria-atomic="true">{lang === 'ko' ? `선택한 방문지 ${selected.length}곳` : `${selected.length} selected stops`}</strong>
            <button type="button" className="place-btn" onClick={() => { setSelection({ place: screenRef, ids: [] }); listRef.current?.querySelector<HTMLButtonElement>('button')?.focus(); }}>{lang === 'ko' ? '선택 초기화' : 'Clear selection'}</button>
          </div>
          <ol className="nearby-plan-stops">
            <li><span>{lang === 'ko' ? '출발' : 'Start'}</span> {centerTitle}</li>
            {selected.map(item => <li key={item.id}>{item.title}<button type="button" onClick={() => { toggleStop(item.id); listRef.current?.querySelector<HTMLButtonElement>('button')?.focus(); }} aria-label={lang === 'ko' ? `${item.title}: 선택 해제` : `Remove ${item.title}`}>×</button></li>)}
          </ol>
          <button type="button" className="kh-button nearby-plan-add" onClick={openTrip}>{lang === 'ko' ? '선택한 곳을 내 일정에 추가' : 'Add selected stops to my trip'}</button>
        </div>
      )}
      {planner?.place === screenRef && <div className="nearby-plan-editor"><TripPlanner key={planner.version} lang={lang} itinerary={planner.stops} autoOpen appendUnique /></div>}
    </section>
  );
}

function trackedItem(item: ExploreItem, screenRef: string): TrackedItem {
  return {
    entityType: 'ATTRACTION',
    entityId: item.id,
    screenType: 'ATTRACTION_DETAIL',
    screenRef,
    sectionId: item.sectionId,
    sectionIndex: item.sectionIndex,
    itemIndex: item.itemIndex,
  };
}

/** 이 장소와 맞출 마커가 다 들어오게 한다. 「전체」는 가까운 몇 곳만 — 먼 행사·편의시설이 지도를 끌어내지 않게. */
function fit(map: PlaceMap, center: { lat: number; lng: number }, items: ExploreItem[], filter: ExploreKind | 'all') {
  const plotted = items.filter((item) => item.latitude != null && item.longitude != null);
  // items 는 거리순이다 — 「전체」는 앞의 몇 곳, 종류를 고르면 그 종류 전부
  const targets = filter === 'all' ? plotted.slice(0, ALL_FIT_NEAREST) : plotted.filter((item) => item.kind === filter);
  map.fit([center, ...targets.map((item) => ({ lat: item.latitude!, lng: item.longitude! }))], 48, MAX_ZOOM);
}

export default function NearbyExplore(props: ComponentProps<typeof NearbyExploreContent>) {
  return <NearbyExploreContent key={props.screenRef} {...props} />;
}
