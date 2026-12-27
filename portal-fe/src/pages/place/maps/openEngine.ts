import { AttributionControl, Map as GlMap, Marker as GlMarker, NavigationControl, ScaleControl, setWorkerUrl, type ExpressionSpecification, type StyleSpecification } from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
import type { MapEngine, MapLang, MapSdk, Padding, ScreenPoint, SdkBounds, SdkFill, SdkInfoWindow, SdkLatLng, SdkMap, SdkMapOptions, SdkMarker, SdkMarkerOptions, SdkOverlay, SdkStroke } from './mapEngine';

/**
 * 호출 수 제한과 요금이 없는 지도(OpenFreeMap 타일 + MapLibre). 유료 지도를 못 쓸 때 띄운다.
 * 옮기는 호출은 움직임 없이 바로 끝낸다. 옮기는 중에 다음 호출이 오면 앞의 자리를 잃기 때문이다.
 */
const STYLE_URL = 'https://tiles.openfreemap.org/styles/liberty';
const STYLE_TIMEOUT_MS = 8000;
/** 같은 축척에서 MapLibre 의 줌은 네이버보다 1 작다(타일 512px). */
const ZOOM_OFFSET = 1;
const MAX_ZOOM = 21;
const LABELS: Record<MapLang, ExpressionSpecification> = {
  ko: ['coalesce', ['get', 'name:ko'], ['get', 'name']],
  en: ['coalesce', ['get', 'name:en'], ['get', 'name:latin'], ['get', 'name']],
};
const UI_TEXT = {
  ko: { 'Map.Title': '지도', 'NavigationControl.ZoomIn': '확대', 'NavigationControl.ZoomOut': '축소', 'AttributionControl.ToggleAttribution': '지도 출처 보기' },
  en: {},
} as const;

type Handler = () => void;
type Handle = { target: object; name: string; run: Handler };
const listeners = new WeakMap<object, Map<string, Set<Handler>>>();
const emit = (target: object, name: string) => [...(listeners.get(target)?.get(name) ?? [])].forEach((run) => run());

const MapEvent: MapSdk['Event'] = {
  addListener(target, name, run): Handle {
    const byName = listeners.get(target) ?? new Map<string, Set<Handler>>();
    listeners.set(target, byName);
    byName.set(name, (byName.get(name) ?? new Set()).add(run));
    return { target, name, run };
  },
  removeListener(handle) { const { target, name, run } = handle as Handle; listeners.get(target)?.get(name)?.delete(run); },
  clearInstanceListeners(target) { listeners.delete(target); },
  trigger(target) { glOf(target).resize(); },
};

class LatLng {
  readonly y: number; readonly x: number;
  constructor(latitude: number, longitude: number) { this.y = latitude; this.x = longitude; }
  lat() { return this.y; }
  lng() { return this.x; }
}
class LatLngBounds {
  readonly sw: SdkLatLng; readonly ne: SdkLatLng;
  constructor(sw: SdkLatLng, ne: SdkLatLng) { this.sw = sw; this.ne = ne; }
  getSW() { return this.sw; }
  getNE() { return this.ne; }
}
class Point { readonly x: number; readonly y: number; constructor(x: number, y: number) { this.x = x; this.y = y; } }
class Size { readonly width: number; readonly height: number; constructor(width: number, height: number) { this.width = width; this.height = height; } }

class OpenMap implements SdkMap {
  readonly gl: GlMap;
  private readonly frame: HTMLElement;
  private readonly host: HTMLElement;
  private zoom: number;
  private idleTimer: ReturnType<typeof setTimeout> | undefined;
  private styled = false;
  private readonly whenStyled = new Set<() => void>();

  constructor(host: HTMLElement, style: StyleSpecification, lang: MapLang, options: SdkMapOptions) {
    this.host = host;
    // MapLibre 는 받은 상자의 글꼴과 배치를 바꾼다 — 화면의 상자 대신 안쪽 상자를 준다
    this.frame = document.createElement('div');
    Object.assign(this.frame.style, { position: 'absolute', inset: '0', isolation: 'isolate' });
    if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
    host.appendChild(this.frame);
    this.zoom = options.zoom;
    this.gl = new GlMap({
      container: this.frame, style, locale: UI_TEXT[lang],
      center: [options.center.lng(), options.center.lat()], zoom: options.zoom - ZOOM_OFFSET, maxZoom: MAX_ZOOM - ZOOM_OFFSET,
      dragRotate: false, pitchWithRotate: false, touchPitch: false, trackResize: false, attributionControl: false,
      dragPan: options.draggable !== false, scrollZoom: options.scrollWheel !== false, touchZoomRotate: options.pinchZoom !== false,
      keyboard: options.keyboardShortcuts !== false, doubleClickZoom: options.disableDoubleClickZoom !== true,
    });
    this.gl.touchZoomRotate.disableRotation();
    this.gl.keyboard.disableRotation();
    const container = this.gl.getCanvasContainer();
    container.style.isolation = 'isolate';
    // 끌 수 없는 채로 만든 지도는 한 손가락 스크롤을 늘 페이지에 넘긴다
    if (options.draggable === false) container.style.touchAction = 'pan-x pan-y';
    this.gl.addControl(new AttributionControl({ compact: true }), 'bottom-left');
    if (options.scaleControl) this.gl.addControl(new ScaleControl({ maxWidth: 80 }), 'bottom-right');
    if (options.zoomControl) this.gl.addControl(new NavigationControl({ showCompass: false }), 'bottom-right');
    this.gl.on('zoom', () => {
      const next = this.getZoom();
      if (next === this.zoom) return;
      this.zoom = next;
      emit(this, 'zoom_changed');
    });
    this.gl.on('move', () => emit(this, 'bounds_changed'));
    this.gl.on('moveend', () => { clearTimeout(this.idleTimer); this.idleTimer = setTimeout(() => emit(this, 'idle')); });
    this.gl.on('dragend', () => emit(this, 'dragend'));
    // 핀과 정보 창도 지도 상자 안에 있다 — 지도 바닥을 눌렀을 때만 알리고, 핀을 이어 누른 것은 두 번 두드리기로 세지 않는다
    const onFloor = (event: Event) => event.target === this.gl.getCanvas();
    this.gl.on('click', ({ originalEvent }) => { if (onFloor(originalEvent)) emit(this, 'click'); });
    this.frame.addEventListener('dblclick', (event) => { if (!onFloor(event)) event.stopPropagation(); }, true);
    this.frame.addEventListener('click', (event) => {
      const zoomByTaps = this.gl.doubleClickZoom;
      // 껐다 켜면 세던 두드림을 잊는다
      if (!onFloor(event) && zoomByTaps.isEnabled()) { zoomByTaps.disable(); zoomByTaps.enable(); }
    }, true);
    this.gl.on('style.load', () => { this.styled = true; this.whenStyled.forEach((run) => run()); this.whenStyled.clear(); });
  }

  /** 도형은 스타일이 준비된 뒤에만 얹을 수 있다. 돌려준 함수로 취소한다. */
  afterStyle(run: () => void): () => void {
    if (this.styled) { run(); return () => {}; }
    this.whenStyled.add(run);
    return () => { this.whenStyled.delete(run); };
  }

  getZoom() { return Math.round(this.gl.getZoom() + ZOOM_OFFSET); }
  setZoom(zoom: number) { this.gl.jumpTo({ zoom: zoom - ZOOM_OFFSET }); }
  getCenter() { const { lat, lng } = this.gl.getCenter(); return new LatLng(lat, lng); }
  setCenter(center: SdkLatLng) { this.gl.jumpTo({ center: [center.lng(), center.lat()] }); }
  panTo(center: SdkLatLng) { this.setCenter(center); }
  panBy({ x, y }: ScreenPoint) { this.gl.panBy([x, y], { duration: 0 }); }
  getBounds() {
    const bounds = this.gl.getBounds();
    return new LatLngBounds(new LatLng(bounds.getSouth(), bounds.getWest()), new LatLng(bounds.getNorth(), bounds.getEast()));
  }
  fitBounds(bounds: SdkBounds, { maxZoom = MAX_ZOOM, ...padding }: Padding & { maxZoom?: number }) {
    const sw = bounds.getSW(); const ne = bounds.getNE();
    const camera = this.gl.cameraForBounds([[sw.lng(), sw.lat()], [ne.lng(), ne.lat()]], { padding });
    if (!camera?.center || camera.zoom == null) return;
    // 줌을 정수로 내려 모두 들어오게 한다
    this.gl.jumpTo({ center: camera.center, zoom: Math.min(Math.floor(camera.zoom + ZOOM_OFFSET), maxZoom) - ZOOM_OFFSET });
  }
  setSize() { this.gl.resize(); }
  destroy() {
    clearTimeout(this.idleTimer);
    listeners.delete(this); this.whenStyled.clear();
    this.gl.remove(); this.frame.remove(); this.host.style.position = '';
  }
}

/** 이 엔진이 만든 지도만 받는다 — 계약의 SdkMap 에서 MapLibre 지도를 꺼낸다. */
function openMap(map: SdkMap): OpenMap { if (map instanceof OpenMap) return map; throw new Error('Map from another engine'); }
const glOf = (map: SdkMap) => openMap(map).gl;

class OpenMarker implements SdkMarker {
  private readonly box = document.createElement('div');
  private readonly marker: GlMarker;
  constructor({ map, position, title, zIndex, icon }: SdkMarkerOptions) {
    this.box.style.display = 'flex';
    this.box.setAttribute('role', 'presentation');
    if (title) this.box.title = title;
    if (zIndex != null) this.setZIndex(zIndex);
    this.box.appendChild(icon.content);
    // 핀 버튼에 직접 건 onclick 이 있으면 그쪽이 이미 받았다
    this.box.addEventListener('click', () => { if (!icon.content.onclick) emit(this, 'click'); });
    this.marker = new GlMarker({ element: this.box, anchor: 'top-left', offset: [-icon.anchor.x, -icon.anchor.y] })
      .setLngLat([position.lng(), position.lat()]).addTo(glOf(map));
  }
  setMap(map: SdkMap | null) { if (map) this.marker.addTo(glOf(map)); else this.marker.remove(); }
  setPosition(position: SdkLatLng) { this.marker.setLngLat([position.lng(), position.lat()]); }
  setZIndex(zIndex: number) { this.box.style.zIndex = String(zIndex); }
  setVisible(visible: boolean) { this.box.style.display = visible ? 'flex' : 'none'; }
}

/** CSS 색(color-mix 포함)을 지도가 읽는 rgba 로 바꾼다. */
function rgba(color: string): string {
  const pen = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  if (!pen) return color;
  pen.fillStyle = color; pen.fillRect(0, 0, 1, 1);
  const [r, g, b, a] = pen.getImageData(0, 0, 1, 1).data;
  return `rgba(${r},${g},${b},${a / 255})`;
}

type Geometry = { type: 'Polygon'; coordinates: [number, number][][] } | { type: 'LineString'; coordinates: [number, number][] };
let shapeCount = 0;

/** 지도 위 도형 하나 — 바탕 지도의 글자 아래에 깐다. */
class Shape implements SdkOverlay {
  private readonly id = `shape-${++shapeCount}`;
  private readonly click = () => emit(this, 'click');
  private readonly cancel: () => void;
  private gl: GlMap | null;
  constructor(map: SdkMap, geometry: Geometry, stroke: SdkStroke, fill?: SdkFill) {
    const { id, click } = this; const gl = glOf(map); this.gl = gl;
    this.cancel = openMap(map).afterStyle(() => {
      const below = gl.getStyle().layers.find((layer) => layer.type === 'symbol')?.id;
      gl.addSource(id, { type: 'geojson', data: { type: 'Feature', properties: {}, geometry } });
      if (fill) gl.addLayer({ id: `${id}-fill`, type: 'fill', source: id, paint: { 'fill-color': rgba(fill.fillColor), 'fill-opacity': fill.fillOpacity ?? 1 } }, below);
      gl.addLayer({ id: `${id}-line`, type: 'line', source: id, layout: { 'line-join': 'round', 'line-cap': 'round' },
        paint: { 'line-color': rgba(stroke.strokeColor), 'line-width': stroke.strokeWeight ?? 1, 'line-opacity': stroke.strokeOpacity ?? 1 } }, below);
      gl.on('click', fill ? `${id}-fill` : `${id}-line`, click);
    });
  }
  setMap() {
    const { gl, id, click } = this;
    if (!gl) return;
    this.gl = null; this.cancel();
    [`${id}-fill`, `${id}-line`].forEach((layer) => { gl.off('click', layer, click); if (gl.getLayer(layer)) gl.removeLayer(layer); });
    if (gl.getSource(id)) gl.removeSource(id);
  }
}
const lngLat = (point: SdkLatLng): [number, number] => [point.lng(), point.lat()];
const closed = (ring: [number, number][]) => (ring.length ? [...ring, ring[0]] : ring);

class Polygon extends Shape {
  constructor({ map, paths, ...paint }: { map: SdkMap; paths: SdkLatLng[] } & SdkStroke & SdkFill) {
    super(map, { type: 'Polygon', coordinates: [closed(paths.map(lngLat))] }, paint, paint);
  }
}
class Polyline extends Shape {
  constructor({ map, path, ...paint }: { map: SdkMap; path: SdkLatLng[] } & SdkStroke) {
    super(map, { type: 'LineString', coordinates: path.map(lngLat) }, paint);
  }
}

const METERS_PER_DEGREE = 111_320;
/** 반지름(m)을 실제 거리로 그린다 — 지도의 원 레이어는 화면 px 라 확대하면 어긋난다. */
class Circle extends Shape {
  constructor({ map, center, radius, ...paint }: { map: SdkMap; center: SdkLatLng; radius: number } & SdkStroke & SdkFill) {
    const ring = Array.from({ length: 64 }, (_, step): [number, number] => {
      const angle = step / 64 * 2 * Math.PI;
      return [center.lng() + radius * Math.cos(angle) / (METERS_PER_DEGREE * Math.cos(center.lat() * Math.PI / 180)), center.lat() + radius * Math.sin(angle) / METERS_PER_DEGREE];
    });
    super(map, { type: 'Polygon', coordinates: [closed(ring)] }, paint, paint);
  }
}

class InfoWindow implements SdkInfoWindow {
  private readonly box = document.createElement('div');
  private readonly marker: GlMarker;
  private content: HTMLElement;
  private map: SdkMap | null = null;
  constructor({ content, pixelOffset }: { content: HTMLElement; pixelOffset: ScreenPoint }) {
    this.content = content;
    this.box.style.zIndex = '1000'; this.box.style.cursor = 'auto';
    this.box.setAttribute('role', 'presentation');
    this.box.appendChild(content);
    this.marker = new GlMarker({ element: this.box, anchor: 'bottom', offset: [pixelOffset.x, pixelOffset.y] });
  }
  open(map: SdkMap, position: SdkLatLng) { this.map = map; this.marker.setLngLat([position.lng(), position.lat()]).addTo(glOf(map)); }
  close() { this.map = null; this.marker.remove(); }
  getMap() { return this.map; }
  getContent() { return this.content; }
  setContent(content: HTMLElement) { this.content = content; this.box.replaceChildren(content); }
}

const HIDDEN_LAYERS = new Set(['poi_r20', 'poi_r7', 'poi_r1']);
const styles = new Map<MapLang, Promise<StyleSpecification>>();
/** 바탕 지도 스타일. 지명은 화면 언어로 바꾸고, 핀을 덮는 가게와 버스 정류장 이름은 뺀다(역은 남긴다). */
function loadStyle(lang: MapLang): Promise<StyleSpecification> {
  const loading = styles.get(lang) ?? fetch(STYLE_URL, { signal: AbortSignal.timeout(STYLE_TIMEOUT_MS) }).then(async (response) => {
    if (!response.ok) throw new Error(`Map style ${response.status}`);
    const style = await response.json() as StyleSpecification;
    style.layers = style.layers.filter((layer) => !HIDDEN_LAYERS.has(layer.id));
    for (const layer of style.layers) {
      if (layer.id === 'poi_transit' && layer.type === 'symbol') layer.filter = ['all', layer.filter as ExpressionSpecification, ['!=', ['get', 'class'], 'bus']];
      if (layer.type === 'symbol' && JSON.stringify(layer.layout?.['text-field'] ?? '').includes('name')) layer.layout!['text-field'] = LABELS[lang];
    }
    return style;
  });
  styles.set(lang, loading);
  loading.catch(() => styles.delete(lang));
  return loading;
}

export const openEngine: MapEngine = {
  /** 타일 서버나 그래픽 가속을 쓸 수 없으면 실패한다 — 빈 상자를 띄우지 않는다. */
  async load(lang) {
    if (!document.createElement('canvas').getContext('webgl2')) throw new Error('WebGL2 unavailable');
    setWorkerUrl(workerUrl);
    const style = await loadStyle(lang);
    return {
      LatLng, LatLngBounds, Point, Size, Polygon, Polyline, Circle, InfoWindow,
      Marker: OpenMarker, Event: MapEvent, Position: { BOTTOM_RIGHT: 'bottom-right' }, ZoomControlStyle: { SMALL: 'small' },
      Map: class extends OpenMap { constructor(host: HTMLElement, options: SdkMapOptions) { super(host, style, lang, options); } },
    };
  },
};
