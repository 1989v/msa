import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { MarketResponse, MarketStore } from '../../../api/marketApi';
import MarketLiveMap from '../MarketLiveMap';
import type { MapSdk } from '../maps/mapEngine';
import { loadMapSdk } from '../maps/mapGate';
import { acquireMapLoad } from '../../../api/placeApi';
vi.mock('../maps/mapGate', () => ({ loadMapSdk: vi.fn(), onMapRejected: () => () => {} }));
vi.mock('../../../seo/copy.mjs', async (original) => ({ ...await original<typeof import('../../../seo/copy.mjs')>(), NAVER_MAP_KEY_ID: 'test-key' }));
// Gate policy is covered by mapGate.test.ts; these fixtures model free SDK success and failure.
vi.mock('../../../api/placeApi', async (original) => ({ ...await original<typeof import('../../../api/placeApi')>(), acquireMapLoad: vi.fn(async () => 'NAVER') }));
// 사람 확인은 visitorToken.test.ts 가 본다
vi.mock('../maps/visitorToken', () => ({ visitorToken: vi.fn(async () => undefined) }));
// 지도는 사람이 화면을 만진 뒤에 부른다
Object.defineProperty(navigator, 'userActivation', { configurable: true, value: { hasBeenActive: true } });
const store = (id: number, latitude: number, longitude: number) => ({ id, name: `<Shop ${id}>`, latitude, longitude, membership: 'IN', categoryMajor: '음식', categoryMid: '한식', zoneId: 1, sources: [], pinKind: 'EXACT' } as unknown as MarketStore);
const data: MarketResponse = { market: { name: 'Market' } as MarketResponse['market'], zones: [{ id: 1, name: 'Lane', children: [] } as unknown as MarketResponse['zones'][number]], stores: [store(1, 37.5, 127), store(2, 37.50001, 127.00001), store(3, 37.5001, 127)], paths: [{ id: 1, name: 'Lane', named: true, source: 'OSM', geometry: [[37.5, 127], [37.501, 127]] }] };
const props = { contentId: '132180', lang: 'ko' as const, data };
function sdk() {
  let zoom = 17; let north = 38; const listeners = new Map<string, () => void>();
  const objects: { setMap: ReturnType<typeof vi.fn> }[] = [];
  const overlay = () => { const object = { setMap: vi.fn() }; objects.push(object); return object; };
  const destroy = vi.fn(); const panTo = vi.fn(); const setZoom = vi.fn((z: number) => { zoom = z; });
  const map = { destroy, panTo, setZoom, getZoom: () => zoom, getBounds: () => ({ getNE: () => ({ lat: () => north, lng: () => 128 }), getSW: () => ({ lat: () => 37, lng: () => 126 }) }) };
  const infoWindow = { content: null as HTMLElement | null, opened: false, open: vi.fn(() => { infoWindow.opened = true; }), close: vi.fn(() => { infoWindow.opened = false; }), setContent: vi.fn((element: HTMLElement) => { infoWindow.content = element; }), getContent: () => infoWindow.content, getMap: () => (infoWindow.opened ? map : null) };
  return { objects, destroy, panTo, setZoom, listeners, infoWindow, zoom: (z: number) => { zoom = z; }, north: (n: number) => { north = n; },
    InfoWindow: vi.fn(function (_options: unknown) { return infoWindow; }),
    Map: vi.fn(function (_host: HTMLElement, options: { zoom: number }) { zoom = options.zoom; return map; }), LatLng: vi.fn(function (latitude: number, longitude: number) { return { latitude, longitude }; }),
    Marker: vi.fn(function (_options: { icon: { content: HTMLElement }; title?: string }) { return overlay(); }),
    Polygon: vi.fn(function (_options: unknown) { return overlay(); }), Polyline: vi.fn(function (_options: unknown) { return overlay(); }), Circle: vi.fn(function (_options: unknown) { return overlay(); }),
    Position: { BOTTOM_RIGHT: 'BR', RIGHT_BOTTOM: 'RB' }, ZoomControlStyle: { SMALL: 'S' },
    Event: { addListener: vi.fn((target: unknown, event: string, callback: () => void) => { if (target === map) listeners.set(event, callback); return { target, event, callback }; }), removeListener: vi.fn() },
  };
}
let maps: ReturnType<typeof sdk>;
let resolveSdk: (sdk: MapSdk) => void;
let rejectSdk: (error: Error) => void;
const install = () => { resolveSdk(maps as unknown as MapSdk); vi.mocked(loadMapSdk).mockResolvedValue(maps as unknown as MapSdk); };
const scripts = () => document.querySelectorAll<HTMLScriptElement>('script[src^="https://oapi.map.naver.com/openapi/v3/maps.js"]');
/** Resolve the controlled SDK after pending mounts start. */
const finishScript = async (event: 'load' | 'error', before = () => {}) => { before(); await act(async () => { if (event === 'error') rejectSdk(new Error('unavailable')); else resolveSdk(maps as unknown as MapSdk); }); };
beforeEach(() => { vi.mocked(acquireMapLoad).mockClear(); maps = sdk(); vi.mocked(loadMapSdk).mockReset().mockReturnValue(new Promise((resolve, reject) => { resolveSdk = resolve; rejectSdk = reject; })); });
afterEach(() => { cleanup(); scripts().forEach((s) => s.remove()); Reflect.deleteProperty(window, 'naver'); });
describe('MarketLiveMap', () => {
  it('opens at the fitted market zoom when no zoom is given', async () => {
    install(); vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockReturnValue({ width: 640, height: 360, top: 0, left: 0, right: 640, bottom: 360, x: 0, y: 0, toJSON: () => ({}) } as DOMRect);
    render(<MarketLiveMap {...props} interactive={false} onActivate={vi.fn()} />);
    await waitFor(() => expect(maps.Map).toHaveBeenCalledOnce());
    // 세 가게가 십여 m 안에 있다 — 가장 가까운 줌으로 연다
    expect(maps.Map).toHaveBeenCalledWith(expect.any(HTMLElement), expect.objectContaining({ zoom: 19 }));
    expect(maps.Map.mock.calls[0][1]).not.toHaveProperty('zoomControlOptions');
    vi.restoreAllMocks();
  });
  it('disables gestures and controls for a zoom-16 preview, activates pins and polygons without selection or viewport reports', async () => {
    install(); const onActivate = vi.fn(); const onSelect = vi.fn(); const onViewportChange = vi.fn();
    const { container } = render(<MarketLiveMap {...props} interactive={false} initialZoom={16} onActivate={onActivate} onSelect={onSelect} onViewportChange={onViewportChange} />);
    await waitFor(() => expect(maps.Marker).toHaveBeenCalledOnce());
    expect(maps.Map).toHaveBeenCalledWith(expect.any(HTMLElement), expect.objectContaining({ zoom: 16, draggable: false, scrollWheel: false, pinchZoom: false, keyboardShortcuts: false, disableDoubleClickZoom: true, zoomControl: false, scaleControl: false }));
    expect(maps.Marker.mock.calls[0][0].title).toBe('Market');
    expect(container.querySelector('[style]')).toHaveStyle({ aspectRatio: '16 / 9' });
    fireEvent.click(maps.Marker.mock.calls[0][0].icon.content);
    const click = maps.Event.addListener.mock.calls.find(([, event]) => event === 'click')![2]; act(() => click());
    act(() => maps.listeners.get('idle')!());
    expect(onActivate).toHaveBeenCalledTimes(2); expect(onSelect).not.toHaveBeenCalled(); expect(onViewportChange).not.toHaveBeenCalled();
  });
  it('puts small zoom buttons at the bottom right of an interactive map', async () => {
    install(); render(<MarketLiveMap {...props} />);
    await waitFor(() => expect(maps.Map).toHaveBeenCalledOnce());
    expect(maps.Map).toHaveBeenCalledWith(expect.any(HTMLElement), expect.objectContaining({ zoomControl: true, zoomControlOptions: { position: 'BR', style: 'S' } }));
  });
  it('reports first viewport and idle bounds with the rendered zoom', async () => {
    const onViewportChange = vi.fn(); install();
    render(<MarketLiveMap {...props} onViewportChange={onViewportChange} />);
    await waitFor(() => expect(onViewportChange).toHaveBeenCalledWith({ bounds: { north: 38, east: 128, south: 37, west: 126 }, zoom: 17 }));
    maps.zoom(19); act(() => maps.listeners.get('idle')!());
    expect(onViewportChange).toHaveBeenLastCalledWith({ bounds: { north: 38, east: 128, south: 37, west: 126 }, zoom: 19 });
    expect(onViewportChange).toHaveBeenCalledTimes(2);
  });
  it('creates maps for concurrent mounts and reuses the free SDK after remount', async () => {
    const first = render(<MarketLiveMap {...props} />);
    const second = render(<MarketLiveMap {...props} />);
    await waitFor(() => expect(loadMapSdk).toHaveBeenCalledTimes(2));
    expect(vi.mocked(loadMapSdk).mock.calls).toEqual([
      ['ko', { freeOnly: true }], ['ko', { freeOnly: true }],
    ]);
    expect(maps.Map).not.toHaveBeenCalled();
    await act(async () => { resolveSdk(maps as unknown as MapSdk); });
    await waitFor(() => expect(maps.Map).toHaveBeenCalledTimes(2));
    first.unmount(); second.unmount();
    render(<MarketLiveMap {...props} />);
    await waitFor(() => expect(maps.Map).toHaveBeenCalledTimes(3));
    expect(loadMapSdk).toHaveBeenCalledTimes(3);
    expect(loadMapSdk).toHaveBeenLastCalledWith('ko', { freeOnly: true });
    expect(acquireMapLoad).not.toHaveBeenCalled();
    expect(scripts()).toHaveLength(0);
  });
  it('uses safe HTML, polygons with fill, alley lines, and removes all objects on unmount', async () => {
    install(); const { unmount } = render(<MarketLiveMap {...props} />);
    await waitFor(() => expect(maps.Marker).toHaveBeenCalledOnce());
    const icon = maps.Marker.mock.calls[0][0].icon.content;
    expect(icon.textContent).toBe('3'); expect(icon.getAttribute('aria-label')).toContain('<Shop 1>'); expect(icon.querySelector('shop')).toBeNull();
    expect(maps.Polygon).toHaveBeenCalledTimes(1); expect(maps.Polygon).toHaveBeenCalledWith(expect.objectContaining({ fillOpacity: .12, strokeWeight: 1.5 })); expect(maps.Polyline).toHaveBeenCalledOnce();
    unmount(); expect(maps.destroy).toHaveBeenCalledOnce(); expect(maps.objects.every((o) => o.setMap.mock.calls.some(([map]) => map === null))).toBe(true);
  });
  it('increments only changed overlays on stage and viewport events, preserving polygons', async () => {
    install(); render(<MarketLiveMap {...props} />); await waitFor(() => expect(maps.Marker).toHaveBeenCalledOnce());
    act(() => maps.listeners.get('idle')!()); expect(maps.Marker).toHaveBeenCalledOnce(); expect(maps.Polygon).toHaveBeenCalledTimes(1);
    maps.zoom(16); act(() => maps.listeners.get('zoom_changed')!()); expect(maps.Marker).toHaveBeenLastCalledWith(expect.objectContaining({ title: 'Market' }));
    // 줌 19 — 1m 남짓 떨어진 1·2번은 한 핀, 3번은 혼자 핀
    maps.zoom(19); act(() => maps.listeners.get('zoom_changed')!()); expect(maps.Marker.mock.calls.slice(-3).filter(([o]) => o.title?.startsWith('<Shop')).map(([o]) => o.title)).toEqual(['<Shop 1>, <Shop 2>', '<Shop 3>']);
    const count = maps.Marker.mock.calls.length; maps.north(37.50002); act(() => maps.listeners.get('bounds_changed')!());
    expect(maps.Marker).toHaveBeenCalledTimes(count); expect(maps.Polygon).toHaveBeenCalledTimes(1);
  });
  it('does not create a map after unmount during loading', async () => {
    const { unmount } = render(<MarketLiveMap {...props} />); await finishScript('load', () => { unmount(); install(); }); expect(maps.Map).not.toHaveBeenCalled();
  });
  it('uses latest props after loading and cleans up on unmount', async () => {
    const { rerender, container, unmount } = render(<MarketLiveMap {...props} />);
    rerender(<MarketLiveMap {...props} userPosition={{ latitude: 37.5, longitude: 127, accuracy: 15 }} selection={{ storeId: 1 }} />);
    await finishScript('load', install);
    expect(maps.Circle).toHaveBeenCalledWith(expect.objectContaining({ radius: 15 })); expect(maps.panTo).toHaveBeenCalledWith({ latitude: 37.5, longitude: 127 }); expect(maps.setZoom).toHaveBeenCalledWith(19);
    unmount(); expect(container).toBeEmptyDOMElement(); expect(maps.destroy).toHaveBeenCalledOnce();
  });
  it('reports localized free SDK load failure without paid scripts', async () => {
    const onError = vi.fn(); render(<MarketLiveMap {...props} lang="en" onError={onError} />);
    expect(scripts()).toHaveLength(0);
    await finishScript('error'); expect(screen.getByRole('alert')).toHaveTextContent('Unable to load the map.'); expect(onError).toHaveBeenCalledOnce();
  });
  it('uses free maps without paid scripts and leaves boundary overlays noninteractive', async () => {
    install(); render(<MarketLiveMap {...props} />);
    await waitFor(() => expect(maps.Polygon).toHaveBeenCalledTimes(1));
    expect(scripts()).toHaveLength(0);
    const shapes = [...maps.Polygon.mock.results, ...maps.Polyline.mock.results].map(result => result.value);
    expect(maps.Event.addListener.mock.calls.filter(([target, event]) => event === 'click' && shapes.includes(target))).toHaveLength(0);
  });
  it('selects the same parcel from the SDK marker click as from the pin element, with a centred hit box', async () => {
    // Mouse events stop at the SDK's event pane above the pins, so the SDK marker click is the only path a mouse has; touch still reaches the pin element.
    install(); const onSelect = vi.fn(); render(<MarketLiveMap {...props} onSelect={onSelect} />);
    await waitFor(() => expect(maps.Marker).toHaveBeenCalledOnce());
    const [options] = maps.Marker.mock.calls[0]; const object = maps.Marker.mock.results[0].value;
    expect(options.icon).toEqual(expect.objectContaining({ size: { width: 44, height: 44 }, anchor: { x: 22, y: 22 } }));
    fireEvent.click(options.icon.content); expect(onSelect).toHaveBeenCalledTimes(1);
    const click = maps.Event.addListener.mock.calls.find(([target, event]) => target === object && event === 'click')![2]; act(() => click());
    expect(onSelect).toHaveBeenCalledTimes(2); expect(onSelect.mock.calls[1][0]).toBe(onSelect.mock.calls[0][0]);
  });
  it('opens an info window at the pin with three shops and detail toggles, counts the rest beside a list, and clears the selection on × or map click', async () => {
    const stores = [store(1, 37.5, 127), store(2, 37.50001, 127.00001), store(3, 37.5001, 127), store(4, 37.50002, 127.00002)];
    install(); const onSelect = vi.fn(); const onOpenStore = vi.fn(); const onDeselect = vi.fn();
    const view = (extra: Partial<Parameters<typeof MarketLiveMap>[0]>) => <MarketLiveMap {...props} data={{ ...data, stores }} selection={{ selectedKey: 'x' }} onSelect={onSelect} onOpenStore={onOpenStore} onDeselect={onDeselect} {...extra} />;
    const { rerender } = render(view({}));
    await waitFor(() => expect(maps.Marker).toHaveBeenCalledOnce());
    expect(maps.InfoWindow).toHaveBeenCalledOnce(); expect(maps.infoWindow.open).not.toHaveBeenCalled();
    fireEvent.click(maps.Marker.mock.calls[0][0].icon.content);
    expect(onSelect).toHaveBeenCalledOnce(); expect(maps.infoWindow.open).toHaveBeenCalledWith(expect.anything(), { latitude: expect.any(Number), longitude: expect.any(Number) });
    const content = () => maps.infoWindow.content!;
    expect(content().querySelectorAll('.place-market-naver-info-row')).toHaveLength(3); expect(content().textContent).toContain('<Shop 1>'); expect(content().querySelector('shop')).toBeNull();
    expect(content().textContent).toContain('음식점');
    // 지도 옆에 목록이 있으면 나머지는 세기만 한다 — 같은 가게가 목록에 이미 있다.
    expect(within(content()).queryByRole('button', { name: /목록 보기/ })).toBeNull(); expect(content().textContent).toContain('외 1곳은 목록에');
    fireEvent.click(within(content()).getByRole('button', { name: '상세보기: <Shop 2>' })); expect(onOpenStore).toHaveBeenCalledWith(2);
    rerender(view({ openStoreId: 2 }));
    expect(within(content()).getByRole('button', { name: '상세 닫기: <Shop 2>' })).toHaveAttribute('aria-expanded', 'true');
    const closes = () => maps.infoWindow.close.mock.calls.length; let before = closes();
    fireEvent.click(within(content()).getByRole('button', { name: '닫기' })); expect(closes()).toBe(before + 1); expect(onDeselect).toHaveBeenCalledTimes(1);
    fireEvent.click(maps.Marker.mock.calls[0][0].icon.content);
    before = closes(); act(() => maps.listeners.get('click')!()); expect(closes()).toBe(before + 1); expect(onDeselect).toHaveBeenCalledTimes(2);
    // 창이 닫혀 있으면 지도 빈 곳을 눌러도 선택을 건드리지 않는다
    act(() => maps.listeners.get('click')!()); expect(onDeselect).toHaveBeenCalledTimes(2);
    fireEvent.click(maps.Marker.mock.calls[0][0].icon.content);
    before = closes(); rerender(view({ selection: { selectedKey: null } })); expect(closes()).toBe(before + 1);
  });
  it('links the rest of a group to the list on a map with no list beside it', async () => {
    const stores = [store(1, 37.5, 127), store(2, 37.50001, 127.00001), store(3, 37.5001, 127), store(4, 37.50002, 127.00002)];
    install(); const onShowList = vi.fn();
    render(<MarketLiveMap {...props} data={{ ...data, stores }} selection={{ selectedKey: 'x' }} onSelect={vi.fn()} onShowList={onShowList} />);
    await waitFor(() => expect(maps.Marker).toHaveBeenCalledOnce());
    fireEvent.click(maps.Marker.mock.calls[0][0].icon.content);
    fireEvent.click(within(maps.infoWindow.content!).getByRole('button', { name: '외 1곳 · 목록 보기' })); expect(onShowList).toHaveBeenCalledOnce();
  });
  it('moves the map by how far the drawn info window sticks out of the map box', async () => {
    install(); const panBy = vi.fn(); let window_ = { left: -60, top: 300, width: 200, height: 100 };
    const rect = (r: { left: number; top: number; width: number; height: number }) => ({ ...r, right: r.left + r.width, bottom: r.top + r.height, x: r.left, y: r.top, toJSON: () => ({}) }) as DOMRect;
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
      return this.classList.contains('place-market-naver-info') ? rect(window_) : rect({ left: 0, top: 100, width: 390, height: 600 });
    });
    render(<MarketLiveMap {...props} selection={{ selectedKey: 'x' }} onSelect={vi.fn()} />);
    // 상자 크기가 잡혀 시장 줌(19)으로 열리므로 핀 수는 이 시험의 관심이 아니다
    await waitFor(() => expect(maps.Marker).toHaveBeenCalled());
    Object.assign(maps.Map.mock.results[0].value as Record<string, unknown>, { panBy });
    const open = () => fireEvent.click(maps.Marker.mock.calls[0][0].icon.content);
    open(); expect(panBy).toHaveBeenLastCalledWith({ x: -68, y: -0 });
    window_ = { left: 300, top: 300, width: 200, height: 100 }; open(); expect(panBy).toHaveBeenLastCalledWith({ x: 118, y: -0 });
    window_ = { left: 100, top: 60, width: 200, height: 100 }; open(); expect(panBy).toHaveBeenLastCalledWith({ x: 0, y: -48 });
    panBy.mockClear(); window_ = { left: 100, top: 300, width: 200, height: 100 }; open(); expect(panBy).not.toHaveBeenCalled();
    vi.restoreAllMocks();
  });
  it('keeps a just-opened info window through map events that redraw before the page selects, then refills it in list order with the page numbers', async () => {
    install(); const onSelect = vi.fn();
    const { rerender } = render(<MarketLiveMap {...props} selection={{}} onSelect={onSelect} />);
    await waitFor(() => expect(maps.Marker).toHaveBeenCalledOnce());
    fireEvent.click(maps.Marker.mock.calls[0][0].icon.content); expect(maps.infoWindow.opened).toBe(true);
    // panBy/bounds_changed arrives with the old props (no selected key yet): the window must not be closed.
    act(() => maps.listeners.get('bounds_changed')!()); act(() => maps.listeners.get('idle')!()); expect(maps.infoWindow.opened).toBe(true);
    const names = () => [...maps.infoWindow.content!.querySelectorAll('.place-market-naver-info-row strong')].map((node) => node.textContent);
    expect(names()).toEqual(['<Shop 1>', '<Shop 2>', '<Shop 3>']); const fills = maps.infoWindow.setContent.mock.calls.length;
    rerender(<MarketLiveMap {...props} selection={{ selectedKey: 'x', numbers: new Map([[3, 1], [2, 2]]) }} onSelect={onSelect} />);
    expect(maps.infoWindow.setContent).toHaveBeenCalledTimes(fills + 1); expect(names()).toEqual(['1<Shop 3>', '2<Shop 2>', '<Shop 1>']);
    expect(maps.infoWindow.content!.querySelectorAll('.market-list-no')).toHaveLength(2);
    act(() => maps.listeners.get('bounds_changed')!()); expect(maps.infoWindow.setContent).toHaveBeenCalledTimes(fills + 1); expect(maps.infoWindow.opened).toBe(true);
    rerender(<MarketLiveMap {...props} selection={{ selectedKey: null }} onSelect={onSelect} />); expect(maps.infoWindow.opened).toBe(false);
  });
  it('opens the info window for the focused shop only and never for a noninteractive preview', async () => {
    install(); render(<MarketLiveMap {...props} selection={{ storeId: 2 }} />);
    await waitFor(() => expect(maps.infoWindow.open).toHaveBeenCalledOnce());
    expect(maps.infoWindow.content!.querySelectorAll('.place-market-naver-info-row')).toHaveLength(1); expect(maps.infoWindow.content!.textContent).toContain('<Shop 2>');
    cleanup(); maps = sdk(); install();
    render(<MarketLiveMap {...props} interactive={false} initialZoom={16} onActivate={vi.fn()} />); await waitFor(() => expect(maps.Marker).toHaveBeenCalledOnce());
    fireEvent.click(maps.Marker.mock.calls[0][0].icon.content); expect(maps.InfoWindow).not.toHaveBeenCalled();
  });
});
