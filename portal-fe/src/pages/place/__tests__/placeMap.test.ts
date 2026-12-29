import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { acquireMapLoad } from '../../../api/placeApi';
import { openEngine } from '../maps/openEngine';
import type { MapSdk } from '../maps/mapEngine';
import { createPinClusterer, groupByScreen, mountPlaceMap, type PlaceMap } from '../placeMap';
// Gate policy is covered by mapGate.test.ts; these fixtures model free SDK success and failure.
vi.mock('../../../api/placeApi', async (original) => ({ ...await original<typeof import('../../../api/placeApi')>(), acquireMapLoad: vi.fn(async () => 'NAVER') }));
// 사람 확인은 visitorToken.test.ts 가 본다
vi.mock('../maps/visitorToken', () => ({ visitorToken: vi.fn(async () => undefined) }));
vi.mock('../maps/openEngine', () => ({ openEngine: { load: vi.fn(async () => { throw new Error('WebGL2 unavailable'); }) } }));

type Listener = () => void;
/** 확인한 SDK 동작을 흉내 낸다 — 옮기는 호출 안에서 zoom_changed 가 바로 온다. */
function fakeSdk() {
  const listeners = new Map<unknown, Map<string, Set<Listener>>>();
  const emit = (target: unknown, name: string) => listeners.get(target)?.get(name)?.forEach((run) => run());
  const maps: { zoom: number; destroy: ReturnType<typeof vi.fn>; options: Record<string, unknown>; fitBounds: ReturnType<typeof vi.fn>; panTo: ReturnType<typeof vi.fn> }[] = [];
  const markers: { visible: boolean; removed: boolean; options: { title: string; icon: { content: HTMLElement; anchor: { y: number } } } }[] = [];
  const sdk = {
    LatLng: class { a: number; b: number; constructor(a: number, b: number) { this.a = a; this.b = b; } lat() { return this.a; } lng() { return this.b; } },
    LatLngBounds: class {},
    Size: class {},
    Map: class {
      zoom: number; center: unknown; options: Record<string, unknown>;
      constructor(_host: HTMLElement, options: { zoom: number; center: unknown }) { this.zoom = options.zoom; this.center = options.center; this.options = { ...options }; maps.push(this as never); }
      getZoom() { return this.zoom; } getCenter() { return this.center; }
      getBounds() { return { getNE: () => new sdk.LatLng(37.6, 127.1) }; }
      setCenter(center: unknown) { this.center = center; }
      setZoom(zoom: number) { this.zoom = zoom; emit(this, 'zoom_changed'); }
      fitBounds = vi.fn((_bounds: unknown, options: { maxZoom: number }) => { this.zoom = options.maxZoom; emit(this, 'zoom_changed'); });
      panTo = vi.fn(); setSize = vi.fn(); destroy = vi.fn();
    },
    Marker: class {
      visible = true; removed = false; options: unknown;
      constructor(options: unknown) { this.options = options; markers.push(this as never); }
      setVisible(visible: boolean) { this.visible = visible; } setMap() { this.removed = true; } setPosition() {} setZIndex() {}
    },
    Event: {
      addListener: (target: unknown, name: string, run: Listener) => {
        const byName = listeners.get(target) ?? new Map<string, Set<Listener>>(); listeners.set(target, byName);
        const set = byName.get(name) ?? new Set<Listener>(); byName.set(name, set); set.add(run);
        return { set, run };
      },
      removeListener: ({ set, run }: { set: Set<Listener>; run: Listener }) => set.delete(run),
      clearInstanceListeners: (target: unknown) => listeners.delete(target),
    },
  };
  return { sdk, maps, markers, emit };
}

let fake: ReturnType<typeof fakeSdk>;
const host = () => {
  const element = document.createElement('div');
  element.getBoundingClientRect = () => ({ left: 0, top: 0, width: 360, height: 288 }) as DOMRect;
  return document.body.appendChild(element);
};
const mount = async (extra: { embedded?: boolean } = {}, element = host()) => {
  const onError = vi.fn(); let map!: PlaceMap;
  const dispose = mountPlaceMap(element, { lang: 'ko', center: { lat: 37.5, lng: 127 }, zoom: 7, ...extra, onReady: (ready) => { map = ready; }, onError });
  await vi.waitFor(() => expect(map).toBeDefined());
  return { map, dispose, onError, element };
};
beforeEach(() => { fake = fakeSdk(); vi.mocked(openEngine.load).mockResolvedValue(fake.sdk as unknown as MapSdk); Object.defineProperty(window, 'naver', { configurable: true, value: { maps: fake.sdk } }); });
afterEach(() => { Reflect.deleteProperty(window, 'naver'); document.body.replaceChildren(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe('mountPlaceMap', () => {
  it('핀 하나를 누르면 SDK 와 버튼이 함께 알려도 한 번만 부르고, 다음 누름은 다시 부른다', async () => {
    const { map } = await mount(); const onClick = vi.fn(); let now = 1000;
    vi.spyOn(performance, 'now').mockImplementation(() => now);
    map.addPin({ position: { lat: 37.5, lng: 127 }, title: '경복궁', className: 'place-pin--dot', onClick });
    const marker = fake.markers[0]; const button = marker.options.icon.content;
    button.click(); now += 5; fake.emit(marker, 'click');
    expect(onClick).toHaveBeenCalledTimes(1);
    now += 1000; fake.emit(marker, 'click');
    expect(onClick).toHaveBeenCalledTimes(2);
    expect(button.getAttribute('aria-label')).toBe('경복궁');
  });
  it('위에 놓인 핀의 상자가 이웃 핀을 덮어도 누른 자리에서 그림이 가까운 핀을 부른다', async () => {
    const { map, element } = await mount(); const upper = vi.fn(); const lower = vi.fn(); let now = 1000;
    vi.spyOn(performance, 'now').mockImplementation(() => now);
    const pinAt = (x: number, onClick: () => void) => {
      map.addPin({ position: { lat: 37.5, lng: 127 }, title: String(x), className: 'place-pin--dot', onClick });
      const button = fake.markers.at(-1)!.options.icon.content;
      const rect = (size: number) => () => new DOMRect(x - size / 2, 100 - size / 2, size, size);
      button.getBoundingClientRect = rect(32); button.firstElementChild!.getBoundingClientRect = rect(22);
      return button;
    };
    pinAt(100, lower); const top = pinAt(114, upper);
    const press = (x: number) => { now += 1000; element.dispatchEvent(new MouseEvent('pointerdown', { clientX: x, clientY: 100 })); top.click(); };
    press(101);
    expect(lower).toHaveBeenCalledOnce(); expect(upper).not.toHaveBeenCalled();
    press(112);
    expect(upper).toHaveBeenCalledOnce(); expect(lower).toHaveBeenCalledOnce();
    now += 1000; top.click();
    expect(upper).toHaveBeenCalledTimes(2);
    const same = vi.fn(); const covering = pinAt(100, same);
    now += 1000; element.dispatchEvent(new MouseEvent('pointerdown', { clientX: 100, clientY: 100 })); covering.click();
    expect(same).toHaveBeenCalledOnce(); expect(lower).toHaveBeenCalledOnce();
  });
  it('이 층이 옮긴 것은 사용자 이동으로 알리지 않고, 끌기와 확대만 알린다', async () => {
    const { map } = await mount(); const moved = vi.fn(); map.onUserMove(moved);
    map.fit([{ lat: 37, lng: 126 }, { lat: 38, lng: 128 }], 48, 16);
    map.setView({ lat: 37, lng: 127 }, 12);
    expect(moved).not.toHaveBeenCalled();
    fake.emit(fake.maps[0], 'dragend'); fake.emit(fake.maps[0], 'zoom_changed');
    expect(moved).toHaveBeenCalledTimes(2);
  });
  it('점이 한 곳에 모이면 범위 맞춤 대신 그 자리를 최대 줌으로 본다', async () => {
    const { map } = await mount();
    map.fit([{ lat: 37.5, lng: 127 }, { lat: 37.5, lng: 127 }], 48, 16);
    expect(fake.maps[0].fitBounds).not.toHaveBeenCalled(); expect(map.zoom()).toBe(16);
    expect(map.view()).toMatchObject({ lat: 37.5, lng: 127 });
  });
  it('글 사이 지도는 터치 기기에서 한 손가락이면 안내만 보이고, 두 손가락이면 손가락을 따라온다', async () => {
    vi.stubGlobal('matchMedia', () => ({ matches: true }));
    const { element, dispose } = await mount({ embedded: true });
    expect(fake.maps[0].options).toMatchObject({ draggable: false, scrollWheel: false, pinchZoom: false, disableTwoFingerTapZoom: true });
    const tile = element.appendChild(document.createElement('div'));
    const touch = (type: string, ...fingers: [number, number][]) => { const event = Object.assign(new Event(type, { bubbles: true, cancelable: true }), { touches: fingers.map(([clientX, clientY]) => ({ clientX, clientY, target: tile })) }); tile.dispatchEvent(event); return event; };
    const center = () => (fake.maps[0] as unknown as { center: { lat(): number; lng(): number } }).center;
    touch('touchstart', [100, 200]); expect(touch('touchmove', [100, 150]).defaultPrevented).toBe(false);
    expect(center().lng()).toBe(127); expect(center().lat()).toBe(37.5);
    expect(element.querySelector('.place-map-touch-hint')).toHaveClass('is-shown');
    touch('touchstart', [100, 144], [260, 144]);
    expect(element.querySelector('.place-map-touch-hint')).not.toHaveClass('is-shown');
    // 줌 7 에서 32768px 이 경도 360도 — 왼쪽으로 91px 밀면 가운데가 동쪽으로 1도 간다
    expect(touch('touchmove', [9, 144], [169, 144]).defaultPrevented).toBe(true);
    expect(center().lng()).toBeCloseTo(128, 2); expect(center().lat()).toBeCloseTo(37.5, 5); expect(fake.maps[0].zoom).toBe(7);
    touch('touchmove', [9, 244], [169, 244]);
    expect(center().lat()).toBeCloseTo(38.366, 2);
    // 간격이 1.5배가 되면 한 단계 확대하고, 손가락 사이에 있던 곳은 그 자리에 남는다
    touch('touchstart', [80, 144], [280, 144]); const held = center().lng();
    touch('touchmove', [30, 144], [330, 144]);
    expect(fake.maps[0].zoom).toBe(8); expect(center().lng()).toBeCloseTo(held, 6);
    touch('touchmove', [90, 144], [270, 144]);
    expect(fake.maps[0].zoom).toBe(7);
    // 확대하며 손가락 밑의 타일이 지워져도 끝까지 따라간다
    tile.remove(); const kept = center().lng();
    expect(touch('touchmove', [181, 144], [361, 144]).defaultPrevented).toBe(true); expect(center().lng()).toBeCloseTo(kept - 1, 2);
    // 손가락 하나를 먼저 떼도 안내는 다시 뜨지 않는다
    touch('touchmove', [90, 144]);
    expect(element.querySelector('.place-map-touch-hint')).not.toHaveClass('is-shown');
    dispose();
    expect(element.querySelector('.place-map-touch-hint')).toBeNull(); expect(fake.maps[0].destroy).toHaveBeenCalledOnce();
  });
  it('SDK 를 하나도 못 받으면 지도를 만들지 않고 실패를 한 번 알린다', async () => {
    vi.mocked(acquireMapLoad).mockResolvedValueOnce('OPEN');
    vi.mocked(openEngine.load).mockRejectedValueOnce(new Error('unavailable'));
    const onError = vi.fn(); const onReady = vi.fn();
    mountPlaceMap(host(), { lang: 'ko', center: { lat: 37.5, lng: 127 }, zoom: 7, onReady, onError });
    await vi.waitFor(() => expect(onError).toHaveBeenCalledOnce());
    expect(onReady).not.toHaveBeenCalled(); expect(fake.maps).toHaveLength(0);
  });
});

describe('묶음', () => {
  const near = [{ position: { lat: 37.5, lng: 127 } }, { position: { lat: 37.5001, lng: 127.0001 } }, { position: { lat: 35.1, lng: 129 } }];
  it('화면에서 가까운 것만 묶고 확대하면 풀린다', () => {
    expect(groupByScreen(near, 10, 44).map((g) => g.length)).toEqual([2, 1]);
    expect(groupByScreen(near, 20, 44).map((g) => g.length)).toEqual([1, 1, 1]);
  });
  it('묶인 핀은 숨기고 수를 적은 원을 보이며, 고른 곳은 묶지 않는다', async () => {
    const { map } = await mount(); map.setView({ lat: 37.5, lng: 127 }, 10);
    const onClick = vi.fn(); const clusterer = createPinClusterer(map, { title: (count) => `${count}곳`, onClick });
    const items = near.map((item, index) => ({ id: String(index), position: item.position, pin: map.addPin({ position: item.position, title: String(index), className: 'x' }) }));
    clusterer.set(items);
    expect(fake.markers.slice(0, 3).map((m) => m.visible)).toEqual([false, false, true]);
    const circle = fake.markers[3];
    expect(circle.options.title).toBe('2곳'); expect(circle.options.icon.content.textContent).toBe('2');
    circle.options.icon.content.click();
    expect(onClick.mock.calls[0][0]).toHaveLength(2);
    map.setView({ lat: 37.5, lng: 127 }, 20);
    expect(fake.markers.slice(0, 3).map((m) => m.visible)).toEqual([true, true, true]); expect(circle.removed).toBe(true);
    map.setView({ lat: 37.5, lng: 127 }, 10); clusterer.set(items, '1');
    expect(fake.markers.slice(0, 3).map((m) => m.visible)).toEqual([true, true, true]);
    clusterer.destroy(); expect(fake.markers.slice(3).every((m) => m.removed)).toBe(true);
  });
});
