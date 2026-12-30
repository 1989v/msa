import { act, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import NearbyExplore from '../NearbyExplore';
import type { ExploreItem } from '../exploreItems';
import { mountPlaceMap, type PinOptions, type PlaceMap } from '../placeMap';
// 지도는 사람이 화면을 만진 뒤에 부른다
Object.defineProperty(navigator, 'userActivation', { configurable: true, value: { hasBeenActive: true } });
const media = vi.hoisted(() => ({ wide: false }));
vi.mock('../useMediaQuery', () => ({ useMediaQuery: () => media.wide }));
vi.mock('../../../analytics/TrackedLink', () => ({ default: ({ children, to }: { children: React.ReactNode; to: string }) => <a href={to}>{children}</a> }));
vi.mock('../placeMap', () => ({ mountPlaceMap: vi.fn() }));
function items(count = 25): ExploreItem[] {
  return Array.from({ length: count }, (_, index) => ({
    id: String(index), title: `장소 ${index + 1}`, kind: index < 17 ? 'sight' : 'stay',
    sameCategory: false, latitude: null, longitude: null, distanceMeters: index * 100,
    imageUrl: null, category: null, source: null, sectionId: 'NEARBY_ATTRACTIONS',
    sectionIndex: 0, itemIndex: index, number: index + 1,
  }));
}
const props = { items: items(), center: null, centerTitle: '기준 장소', showMap: false, lang: 'ko' as const, viewId: 'view', screenRef: 'ref' };
beforeEach(() => { media.wide = false; });
describe('NearbyExplore results', () => {
  it('shows eight mobile rows and announces the visible count', () => {
    render(<NearbyExplore {...props} />);
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(8);
    expect(screen.getByRole('status')).toHaveTextContent('주변 25곳 중 8곳 표시');
    expect(screen.getByRole('button', { name: '전체 25' })).toHaveAttribute('aria-controls', screen.getByRole('list').id);
  });
  it('adds eight at a time and focuses the first new place, including the final batch', () => {
    render(<NearbyExplore {...props} />);
    fireEvent.click(screen.getByRole('button', { name: '주변 장소 8곳 더 보기' }));
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(16);
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')[8]).toHaveFocus();
    fireEvent.click(screen.getByRole('button', { name: '주변 장소 8곳 더 보기' }));
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(24);
    fireEvent.click(screen.getByRole('button', { name: '주변 장소 1곳 더 보기' }));
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(25);
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')[24]).toHaveFocus();
    expect(screen.queryByRole('button', { name: /더 보기/ })).not.toBeInTheDocument();
  });
  it('resets the mobile limit when switching category', () => {
    render(<NearbyExplore {...props} />);
    fireEvent.click(screen.getByRole('button', { name: '주변 장소 8곳 더 보기' }));
    fireEvent.click(screen.getByRole('button', { name: '숙소 8' }));
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(8);
    expect(screen.getByRole('button', { name: '숙소 8' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByRole('status')).toHaveTextContent('주변 8곳 중 8곳 표시');
    fireEvent.click(screen.getByRole('button', { name: '전체 25' }));
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(8);
  });
  it('falls back to all when refreshed data omits the selected category', () => {
    const { rerender } = render(<NearbyExplore {...props} />);
    fireEvent.click(screen.getByRole('button', { name: '숙소 8' }));
    rerender(<NearbyExplore {...props} items={items(4)} />);
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(4);
    expect(screen.getByRole('button', { name: '전체 4' })).toHaveAttribute('aria-pressed', 'true');
  });
  it('shows all rows on wide screens with English counts', () => {
    media.wide = true;
    render(<NearbyExplore {...props} lang="en" />);
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(25);
    expect(screen.getByRole('status')).toHaveTextContent('Showing 25 of 25 nearby places');
    expect(screen.queryByRole('button', { name: /Show.*more/ })).not.toBeInTheDocument();
  });
});

describe('NearbyExplore map', () => {
  const pins = new Map<string, PinOptions & { visible: boolean; current: string }>();
  const fit = vi.fn();
  let seen: () => void; let fail: () => void;
  const map = { fit, view: () => null, zoom: () => 15, addPin: (options: PinOptions) => {
    const pin = { ...options, visible: true, current: options.className }; pins.set(options.title, pin);
    return { setClassName: (c: string) => { pin.current = c; }, setVisible: (v: boolean) => { pin.visible = v; }, setZIndex() {}, setText() {}, setPosition() {}, remove() {} };
  } } as unknown as PlaceMap;
  const plotted = items().map((item, index) => ({ ...item, latitude: 37.5 + index / 100, longitude: 127 }));
  const mapProps = { ...props, items: plotted, center: { lat: 37.5, lng: 127 }, showMap: true };
  beforeEach(() => {
    pins.clear(); fit.mockClear();
    vi.mocked(mountPlaceMap).mockReset().mockImplementation((_host, options) => { fail = options.onError; options.onReady(map); return () => {}; });
    vi.stubGlobal('IntersectionObserver', vi.fn(function (callback: IntersectionObserverCallback) {
      seen = () => act(() => callback([{ isIntersecting: true, intersectionRatio: 0.2 } as IntersectionObserverEntry], {} as IntersectionObserver));
      return { observe: vi.fn(), disconnect: vi.fn() };
    }));
  });
  afterEach(() => vi.unstubAllGlobals());

  it('asks for the map only after its box is on screen, and only once', () => {
    const view = render(<NearbyExplore {...mapProps} />);
    expect(screen.getByRole('application', { name: '기준 장소 주변 지도' })).toBeInTheDocument();
    expect(mountPlaceMap).not.toHaveBeenCalled();
    expect(screen.getByRole('link', { name: '© OpenStreetMap contributors' })).toHaveAttribute('href', 'https://www.openstreetmap.org/copyright');
    expect(screen.getByRole('link', { name: 'ODbL · 출처' })).toHaveAttribute('href', '/place-osm/README.txt');
    seen();
    expect(mountPlaceMap).toHaveBeenCalledOnce();
    fireEvent.click(screen.getByRole('button', { name: '숙소 8' }));
    view.rerender(<NearbyExplore {...mapProps} center={{ lat: 37.6, lng: 127.1 }} />);
    expect(mountPlaceMap).toHaveBeenCalledOnce();
  });
  it('filters pins with the chips and opens the row of the pressed pin', () => {
    render(<NearbyExplore {...mapProps} />); seen();
    // 이 장소 + 가까운 12곳에 맞춘다
    expect(fit.mock.lastCall![0]).toHaveLength(13);
    fireEvent.click(screen.getByRole('button', { name: '숙소 8' }));
    expect(pins.get('장소 1')!.visible).toBe(false); expect(pins.get('장소 20')!.visible).toBe(true);
    expect(fit.mock.lastCall![0]).toHaveLength(9);
    fireEvent.click(screen.getByRole('button', { name: '전체 25' }));
    act(() => pins.get('장소 20')!.onClick!());
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(25);
    expect(pins.get('장소 20')!.current).toContain('is-active'); expect(pins.get('장소 1')!.current).not.toContain('is-active');
  });
  it('replaces a failed map with a sentence and keeps the list', () => {
    render(<NearbyExplore {...mapProps} />); seen(); act(() => fail());
    expect(screen.getByText('지도를 표시할 수 없어 목록만 보여 줍니다')).toBeInTheDocument();
    expect(screen.queryByRole('application')).toBeNull();
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(8);
    fireEvent.click(screen.getByRole('button', { name: '지도 다시 불러오기' }));
    expect(mountPlaceMap).toHaveBeenCalledTimes(2);
    expect(vi.mocked(mountPlaceMap).mock.calls[1][1].freeOnly).toBe(true);
    expect(within(document.querySelector<HTMLElement>('.place-explore-list')!).getAllByRole('link')).toHaveLength(8);
  });
});

// Trusted activation is covered by useMapNeeded.test.tsx.
vi.mock('../maps/useMapNeeded', async (original) => ({ ...await original<typeof import("../maps/useMapNeeded")>(), canRequestMap: () => true, useMapIntent: () => ({ requested: true, request: vi.fn() }) }));
