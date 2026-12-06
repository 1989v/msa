import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import CafeNearbyMap from '../CafeNearbyMap';
import { loadGoogleMaps } from '../../place/googleMaps';
import type { CafeNearbyBranch } from '../../../api/rankingApi';
const clustering = vi.hoisted(() => ({ instances: [] as { markers: unknown[]; render: () => void }[] }));
vi.mock('@googlemaps/markerclusterer', () => ({ MarkerClusterer: class {
  markers: { setMap: (map: unknown) => void }[] = [];
  constructor() { clustering.instances.push(this); }
  clearMarkers() { this.markers = []; }
  addMarkers(markers: { setMap: (map: unknown) => void }[]) { this.markers.push(...markers); }
  // Model a co-located cluster hiding every member, even after a later map idle.
  render() { this.markers.forEach(marker => marker.setMap(null)); }
} }));
vi.mock('../../place/googleMaps', () => ({ loadGoogleMaps: vi.fn() }));
const branches: CafeNearbyBranch[] = [
  { storeKey: 'a', brandSlug: 'starbucks', brandName: '스타벅스', displayName: '스타벅스 항동점', address: '서울', latitude: 37.48, longitude: 126.824, distanceM: 100 },
  { storeKey: 'b', brandSlug: 'parisbaguette', brandName: '파리바게뜨', displayName: '파리바게뜨 구로항동점', address: '서울', latitude: 37.481, longitude: 126.825, distanceM: 200 },
];
beforeEach(() => { vi.mocked(loadGoogleMaps).mockReset(); clustering.instances.length = 0; });
describe('visible nearby coordinate map', () => {
  it('pairs keyboard and pointer fallback pins with stable store keys', async () => {
    vi.mocked(loadGoogleMaps).mockRejectedValue(new Error('offline'));
    const select = vi.fn();
    const view = render(<CafeNearbyMap stores={branches} onSelect={select} selectedStoreKey="b" />);
    const pin = screen.getByRole('button', { name: '2. 파리바게뜨 구로항동점 카드 보기' });
    expect(pin).toHaveAttribute('aria-pressed', 'true');
    fireEvent.keyDown(pin, { key: 'Enter' });
    expect(select).toHaveBeenCalledWith(branches[1]);
    fireEvent.click(screen.getByRole('button', { name: '1. 스타벅스 항동점 카드 보기' }));
    expect(select).toHaveBeenLastCalledWith(branches[0]);
    fireEvent.click(screen.getByRole('button', { name: '매장 전체 다시 보기' }));
    await waitFor(() => expect(loadGoogleMaps).toHaveBeenCalledTimes(1));
    expect(view.container.textContent).not.toContain('37.51234567');
  });
  it('shows public branch pins immediately while the street-map SDK is unavailable', async () => {
    vi.mocked(loadGoogleMaps).mockRejectedValue(new Error('VITE_GOOGLE_MAPS_KEY not set'));
    const view = render(<CafeNearbyMap stores={branches} />);
    expect(screen.getByRole('group', { name: '매장 좌표 위치도' })).toBeInTheDocument();
    expect(view.container.querySelectorAll('circle')).toHaveLength(2);
    expect(screen.getByText(/고유 지점 2곳 · 브랜드 2개/)).toBeInTheDocument();
    await screen.findByText(/좌표 위치도 · 실제 도로 지도가 아닙니다/);
    expect(view.container.querySelectorAll('circle')).toHaveLength(2);
    expect(screen.getByText(/실제 도로 지도가 아닙니다/)).toBeInTheDocument();
    expect(loadGoogleMaps).toHaveBeenCalledWith();
  });
  it('attributes supplemental positions to the official Seoul license snapshot', async () => {
    vi.mocked(loadGoogleMaps).mockRejectedValue(new Error('offline'));
    const source = { sourceId: 'seoul-food-license', label: '서울특별시 휴게음식점 인허가', url: 'https://data.seoul.go.kr/dataList/OA-23059/S/1/datasetView.do', sourceAsOf: '2026-11-29', fetchedAt: '2026-11-29T11:12:00Z', eligibleRecords: 3973, sourceRecords: 149015, districts: 25, state: 'CURRENT' as const };
    render(<CafeNearbyMap stores={[{ ...branches[0], supplementSource: source, sourceRecordKey: 'license-1' }]} />);
    expect(screen.getByRole('link', { name: /서울특별시 휴게음식점 인허가/ })).toHaveAttribute('href', source.url);
    expect(screen.getByText(/서울 보충 좌표 · 기준일 2026-11-29/)).toBeInTheDocument();
    await screen.findByText(/좌표 위치도 · 실제 도로 지도가 아닙니다/);
  });
  it('keeps all off-page locations and replaces coordinates when results change', async () => {
    vi.mocked(loadGoogleMaps).mockRejectedValue(new Error('offline'));
    const view = render(<CafeNearbyMap stores={branches} limited />);
    await waitFor(() => expect(screen.getByText(/일부만 표시한 고유 지점 2곳/)).toBeInTheDocument());
    view.rerender(<CafeNearbyMap stores={[branches[1]]} />);
    expect(view.container.querySelectorAll('circle')).toHaveLength(1);
    expect(screen.getByText(/고유 지점 1곳 · 브랜드 1개/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /스타벅스 항동점/ })).not.toBeInTheDocument();
    await screen.findByText(/좌표 위치도 · 실제 도로 지도가 아닙니다/);
  });
});

it('connects SDK marker clicks and selected cards using only public store positions', async () => {
 const clicks: (() => void)[] = [];
 const mapCreated = vi.fn(); const markerCreated = vi.fn(); const markerLabel = vi.fn();
 const panTo = vi.fn(); const fitBounds = vi.fn(); const setOpacity = vi.fn();
 class MapMock { constructor() { mapCreated(); } getZoom = () => 15; setZoom = vi.fn(); panTo = panTo; fitBounds = fitBounds; unbindAll = vi.fn(); }
 class MarkerMock { constructor() { markerCreated(); } setLabel = markerLabel; setTitle = vi.fn(); setPosition = vi.fn(); setMap = vi.fn(); setZIndex = vi.fn(); setOpacity = setOpacity; addListener(_name: string, handler: () => void) { clicks.push(handler); } }
 class BoundsMock { extend = vi.fn(); }
 const sdk = { Map: MapMock, Marker: MarkerMock, LatLngBounds: BoundsMock, event: { addListenerOnce: (_map: unknown, _event: string, handler: () => void) => handler(), clearInstanceListeners: vi.fn() } };
 vi.mocked(loadGoogleMaps).mockResolvedValue(sdk as never);
 const select = vi.fn();
 const view = render(<CafeNearbyMap stores={branches} onSelect={select} />);
 await waitFor(() => expect(clicks).toHaveLength(2));
 clicks[1](); expect(select).toHaveBeenCalledWith(branches[1]);
 view.rerender(<CafeNearbyMap stores={branches} selectedStoreKey="b" onSelect={select} />);
 expect(panTo).toHaveBeenCalledWith({ lat: branches[1].latitude, lng: branches[1].longitude });
 expect(fitBounds).toHaveBeenCalled();
 const pansBeforeReset = panTo.mock.calls.length;
 fireEvent.click(screen.getByRole('button', { name: '매장 전체 다시 보기' }));
 expect(mapCreated).toHaveBeenCalledTimes(1);
 expect(panTo).toHaveBeenCalledTimes(pansBeforeReset);
 view.rerender(<CafeNearbyMap stores={[]} selectedStoreKey="b" onSelect={select} />);
 view.rerender(<CafeNearbyMap stores={[...branches].reverse()} selectedStoreKey="b" onSelect={select} />);
 await waitFor(() => expect(markerLabel).toHaveBeenCalledTimes(2));
 expect(screen.getByText(/선택: 1. 파리바게뜨/)).toBeInTheDocument();
 expect(mapCreated).toHaveBeenCalledTimes(1);
 expect(markerCreated).toHaveBeenCalledTimes(2);
 expect(loadGoogleMaps).toHaveBeenCalledTimes(1);
 expect(panTo).toHaveBeenCalledTimes(pansBeforeReset);
});


it('keeps a selected co-located marker out of clusters and restores it when the same map is shown again', async () => {
  const createdMaps: MapMock[] = [];
  const markers: MarkerMock[] = [];
  const ready: (() => void)[] = [];
  class MapMock {
    constructor() { createdMaps.push(this); }
    getZoom = () => 15; setZoom = vi.fn(); panTo = vi.fn(); fitBounds = vi.fn(); unbindAll = vi.fn();
  }
  class MarkerMock {
    readonly options: { position: { lat: number; lng: number } };
    constructor(options: { position: { lat: number; lng: number } }) { this.options = options; markers.push(this); }
    setMap = vi.fn(); setZIndex = vi.fn(); setOpacity = vi.fn(); setPosition = vi.fn(); setTitle = vi.fn(); setLabel = vi.fn();
    click?: () => void;
    addListener(name: string, handler: () => void) { if (name === "click") this.click = handler; }
    static MAX_ZINDEX = 1000000;
  }
  class BoundsMock { extend = vi.fn(); }
  const resize = vi.fn();
  const sdk = { Map: MapMock, Marker: MarkerMock, LatLngBounds: BoundsMock, event: { trigger: resize, addListenerOnce: (_map: unknown, _name: string, callback: () => void) => { ready.push(callback); }, clearInstanceListeners: vi.fn() } };
  vi.mocked(loadGoogleMaps).mockResolvedValue(sdk as never);
  const overlapping = [branches[0], { ...branches[1], latitude: branches[0].latitude, longitude: branches[0].longitude }];
  const select = vi.fn();
  const view = render(<CafeNearbyMap stores={overlapping} selectedStoreKey="b" onSelect={select} />);
  await waitFor(() => expect(markers).toHaveLength(2));
  const map = createdMaps[0], cluster = clustering.instances[0];
  expect(map.fitBounds).not.toHaveBeenCalled();
  expect(cluster.markers).toEqual([markers[0]]);
  expect(markers[1].setMap).toHaveBeenLastCalledWith(map);
  expect(markers[1].setZIndex).toHaveBeenLastCalledWith(expect.any(Number));
  expect(markers[1].setZIndex.mock.lastCall![0]).toBeGreaterThan(MarkerMock.MAX_ZINDEX + overlapping.length);
  act(() => { ready[0](); cluster.render(); });
  expect(markers[1].setMap).toHaveBeenLastCalledWith(map);
  expect(markers[1].options.position).toEqual({ lat: overlapping[1].latitude, lng: overlapping[1].longitude });
  act(() => markers[1].click?.());
  expect(select).toHaveBeenLastCalledWith(overlapping[1]);
  expect(map.panTo).toHaveBeenLastCalledWith({ lat: overlapping[1].latitude, lng: overlapping[1].longitude });
  view.rerender(<CafeNearbyMap stores={overlapping} selectedStoreKey="a" />);
  expect(cluster.markers).toEqual([markers[1]]);
  expect(markers[0].setMap).toHaveBeenLastCalledWith(map);
  view.rerender(<CafeNearbyMap stores={overlapping} selectedStoreKey="a" visible={false} />);
  map.panTo.mockClear();
  view.rerender(<CafeNearbyMap stores={overlapping} selectedStoreKey="a" visible />);
  await waitFor(() => expect(resize).toHaveBeenCalledWith(map, 'resize'));
  expect(map.panTo).toHaveBeenLastCalledWith({ lat: overlapping[0].latitude, lng: overlapping[0].longitude });
  expect(createdMaps).toHaveLength(1); expect(markers).toHaveLength(2); expect(loadGoogleMaps).toHaveBeenCalledTimes(1);
  view.rerender(<CafeNearbyMap stores={overlapping} />);
  expect(cluster.markers).toEqual(markers);
  fireEvent.click(screen.getByRole('button', { name: '매장 전체 다시 보기' }));
  expect(map.fitBounds).toHaveBeenCalledTimes(1);
});
