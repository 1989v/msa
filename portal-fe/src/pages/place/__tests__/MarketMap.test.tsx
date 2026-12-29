import { useState } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { MarketResponse, MarketStore } from '../../../api/marketApi';
import { groupMarketPins, projectMarketPins } from '../marketView';
import MarketMap from '../MarketMap';
import { loadMapSdk } from '../maps/mapGate';
import type { MapSdk } from '../maps/mapEngine';
vi.mock('../maps/mapGate', () => ({ loadMapSdk: vi.fn(), mapsEnabled: () => true, onMapRejected: () => () => {} }));
// Gate policy is covered by mapGate.test.ts; these fixtures model free SDK success and failure.
vi.mock('../../../api/placeApi', async (original) => ({ ...await original<typeof import('../../../api/placeApi')>(), acquireMapLoad: vi.fn(async () => 'NAVER') }));
// 사람 확인은 visitorToken.test.ts 가 본다
vi.mock('../maps/visitorToken', () => ({ visitorToken: vi.fn(async () => undefined) }));
vi.mock('../maps/openEngine', () => ({ openEngine: { load: vi.fn(async () => { throw new Error('WebGL2 unavailable'); }) } }));
// 지도는 사람이 화면을 만진 뒤에 부른다
Object.defineProperty(navigator, 'userActivation', { configurable: true, value: { hasBeenActive: true } });
vi.mock('../../../seo/copy.mjs', async (original) => ({ ...await original<typeof import('../../../seo/copy.mjs')>(), NAVER_MAP_KEY_ID: 'test-key' }));
const shop = (overrides: Partial<MarketStore> = {}): MarketStore => ({
  id: 1, name: '가게', items: '떡볶이', zoneId: 1, membership: 'IN', latitude: 37.5, longitude: 127,
  roadAddress: null, jibunAddress: null, buildingName: null, dong: null, floor: null, ho: null,
  categoryMajor: '음식', categoryMid: '한식', categorySub: null, sources: ['ONNURI'], pinKind: 'EXACT',
  manual: false, actorKind: null, relativePosition: null, positionNote: null, ...overrides,
});
const data: MarketResponse = {
  market: { name: '시장', marketType: 'STREET', sourceMarketType: null, storeCountRaw: null, openingCycle: null, facilities: null, attribution: null },
  zones: [{ id: 1, parentId: null, kind: 'ROAD', name: '시장길', dong: null, floor: null, children: [] }], stores: [shop(), shop({ id: 2, name: '옆집', longitude: 127.0001 })],
  boundary: { source: 'OSM', polygon: [[37.499, 126.999], [37.501, 126.999], [37.501, 127.001]] },
};
const scripts = () => document.querySelectorAll<HTMLScriptElement>('script[src^="https://oapi.map.naver.com/openapi/v3/maps.js"]');
function sdk() {
  let host: HTMLElement; let zoom = 17;
  const listeners = new Map<string, () => void>(); const panTo = vi.fn(); const setZoom = vi.fn();
  return {
    panTo, setZoom, listeners, scale: (next: number) => { zoom = next === 100000 ? 17 : 19; },
    Map: vi.fn(function (element: HTMLElement) { host = element; return {
      destroy: vi.fn(), setCenter: vi.fn(), panTo, setZoom,
      getZoom: () => zoom,
      getBounds: () => ({ getNE: () => ({ lat: () => 38, lng: () => 128 }), getSW: () => ({ lat: () => 37, lng: () => 126 }) }),
    }; }),
    LatLng: vi.fn(function (latitude: number, longitude: number) { return { latitude, longitude }; }),
    Marker: vi.fn(function (options: { icon: { content: HTMLElement }; title: string }) {
      host.appendChild(options.icon.content); return { setMap: () => options.icon.content.remove() };
    }),
    Polygon: vi.fn(function (_options: unknown) { return { setMap: vi.fn() }; }),
    Polyline: vi.fn(function (_options: unknown) { return { setMap: vi.fn() }; }),
    Circle: vi.fn(function (_options: unknown) { return { setMap: vi.fn() }; }),
    Event: { addListener: vi.fn((_map: unknown, name: string, listener: () => void) => { listeners.set(name, listener); return name; }), removeListener: vi.fn() },
  };
}
let maps: ReturnType<typeof sdk>;
const install = () => { resolveSdk(maps as unknown as MapSdk); vi.mocked(loadMapSdk).mockResolvedValue(maps as unknown as MapSdk); };
/** Resolve the controlled SDK after pending mounts start. */
const finishScript = async (event: 'load' | 'error', before = () => {}) => { before(); await act(async () => { if (event === 'error') rejectSdk(new Error('unavailable')); else resolveSdk(maps as unknown as MapSdk); }); };
function view(market = data, lang: 'ko' | 'en' = 'ko', onViewportChange = vi.fn(), searchStoreIds?: number[]) {
  const projection = projectMarketPins(groupMarketPins(market.stores), market)!;
  return function View() {
    const [selectedKey, onSelect] = useState<string | null>(null); const [focusStoreId, focus] = useState<number | null>(null);
    return <><button onClick={() => focus(1)}>Focus shop</button><button onClick={() => focus(null)}>Clear focus</button>
      <output data-testid="selection">{selectedKey}</output><MarketMap onViewportChange={onViewportChange} contentId="123" data={market} lang={lang} projection={projection} points={[...projection.points]} hasGeometry query="떡볶이" searchStoreIds={searchStoreIds}
        selectedKey={selectedKey} onSelect={onSelect} focusStoreId={focusStoreId} color={() => 'var(--market-type-1)'} /></>;
  };
}
let resolveSdk: (value: MapSdk) => void; let rejectSdk: (error: Error) => void;
beforeEach(() => { maps = sdk(); vi.mocked(loadMapSdk).mockReset().mockReturnValue(new Promise((resolve, reject) => { resolveSdk = resolve; rejectSdk = reject; })); window.localStorage.clear(); });
afterEach(() => { vi.unstubAllGlobals(); cleanup(); scripts().forEach((script) => script.remove()); Reflect.deleteProperty(window, 'naver'); vi.restoreAllMocks(); vi.unstubAllGlobals(); });
describe('market map provider', () => {
  it.each(['free-map', 'canvas'])('reports viewport and selection in %s mode', async provider => {
    if (provider === 'free-map') install();
    const onViewportChange = vi.fn(); const View = view(data, 'ko', onViewportChange); const { container } = render(<View />);
    if (provider === 'canvas') { await finishScript('error'); await waitFor(() => expect(container.querySelector('svg')).toBeInTheDocument()); }
    if (provider === 'free-map') {
      await waitFor(() => expect(container.querySelector('.place-market-naver-pin')).not.toBeNull());
      expect(onViewportChange).toHaveBeenCalledWith({ bounds: { north: 38, east: 128, south: 37, west: 126 }, zoom: 17 });
      fireEvent.click(container.querySelector('.place-market-naver-pin')!);
    } else {
      expect(onViewportChange).toHaveBeenCalledWith(null);
      fireEvent.click(container.querySelector('.place-market-pin')!);
    }
    expect(screen.getByTestId('selection').textContent).not.toBe('');
  });
  it('defaults to free maps, clusters counts and colours, reclusters on zoom and idle', async () => {
    install(); const View = view(); const { container } = render(<View />);
    await waitFor(() => expect(container.querySelector('.place-market-naver-pin')).not.toBeNull());
    const pin = container.querySelector('.place-market-naver-pin')!;
    expect(pin).toHaveTextContent('2');
    expect(pin.firstElementChild?.getAttribute('style')).toContain('background: var(--market-type-1)');
    expect(pin.firstElementChild?.getAttribute('style')).toContain('border-width: 4px');
    expect(pin.firstElementChild?.getAttribute('style')).toContain('border-color: var(--ko-accent-primary)');
    expect(maps.Polygon).toHaveBeenCalledOnce();
    fireEvent.click(pin);
    expect(screen.getByTestId('selection').textContent).not.toBe('');
    maps.scale(1000000); act(() => maps.listeners.get('zoom_changed')!());
    expect(container.querySelectorAll('.place-market-naver-pin')).toHaveLength(2);
    maps.scale(100000); act(() => maps.listeners.get('idle')!());
    expect(container.querySelectorAll('.place-market-naver-pin')).toHaveLength(1);
    expect(screen.getByTestId('selection').textContent).not.toBe('');
  });
  it('focuses at zoom 19 once, handles a repeated focus request', async () => {
    install(); const View = view(); render(<View />);
    await waitFor(() => expect(maps.Map).toHaveBeenCalledOnce());
    fireEvent.click(screen.getByText('Focus shop'));
    expect(maps.panTo).toHaveBeenCalledWith({ latitude: 37.5, longitude: 127 }); expect(maps.setZoom).toHaveBeenCalledWith(19);
    expect(screen.getByTestId('selection').textContent).not.toBe('');
    expect(maps.panTo).toHaveBeenCalledOnce();
    fireEvent.click(screen.getByText('Clear focus')); fireEvent.click(screen.getByText('Focus shop')); expect(maps.panTo).toHaveBeenCalledTimes(2);
  });
  it('measures only on click and draws the marker and accuracy Circle with existing locate copy', async () => {
    install(); const getCurrentPosition = vi.fn((success: PositionCallback) => success({ coords: { latitude: 37.5, longitude: 127, accuracy: 12 }, timestamp: 1000 } as GeolocationPosition));
    vi.stubGlobal('navigator', { geolocation: { getCurrentPosition }, userActivation: { hasBeenActive: true } }); const View = view(); render(<View />);
    await waitFor(() => expect(maps.Map).toHaveBeenCalledOnce()); expect(getCurrentPosition).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: '내 위치' }));
    expect(screen.getByText('시장 안입니다')).toBeInTheDocument(); expect(screen.getByText(/정확도 ±12 m/)).toBeInTheDocument();
    expect(maps.Circle).toHaveBeenCalledWith(expect.objectContaining({ radius: 12, center: { latitude: 37.5, longitude: 127 } }));
    expect(maps.Marker).toHaveBeenCalledWith(expect.objectContaining({ title: '내 위치' }));
  });
  it('has no map switch and ignores a stored SVG preference from the removed switch', async () => {
    window.localStorage.setItem('market-map-provider', 'canvas');
    const View = view(); const { container } = render(<View />); await finishScript('load', install);
    await waitFor(() => expect(maps.Map).toHaveBeenCalledOnce()); expect(container.querySelector('svg')).not.toBeInTheDocument();
    expect(screen.queryByText('우리 지도로 보기')).toBeNull(); expect(screen.queryByText('네이버 지도로 보기')).toBeNull();
  });
  it('falls back automatically after SDK failure', async () => {
    const View = view(); const { container } = render(<View />); await finishScript('error');
    await waitFor(() => expect(container.querySelector('svg')).toBeInTheDocument()); expect(container.querySelector('.place-market-canvas')).toBeInTheDocument(); expect(maps.Map).not.toHaveBeenCalled();
  });
  it('keeps focus in SVG after free SDK failure', async () => {
    const View = view(); const { container } = render(<View />); await finishScript('error');
    await waitFor(() => expect(container.querySelector('.place-market-canvas svg')).toBeInTheDocument());
    fireEvent.click(screen.getByText('Focus shop'));
    expect(screen.getByTestId('selection').textContent).not.toBe('');
  });
  it('falls back when the loaded SDK is missing', async () => {
    vi.mocked(loadMapSdk).mockResolvedValueOnce(undefined as unknown as MapSdk);
    const View = view(); const { container } = render(<View />); await waitFor(() => expect(container.querySelector('svg')).toBeInTheDocument());
  });
  it('renders Canvas for SSR without window even with a key', () => {
    const View = view(); vi.stubGlobal('window', undefined); const html = renderToStaticMarkup(<View />);
    expect(html).toContain('<svg'); expect(html).not.toContain('place-map-frame'); expect(maps.Map).not.toHaveBeenCalled();
  });
  it('supports paths-only projections with zero coordinate shops', async () => {
    install(); const View = view({ ...data, stores: [], boundary: null, paths: [{ id: 1, name: '시장길', named: true, source: 'OSM', geometry: [[37.5, 127], [37.501, 127.001]] }] });
    render(<View />); await waitFor(() => expect(maps.Map).toHaveBeenCalledOnce()); expect(maps.Polyline).toHaveBeenCalledOnce();
    act(() => maps.scale(1000000)); act(() => maps.listeners.get('zoom_changed')!()); expect(maps.Marker).toHaveBeenCalledWith(expect.objectContaining({ title: '시장길' }));
  });
  it('requests language through the free gate without paid scripts', async () => {
    install(); const Korean = view(); const first = render(<Korean />);
    await waitFor(() => expect(maps.Map).toHaveBeenCalledOnce()); first.unmount();
    const English = view(data, 'en'); render(<English />);
    await waitFor(() => expect(loadMapSdk).toHaveBeenCalledWith('en', { freeOnly: true }));
    expect(loadMapSdk).toHaveBeenCalledWith('ko', { freeOnly: true }); expect(scripts()).toHaveLength(0);
  });
});

it.each(['free-map', 'canvas'])('uses engine IDs without browser-match unions in %s mode', async provider => {
  if (provider === 'free-map') install();
  const market = { ...data, stores: [shop(), shop({ id: 2, name: '엔진 결과', items: null, longitude: 127.005 })] };
  const View = view(market, 'ko', vi.fn(), [2]); const { container } = render(<View />);
  if (provider === 'canvas') { await finishScript('error'); await waitFor(() => expect(container.querySelector('svg')).toBeInTheDocument()); }
  if (provider === 'free-map') {
    await waitFor(() => expect(container.querySelector('.place-market-naver-pin')).not.toBeNull());
    const pins = Array.from(container.querySelectorAll('.place-market-naver-pin'));
    expect(pins.find(pin => pin.getAttribute('aria-label')?.includes('엔진 결과'))?.firstElementChild?.getAttribute('style')).toContain('border-color: var(--ko-accent-primary)');
    expect(pins.find(pin => pin.getAttribute('aria-label')?.includes('가게'))?.firstElementChild?.getAttribute('style')).not.toContain('border-color: var(--ko-accent-primary)');
  } else {
    expect(container.querySelectorAll('.place-market-hit-label')).toHaveLength(1);
    expect(container.querySelector('.place-market-hit-label')).toHaveTextContent('엔진 결과');
  }
});
