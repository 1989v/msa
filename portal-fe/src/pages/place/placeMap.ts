/* eslint-disable @typescript-eslint/no-explicit-any -- 네이버 지도 SDK 타입을 들이지 않는다 */
import { NAVER_MAP_KEY_ID } from '../../seo/copy.mjs';
import { radiusFromBounds } from './googleMaps';
import { loadNaverMaps, registerNaverAuthFailure } from './naverMaps';
import './placeMap.css';

/**
 * 관광지 · 카페 지도가 함께 쓰는 네이버 지도의 얇은 층.
 *
 * 핀은 HTML 이라 색 · 크기 · 강조를 CSS 토큰으로 정한다(placeMap.css). 지도 SDK 는 자리만 잡는다.
 */
export type LatLng = { lat: number; lng: number };

export type PinOptions = {
  position: LatLng;
  title: string;
  /** placeMap.css 의 모양 클래스 — drop · dot · count · small · halo */
  className: string;
  text?: string;
  /** 누를 수 있는 상자 한 변(px) */
  box?: number;
  /** 좌표에 닿는 곳 — 물방울 핀은 아래 끝, 원은 가운데 */
  anchor?: 'center' | 'bottom';
  zIndex?: number;
  onClick?: () => void;
};

export type MapPin = {
  setClassName: (className: string) => void;
  setText: (text: string) => void;
  setPosition: (position: LatLng) => void;
  setZIndex: (zIndex: number) => void;
  setVisible: (visible: boolean) => void;
  remove: () => void;
};

export type PlaceMap = {
  zoom: () => number;
  setView: (center: LatLng, zoom: number) => void;
  /** 가운데를 옮긴다. animate 가 false 면 바로 옮긴다 */
  moveTo: (center: LatLng, animate: boolean) => void;
  /** 점이 모두 들어오게 맞춘다. maxZoom 보다 더 당기지 않는다 */
  fit: (points: LatLng[], padding: number, maxZoom: number) => void;
  /** 지금 화면의 가운데와 모서리까지 거리(km) */
  view: () => (LatLng & { radiusKm: number }) | null;
  on: (event: 'idle' | 'zoom_changed', listener: () => void) => () => void;
  /** 사람이 끌거나 확대했을 때만 — 위 함수로 옮긴 것은 알리지 않는다 */
  onUserMove: (listener: () => void) => () => void;
  addPin: (options: PinOptions) => MapPin;
};

type MountOptions = {
  lang: 'ko' | 'en';
  center: LatLng;
  zoom: number;
  /**
   * 글 사이에 낀 지도. 한 손가락 스크롤과 마우스 휠은 페이지에 넘기고, 두 손가락으로 지도를 움직인다.
   */
  embedded?: boolean;
  onReady: (map: PlaceMap) => void;
  onError: () => void;
};

/** 키가 비어 있으면 지도 없이 목록만 보여 준다. */
export const placeMapEnabled = (): boolean => Boolean(NAVER_MAP_KEY_ID);

/** 한 번 누르면 SDK 와 버튼이 차례로 알려 온다 — 이 시간 안의 두 번째는 같은 누름이다. */
const SAME_PRESS_MS = 300;

/**
 * 핀의 누르는 상자는 그림보다 커서 이웃 핀의 그림을 덮는다. 위에 놓인 핀이 아니라 누른 자리에서 그림이 가장 가까운 핀을 고른다.
 */
function createPressResolver(host: HTMLElement) {
  const presses = new Map<HTMLElement, () => void>();
  let point: { x: number; y: number } | null = null;
  let last = -Infinity;
  const remember = (event: PointerEvent) => { point = { x: event.clientX, y: event.clientY }; };
  const listen = { capture: true, passive: true };
  host.addEventListener('pointerdown', remember, listen);
  const nearest = (pressed: HTMLElement, { x, y }: { x: number; y: number }) => {
    const distanceTo = (pin: HTMLElement) => {
      const mark = (pin.firstElementChild ?? pin).getBoundingClientRect();
      return Math.hypot(mark.left + mark.width / 2 - x, mark.top + mark.height / 2 - y);
    };
    // 자리가 같으면 그림이 보이는 맨 위 핀을 그대로 둔다
    let best = pressed; let bestDistance = distanceTo(pressed) - 1;
    for (const pin of presses.keys()) {
      const box = pin.getBoundingClientRect();
      if (box.width === 0 || x < box.left || x > box.right || y < box.top || y > box.bottom) continue;
      const distance = distanceTo(pin);
      if (distance < bestDistance) { best = pin; bestDistance = distance; }
    }
    return best;
  };
  return {
    add: (pin: HTMLElement, onPress: () => void) => { presses.set(pin, onPress); },
    remove: (pin: HTMLElement) => { presses.delete(pin); },
    press: (pressed: HTMLElement) => {
      const now = performance.now();
      if (now - last < SAME_PRESS_MS) return;
      last = now;
      const target = point ? nearest(pressed, point) : pressed;
      point = null;
      presses.get(target)?.();
    },
    dispose: () => host.removeEventListener('pointerdown', remember, listen),
  };
}

function wrap(sdk: any, map: any, presses: ReturnType<typeof createPressResolver>): PlaceMap {
  const at = (p: LatLng) => new sdk.LatLng(p.lat, p.lng);
  // 이 층이 옮길 때의 zoom_changed 는 호출 안에서 바로 온다 — 그동안 온 것은 사람이 움직인 게 아니다
  let own = false;
  const quietly = (move: () => void) => { own = true; try { move(); } finally { own = false; } };
  const on = (event: string, listener: () => void) => {
    const handle = sdk.Event.addListener(map, event, listener);
    return () => sdk.Event.removeListener(handle);
  };
  const setView = (center: LatLng, zoom: number) => quietly(() => { map.setCenter(at(center)); map.setZoom(zoom, false); });
  return {
    zoom: () => map.getZoom(),
    setView,
    moveTo: (center, animate) => quietly(() => { if (animate) map.panTo(at(center)); else map.setCenter(at(center)); }),
    fit: (points, padding, maxZoom) => {
      if (points.length === 0) return;
      const lats = points.map((p) => p.lat); const lngs = points.map((p) => p.lng);
      const sw = { lat: Math.min(...lats), lng: Math.min(...lngs) }; const ne = { lat: Math.max(...lats), lng: Math.max(...lngs) };
      if (sw.lat === ne.lat && sw.lng === ne.lng) { setView(sw, maxZoom); return; }
      quietly(() => map.fitBounds(new sdk.LatLngBounds(at(sw), at(ne)), { top: padding, right: padding, bottom: padding, left: padding, maxZoom }));
    },
    view: () => {
      const center = map.getCenter(); const corner = map.getBounds()?.getNE();
      if (!center || !corner) return null;
      const c = { lat: center.lat(), lng: center.lng() };
      return { ...c, radiusKm: radiusFromBounds(c, { lat: corner.lat(), lng: corner.lng() }) };
    },
    on,
    onUserMove: (listener) => {
      const offDrag = on('dragend', listener);
      const offZoom = on('zoom_changed', () => { if (!own) listener(); });
      return () => { offDrag(); offZoom(); };
    },
    addPin: ({ position, title, className, text = '', box = 32, anchor = 'center', zIndex = 1, onClick }) => {
      const element = document.createElement(onClick ? 'button' : 'span');
      if (element instanceof HTMLButtonElement) {
        element.type = 'button';
        // 같은 곳이 모두 목록에 있다 — 핀 수십 개를 탭 순서에 넣지 않는다
        element.tabIndex = -1;
        element.setAttribute('aria-label', title);
      } else element.setAttribute('aria-hidden', 'true');
      element.style.width = element.style.height = `${box}px`;
      const mark = document.createElement('span'); mark.className = 'place-pin-mark'; mark.textContent = text;
      element.appendChild(mark);
      const setClassName = (next: string) => { element.className = `place-pin ${next}`; };
      setClassName(className);
      const marker = new sdk.Marker({
        map, position: at(position), title, zIndex, clickable: Boolean(onClick),
        icon: { content: element, size: { width: box, height: box }, anchor: { x: box / 2, y: anchor === 'bottom' ? box : box / 2 } },
      });
      if (onClick) {
        presses.add(element, onClick);
        const press = () => presses.press(element);
        element.onclick = press;
        sdk.Event.addListener(marker, 'click', press);
      }
      return {
        setClassName,
        setText: (next) => { mark.textContent = next; },
        setPosition: (next) => marker.setPosition(at(next)),
        setZIndex: (next) => marker.setZIndex(next),
        setVisible: (visible) => marker.setVisible(visible),
        remove: () => { presses.remove(element); sdk.Event.clearInstanceListeners?.(marker); marker.setMap(null); },
      };
    },
  };
}

const TWO_FINGER_HINT = { ko: '지도를 움직이려면 두 손가락을 사용하세요', en: 'Use two fingers to move the map' } as const;
const HINT_MS = 900;

/** 두 손가락일 때만 지도를 끈다. 한 손가락으로 끌면 페이지가 스크롤되고 안내가 잠깐 보인다. */
function moveWithTwoFingers(host: HTMLElement, map: any, lang: 'ko' | 'en'): () => void {
  const hint = document.createElement('p');
  hint.className = 'place-map-touch-hint'; hint.textContent = TWO_FINGER_HINT[lang]; hint.setAttribute('aria-hidden', 'true');
  host.appendChild(hint);
  let timer: ReturnType<typeof setTimeout> | undefined;
  const start = (event: TouchEvent) => { map.setOptions('draggable', event.touches.length > 1); if (event.touches.length > 1) hint.classList.remove('is-shown'); };
  const move = (event: TouchEvent) => {
    if (event.touches.length !== 1) return;
    hint.classList.add('is-shown');
    clearTimeout(timer); timer = setTimeout(() => hint.classList.remove('is-shown'), HINT_MS);
  };
  const listen = { capture: true, passive: true };
  host.addEventListener('touchstart', start, listen); host.addEventListener('touchmove', move, listen);
  return () => {
    clearTimeout(timer); hint.remove();
    host.removeEventListener('touchstart', start, listen); host.removeEventListener('touchmove', move, listen);
  };
}

/** 지도를 띄우고 정리 함수를 돌려준다. SDK 를 못 받거나 키 인증이 안 되면 onError 를 한 번 부른다. */
export function mountPlaceMap(host: HTMLElement, options: MountOptions): () => void {
  let disposed = false; let failed = false; let map: any; let observer: ResizeObserver | undefined;
  let releaseTouch: (() => void) | undefined; let presses: ReturnType<typeof createPressResolver> | undefined;
  const fail = () => { if (disposed || failed) return; failed = true; options.onError(); };
  const unregister = registerNaverAuthFailure(fail);
  loadNaverMaps(NAVER_MAP_KEY_ID, options.lang).then((sdk) => {
    if (disposed || failed) return;
    const canObserve = typeof ResizeObserver !== 'undefined';
    const create = () => {
      if (map || disposed || failed) return;
      // 크기가 0 인 채로 만들면 기본 크기로 굳는다 — 보이게 된 뒤에 만든다
      const box = host.getBoundingClientRect(); const sized = box.width >= 1 && box.height >= 1;
      if (!sized && canObserve) return;
      const touch = window.matchMedia?.('(pointer: coarse)').matches ?? false;
      map = new sdk.Map(host, {
        center: new sdk.LatLng(options.center.lat, options.center.lng), zoom: options.zoom,
        ...(sized && sdk.Size ? { size: new sdk.Size(Math.round(box.width), Math.round(box.height)) } : {}),
        mapTypeControl: false, scaleControl: true, zoomControl: true,
        ...(sdk.Position ? { zoomControlOptions: { position: sdk.Position.BOTTOM_RIGHT, style: sdk.ZoomControlStyle?.SMALL } } : {}),
        ...(options.embedded ? { scrollWheel: false, draggable: !touch } : {}),
      });
      if (options.embedded && touch) releaseTouch = moveWithTwoFingers(host, map, options.lang);
      presses = createPressResolver(host);
      options.onReady(wrap(sdk, map, presses));
    };
    if (canObserve) {
      observer = new ResizeObserver(() => {
        if (!map) { create(); return; }
        const box = host.getBoundingClientRect();
        if (box.width > 0 && box.height > 0 && sdk.Size) map.setSize(new sdk.Size(Math.round(box.width), Math.round(box.height)));
      });
      observer.observe(host);
    }
    create();
  }).catch(fail);
  return () => {
    disposed = true; unregister(); observer?.disconnect(); releaseTouch?.(); presses?.dispose();
    map?.destroy();
  };
}

/** 웹 메르카토르 화면 좌표(px) — 줌 [zoom] 에서 두 점이 화면에서 얼마나 떨어져 있는지 재는 데 쓴다. */
function pixel({ lat, lng }: LatLng, zoom: number) {
  const scale = 256 * 2 ** zoom; const sin = Math.sin(lat * Math.PI / 180);
  return { x: (lng + 180) / 360 * scale, y: (0.5 - Math.log((1 + sin) / (1 - sin)) / (4 * Math.PI)) * scale };
}

/** 화면에서 [radius]px 안에 모인 것끼리 묶는다. 앞에 온 항목이 묶음의 중심이 된다. */
export function groupByScreen<T extends { position: LatLng }>(items: T[], zoom: number, radius: number): T[][] {
  const groups: { x: number; y: number; members: T[] }[] = [];
  for (const item of items) {
    const p = pixel(item.position, zoom);
    const near = groups.find((g) => Math.hypot(g.x - p.x, g.y - p.y) <= radius);
    if (near) near.members.push(item); else groups.push({ ...p, members: [item] });
  }
  return groups.map((g) => g.members);
}

export type ClusterItem = { id: string; position: LatLng; pin: MapPin };

/** 묶음 원의 지름(px) 안쪽으로 겹치지 않는 거리 */
const CLUSTER_RADIUS = 44;

/** 줌에 따라 가까운 핀을 수가 적힌 원 하나로 묶는다. 묶인 핀은 숨기고, 확대해 풀리면 다시 보인다. */
export function createPinClusterer(map: PlaceMap, options: {
  /** 이 줌보다 가까우면 묶지 않는다 */
  maxZoom?: number;
  title: (count: number) => string;
  onClick: (items: ClusterItem[]) => void;
}) {
  let items: ClusterItem[] = []; let alone: string | null = null; let circles: MapPin[] = []; let drawnZoom = NaN;
  const clearCircles = () => { circles.forEach((circle) => circle.remove()); circles = []; };
  const draw = () => {
    clearCircles(); drawnZoom = map.zoom();
    const grouped = items.filter((item) => item.id !== alone);
    const groups = drawnZoom > (options.maxZoom ?? Infinity) ? grouped.map((item) => [item]) : groupByScreen(grouped, drawnZoom, CLUSTER_RADIUS);
    items.forEach((item) => { if (item.id === alone) item.pin.setVisible(true); });
    for (const members of groups) {
      members.forEach((member) => member.pin.setVisible(members.length === 1));
      if (members.length === 1) continue;
      circles.push(map.addPin({
        position: { lat: members.reduce((sum, m) => sum + m.position.lat, 0) / members.length, lng: members.reduce((sum, m) => sum + m.position.lng, 0) / members.length },
        title: options.title(members.length), text: String(members.length), box: 40,
        className: members.length < 10 ? 'place-pin--count' : 'place-pin--count is-large',
        zIndex: 500 + members.length, onClick: () => options.onClick(members),
      }));
    }
  };
  const off = map.on('zoom_changed', () => { if (map.zoom() !== drawnZoom) draw(); });
  return {
    /** [aloneId] 는 묶지 않고 늘 보인다(고른 곳) */
    set: (next: ClusterItem[], aloneId: string | null = null) => { items = next; alone = aloneId; draw(); },
    destroy: () => { off(); clearCircles(); items = []; },
  };
}
