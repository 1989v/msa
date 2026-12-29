/**
 * 지도 제공자의 공통 계약. 지도를 쓰는 화면은 이 파일의 타입만 알고, 어느 제공자가 그리는지는 모른다.
 *
 * 제공자를 더하려면 MapEngine 하나를 구현해 mapGate.ts 에 등록한다. 요금이 붙는 제공자는 PaidMapEngine 으로 만들고
 * 서버의 PaidMapProvider 에 월 상한과 함께 올린다. 모양은 네이버 Maps v3 를 따른다.
 */
export type MapLang = 'ko' | 'en';
export type ScreenPoint = { x: number; y: number };
export type Padding = { top: number; right: number; bottom: number; left: number };

export interface SdkLatLng { lat(): number; lng(): number }
export interface SdkBounds { getNE(): SdkLatLng; getSW(): SdkLatLng }
export type SdkSize = { width: number; height: number };

export type SdkMapOptions = {
  center: SdkLatLng; zoom: number; size?: SdkSize;
  mapTypeControl?: boolean; scaleControl?: boolean; zoomControl?: boolean; zoomControlOptions?: { position: unknown; style?: unknown };
  draggable?: boolean; scrollWheel?: boolean; pinchZoom?: boolean; keyboardShortcuts?: boolean; disableDoubleClickZoom?: boolean;
  /** 네이버는 두 손가락으로 민 것도 두드리기로 세어 축소한다. */
  disableTwoFingerTapZoom?: boolean;
};
export interface SdkMap {
  /** 정수 줌 */
  getZoom(): number;
  setZoom(zoom: number, animate?: boolean): void;
  getCenter(): SdkLatLng;
  setCenter(center: SdkLatLng): void;
  getBounds(): SdkBounds;
  fitBounds(bounds: SdkBounds, options: Padding & { maxZoom?: number }): void;
  panTo(center: SdkLatLng): void;
  panBy(offset: ScreenPoint): void;
  setSize(size: SdkSize): void;
  destroy(): void;
}
export interface SdkOverlay { setMap(map: SdkMap | null): void }
export interface SdkMarker extends SdkOverlay {
  setPosition(position: SdkLatLng): void;
  setZIndex(zIndex: number): void;
  setVisible(visible: boolean): void;
}
export type SdkMarkerOptions = {
  map: SdkMap; position: SdkLatLng; title?: string; zIndex?: number; clickable?: boolean;
  icon: { content: HTMLElement; size?: SdkSize; anchor: ScreenPoint };
};
export type SdkStroke = { strokeColor: string; strokeWeight?: number; strokeOpacity?: number };
export type SdkFill = { fillColor: string; fillOpacity?: number };
export interface SdkInfoWindow {
  open(map: SdkMap, position: SdkLatLng): void;
  close(): void;
  getMap(): SdkMap | null;
  getContent(): HTMLElement | null;
  setContent(content: HTMLElement): void;
}
/** 지도: zoom_changed · bounds_changed · idle · dragend · click. 마커와 도형: click */
export type SdkEventName = 'zoom_changed' | 'bounds_changed' | 'idle' | 'dragend' | 'click';

export interface MapSdk {
  LatLng: new (latitude: number, longitude: number) => SdkLatLng;
  LatLngBounds: new (sw: SdkLatLng, ne: SdkLatLng) => SdkBounds;
  Point: new (x: number, y: number) => ScreenPoint;
  Size: new (width: number, height: number) => SdkSize;
  Map: new (host: HTMLElement, options: SdkMapOptions) => SdkMap;
  Marker: new (options: SdkMarkerOptions) => SdkMarker;
  Polygon: new (options: { map: SdkMap; paths: SdkLatLng[] } & SdkStroke & SdkFill) => SdkOverlay;
  Polyline: new (options: { map: SdkMap; path: SdkLatLng[] } & SdkStroke) => SdkOverlay;
  Circle: new (options: { map: SdkMap; center: SdkLatLng; radius: number } & SdkStroke & SdkFill) => SdkOverlay;
  InfoWindow: new (options: { content: HTMLElement; pixelOffset: ScreenPoint; borderWidth?: number; backgroundColor?: string; disableAnchor?: boolean }) => SdkInfoWindow;
  Position: { BOTTOM_RIGHT: unknown };
  ZoomControlStyle: { SMALL: unknown };
  Event: {
    /** 옮기는 함수를 부르면 그 호출 안에서 zoom_changed 가 온다 */
    addListener(target: SdkMap | SdkOverlay, name: SdkEventName, listener: () => void): unknown;
    removeListener(handle: unknown): void;
    clearInstanceListeners(target: SdkMap | SdkOverlay): void;
    trigger(target: SdkMap, name: 'resize'): void;
  };
}

export interface MapEngine {
  /** 지도 하나를 띄울 SDK. 띄울 수 없으면 실패한다 */
  load(lang: MapLang): Promise<MapSdk>;
}

declare const issued: unique symbol;
/** 서버가 이번 달 사용량에 더하고 내준 허가. 만드는 곳은 mapGate.ts 하나다. */
export type PaidMapPermit = { readonly [issued]: true };

export interface PaidMapEngine {
  /** 허가 하나로 지도 하나를 띄운다 */
  load(lang: MapLang, permit: PaidMapPermit, signal?: AbortSignal): Promise<MapSdk>;
  /** 제공자가 이 페이지를 거절했는가 — 그러면 허가도 묻지 않는다 */
  rejected(): boolean;
  /** 이미 띄운 지도까지 거절됐을 때 알린다 */
  onRejected(listener: () => void): () => void;
}
