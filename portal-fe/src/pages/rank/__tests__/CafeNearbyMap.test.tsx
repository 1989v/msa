import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import CafeNearbyMap from '../CafeNearbyMap';
import { mountPlaceMap, type PinOptions, type PlaceMap } from '../../place/placeMap';
import type { CafeNearbyBranch } from '../../../api/rankingApi';
// 지도는 사람이 화면을 만진 뒤에 부른다
Object.defineProperty(navigator, 'userActivation', { configurable: true, value: { hasBeenActive: true } });
type FakePin = PinOptions & { current: string; label: string; removed: boolean };
const fake = vi.hoisted(() => ({ clusters: [] as { ids: string[]; alone: string | null }[] }));
vi.mock('../../place/maps/mapGate', () => ({ mapsEnabled: () => true, onMapRejected: () => () => {} }));
vi.mock('../../place/placeMap', () => ({
  mountPlaceMap: vi.fn(), placeMapEnabled: () => true,
  createPinClusterer: () => ({ set: (items: { id: string }[], alone: string | null = null) => { fake.clusters.push({ ids: items.map(item => item.id), alone }); }, destroy() {} }),
}));
const offline = () => vi.mocked(mountPlaceMap).mockImplementation((_host, { onError }) => { onError(); return () => {}; });
const branches: CafeNearbyBranch[] = [
  { storeKey: 'a', brandSlug: 'starbucks', brandName: '스타벅스', displayName: '스타벅스 항동점', address: '서울', latitude: 37.48, longitude: 126.824, distanceM: 100 },
  { storeKey: 'b', brandSlug: 'parisbaguette', brandName: '파리바게뜨', displayName: '파리바게뜨 구로항동점', address: '서울', latitude: 37.481, longitude: 126.825, distanceM: 200 },
];
beforeEach(() => { vi.mocked(mountPlaceMap).mockReset(); fake.clusters.length = 0; });
describe('visible nearby coordinate map', () => {
  it('retries a failed map only on demand and keeps the selected coordinate pin', async () => {
    offline();
    render(<CafeNearbyMap stores={branches} selectedStoreKey="b" />);
    expect(mountPlaceMap).toHaveBeenCalledTimes(1);
    const retry = screen.getByRole('button', { name: '지도 다시 불러오기' });
    expect(screen.getByRole('button', { name: '2. 파리바게뜨 구로항동점 카드 보기' })).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(retry);
    expect(mountPlaceMap).toHaveBeenCalledTimes(2);
    expect(vi.mocked(mountPlaceMap).mock.calls[1][1].freeOnly).toBe(true);
    expect(screen.getByRole('button', { name: '지도 다시 불러오기' })).toBeInTheDocument();
    await act(async () => {});
    expect(mountPlaceMap).toHaveBeenCalledTimes(2);
  });
  it('pairs keyboard and pointer fallback pins with stable store keys', async () => {
    offline();
    const select = vi.fn();
    const view = render(<CafeNearbyMap stores={branches} onSelect={select} selectedStoreKey="b" />);
    const pin = screen.getByRole('button', { name: '2. 파리바게뜨 구로항동점 카드 보기' });
    expect(pin).toHaveAttribute('aria-pressed', 'true');
    fireEvent.keyDown(pin, { key: 'Enter' });
    expect(select).toHaveBeenCalledWith(branches[1]);
    fireEvent.click(screen.getByRole('button', { name: '1. 스타벅스 항동점 카드 보기' }));
    expect(select).toHaveBeenLastCalledWith(branches[0]);
    fireEvent.click(screen.getByRole('button', { name: '매장 전체 다시 보기' }));
    expect(mountPlaceMap).toHaveBeenCalledTimes(1);
    expect(vi.mocked(mountPlaceMap).mock.calls[0][1].legacyProvider).toBe(true);
    expect(view.container.textContent).not.toContain('37.51234567');
  });
  it('keeps the numbers of stores in one building apart and each number above every touch area', () => {
    offline();
    const select = vi.fn();
    const building = Array.from({ length: 12 }, (_, index) => ({ ...branches[0], storeKey: `same-${index}`, displayName: `같은 건물 ${index + 1}호점`, latitude: 37.48 + (index % 3) * 0.000001, longitude: 126.824 }));
    const view = render(<CafeNearbyMap stores={[...building, branches[1]]} onSelect={select} />);
    const centres = [...view.container.querySelectorAll('.cafe-map-pin circle')].map(circle => [Number(circle.getAttribute('cx')), Number(circle.getAttribute('cy'))]);
    expect(centres).toHaveLength(13);
    const closest = Math.min(...centres.flatMap(([x, y], index) => centres.slice(index + 1).map(([otherX, otherY]) => Math.hypot(x - otherX, y - otherY))));
    expect(closest).toBeGreaterThanOrEqual(22);
    const drawn = [...view.container.querySelector('.cafe-coordinate-map')!.children].map(node => node.getAttribute('class') ?? '');
    expect(drawn.lastIndexOf('cafe-map-hit-area')).toBeLessThan(drawn.indexOf('cafe-map-pin'));
    fireEvent.click(view.container.querySelectorAll('.cafe-map-hit-area')[3]);
    expect(select).toHaveBeenLastCalledWith(building[3]);
  });
  it('shows public branch pins immediately while the street-map SDK is unavailable', async () => {
    offline();
    const view = render(<CafeNearbyMap stores={branches} />);
    expect(screen.getByRole('group', { name: '매장 좌표 위치도' })).toBeInTheDocument();
    expect(view.container.querySelectorAll('circle')).toHaveLength(2);
    expect(screen.getByText(/고유 지점 2곳 · 브랜드 2개/)).toBeInTheDocument();
    await screen.findByText(/좌표 위치도 · 실제 도로 지도가 아닙니다/);
    expect(view.container.querySelectorAll('circle')).toHaveLength(2);
    expect(screen.getByText(/실제 도로 지도가 아닙니다/)).toBeInTheDocument();
  });
  it('attributes supplemental positions to the official Seoul license snapshot', async () => {
    offline();
    const source = { sourceId: 'seoul-food-license', label: '서울특별시 휴게음식점 인허가', url: 'https://data.seoul.go.kr/dataList/OA-23059/S/1/datasetView.do', sourceAsOf: '2026-11-29', fetchedAt: '2026-11-29T11:12:00Z', eligibleRecords: 3973, sourceRecords: 149015, districts: 25, state: 'CURRENT' as const };
    render(<CafeNearbyMap stores={[{ ...branches[0], supplementSource: source, sourceRecordKey: 'license-1' }]} />);
    expect(screen.getByRole('link', { name: /서울특별시 휴게음식점 인허가/ })).toHaveAttribute('href', source.url);
    expect(screen.getByText(/서울 보충 좌표 · 기준일 2026-11-29/)).toBeInTheDocument();
    await screen.findByText(/좌표 위치도 · 실제 도로 지도가 아닙니다/);
  });
  it('keeps all off-page locations and replaces coordinates when results change', async () => {
    offline();
    const view = render(<CafeNearbyMap stores={branches} limited />);
    await waitFor(() => expect(screen.getByText(/일부만 표시한 고유 지점 2곳/)).toBeInTheDocument());
    view.rerender(<CafeNearbyMap stores={[branches[1]]} />);
    expect(view.container.querySelectorAll('circle')).toHaveLength(1);
    expect(screen.getByText(/고유 지점 1곳 · 브랜드 1개/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /스타벅스 항동점/ })).not.toBeInTheDocument();
    await screen.findByText(/좌표 위치도 · 실제 도로 지도가 아닙니다/);
  });
});

describe('street map', () => {
  const pins: FakePin[] = [];
  const setView = vi.fn(); const moveTo = vi.fn(); const fit = vi.fn(); let zoom = 15;
  const map = { zoom: () => zoom, setView, moveTo, fit, addPin: (options: PinOptions) => {
    const pin: FakePin = { ...options, current: options.className, label: options.text ?? '', removed: false }; pins.push(pin);
    return { setClassName: (c: string) => { pin.current = c; }, setText: (t: string) => { pin.label = t; }, setPosition() {}, setZIndex() {}, setVisible() {}, remove: () => { pin.removed = true; } };
  } } as unknown as PlaceMap;
  beforeEach(() => {
    pins.length = 0; zoom = 15; [setView, moveTo, fit].forEach(mock => mock.mockClear());
    vi.mocked(mountPlaceMap).mockImplementation((_host, { onReady }) => { onReady(map); return () => {}; });
  });
  const at = (store: CafeNearbyBranch) => ({ lat: store.latitude, lng: store.longitude });

  it('connects pin clicks and selected cards using only public store positions, on one map', () => {
    const select = vi.fn();
    const view = render(<CafeNearbyMap stores={branches} onSelect={select} />);
    expect(pins.map(pin => pin.position)).toEqual(branches.map(at));
    expect(fit).toHaveBeenLastCalledWith(branches.map(at), 40, 15);
    act(() => pins[1].onClick!()); expect(select).toHaveBeenCalledWith(branches[1]);
    view.rerender(<CafeNearbyMap stores={branches} selectedStoreKey="b" onSelect={select} />);
    expect(setView).toHaveBeenLastCalledWith(at(branches[1]), 17);
    zoom = 18; view.rerender(<CafeNearbyMap stores={branches} selectedStoreKey="a" onSelect={select} />);
    expect(moveTo).toHaveBeenLastCalledWith(at(branches[0]), true);
    const fits = fit.mock.calls.length;
    fireEvent.click(screen.getByRole('button', { name: '매장 전체 다시 보기' }));
    expect(fit).toHaveBeenCalledTimes(fits + 1);
    // 순서만 바뀐 같은 매장은 번호만 고치고 화면을 옮기지 않는다
    const moves = moveTo.mock.calls.length;
    view.rerender(<CafeNearbyMap stores={[]} selectedStoreKey="a" onSelect={select} />);
    view.rerender(<CafeNearbyMap stores={[...branches].reverse()} selectedStoreKey="a" onSelect={select} />);
    expect(pins).toHaveLength(2); expect(pins.map(pin => pin.label)).toEqual(['2', '1']);
    expect(moveTo).toHaveBeenCalledTimes(moves);
    expect(mountPlaceMap).toHaveBeenCalledTimes(1);
  });
  it('keeps the selected store out of clusters and restores it when shown again', async () => {
    const view = render(<CafeNearbyMap stores={branches} selectedStoreKey="b" />);
    expect(fake.clusters.at(-1)).toEqual({ ids: ['a', 'b'], alone: 'b' });
    expect(fit).not.toHaveBeenCalled();
    expect(pins[1].current).toContain('is-active'); expect(pins[0].current).toContain('is-faded');
    view.rerender(<CafeNearbyMap stores={branches} selectedStoreKey="b" visible={false} />);
    setView.mockClear();
    view.rerender(<CafeNearbyMap stores={branches} selectedStoreKey="b" visible />);
    await waitFor(() => expect(setView).toHaveBeenCalledWith(at(branches[1]), 17));
    expect(mountPlaceMap).toHaveBeenCalledTimes(1); expect(pins).toHaveLength(2);
    view.rerender(<CafeNearbyMap stores={branches} />);
    expect(fake.clusters.at(-1)!.alone).toBeNull();
  });
  it('does not call the map while hidden or without stores', () => {
    const view = render(<CafeNearbyMap stores={branches} visible={false} />);
    view.rerender(<CafeNearbyMap stores={[]} visible />);
    expect(mountPlaceMap).not.toHaveBeenCalled();
    view.rerender(<CafeNearbyMap stores={branches} visible />);
    expect(mountPlaceMap).toHaveBeenCalledTimes(1);
  });
});

// Trusted activation is covered by useMapNeeded.test.tsx.
vi.mock('../../place/maps/useMapNeeded', async (original) => ({ ...await original<typeof import("../../place/maps/useMapNeeded")>(), canRequestMap: () => true, useMapIntent: () => ({ requested: true, request: vi.fn() }) }));
