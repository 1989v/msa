import { act, cleanup, fireEvent, render, renderHook, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { headingDegrees, nearbyCandidates, useHeading } from '../heading';
import NearbyGuide from '../NearbyGuide';
import type { Site } from '../types';
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
const site: Site = {
  id: 'test',
  title: '궁',
  lat: 37,
  lon: 127,
  radius: 500,
  region: '서울',
  sidoCode: '11',
  level: 'map',
  aliases: [],
  contentIds: [],
  points: [
    {
      id: 'north',
      title: '북쪽 문',
      titleEn: 'North gate',
      description: '',
      sourceUrl: '',
      lat: 37.0005,
      lon: 127,
    },
    {
      id: 'south',
      title: '남쪽 문',
      titleEn: 'South gate',
      description: '',
      sourceUrl: '',
      lat: 36.9995,
      lon: 127,
    },
    { id: 'east', title: '동쪽 문', description: '', sourceUrl: '', lat: 37, lon: 127.001 },
  ],
};
const fix = () => ({ lat: 37, lon: 127, accuracy: 10, timestamp: Date.now() });
describe('consented direction and location candidates', () => {
  it('accepts only absolute orientation or valid iOS compass readings', () => {
    expect(headingDegrees({ alpha: 270, absolute: true } as DeviceOrientationEvent)).toBe(90);
    expect(headingDegrees({ alpha: 270, absolute: false } as DeviceOrientationEvent)).toBeNull();
    expect(
      headingDegrees({
        webkitCompassHeading: 135,
        webkitCompassAccuracy: 10,
      } as unknown as DeviceOrientationEvent),
    ).toBe(135);
    expect(
      headingDegrees({
        webkitCompassHeading: 135,
        webkitCompassAccuracy: -1,
      } as unknown as DeviceOrientationEvent),
    ).toBeNull();
    expect(
      headingDegrees({
        webkitCompassHeading: 135,
        webkitCompassAccuracy: 80,
      } as unknown as DeviceOrientationEvent),
    ).toBeNull();
  });
  it('recommends candidates in the viewing cone but does not recommend from uncertain, stale or outside locations', () => {
    expect(nearbyCandidates(site, fix(), 0).recommended).toBe('north');
    expect(nearbyCandidates(site, fix(), 180).recommended).toBe('south');
    expect(nearbyCandidates(site, fix(), null).recommended).toBeUndefined();
    for (const extra of [{ accuracy: 100 }, { lat: 38 }, { timestamp: Date.now() - 60000 }])
      expect(nearbyCandidates(site, { ...fix(), ...extra }, 0).recommended).toBeUndefined();
  });
  it('requests permission only on explicit start, handles denial, supports manual fallback and cleanup', async () => {
    const permission = vi.fn().mockResolvedValue('denied');
    vi.stubGlobal(
      'DeviceOrientationEvent',
      Object.assign(class {}, { requestPermission: permission }),
    );
    const { result } = renderHook(useHeading);
    expect(permission).not.toHaveBeenCalled();
    await act(async () => result.current.start());
    expect(result.current.error).toBe(true);
    expect(result.current.active).toBe(false);
    act(() => result.current.manual(45));
    expect(result.current.heading).toBe(45);
    act(() => result.current.stop());
    expect(result.current.heading).toBeNull();
    permission.mockResolvedValue('granted');
    await act(async () => result.current.start());
    const event = new Event('deviceorientationabsolute');
    Object.assign(event, { alpha: 270, absolute: true });
    act(() => window.dispatchEvent(event));
    expect(result.current.heading).toBe(90);
    act(() => result.current.stop());
    act(() => window.dispatchEvent(event));
    expect(result.current.heading).toBeNull();
  });
  it('lets the visitor select a nearby guide without auto-selecting during movement, and clears direction on stopping location', () => {
    const select = vi.fn();
    const { rerender } = render(
      <NearbyGuide site={site} fix={fix()} locationActive en onSelect={select} />,
    );
    expect(select).not.toHaveBeenCalled();
    fireEvent.change(screen.getByRole('combobox', { name: 'Viewing direction' }), {
      target: { value: '0' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'North gate · In your direction' }));
    expect(select).toHaveBeenCalledWith('north');
    rerender(
      <NearbyGuide
        site={site}
        fix={{ ...fix(), lat: 37.0001 }}
        locationActive
        en
        onSelect={select}
      />,
    );
    expect(select).toHaveBeenCalledOnce();
    rerender(<NearbyGuide site={site} fix={null} locationActive={false} en onSelect={select} />);
    expect(screen.queryByText('Nearby buildings')).toBeNull();
  });
});

it('expires direction recommendations after 30 seconds even without a new position or sensor event', () => {
  vi.useFakeTimers();
  try {
    render(<NearbyGuide site={site} fix={fix()} locationActive en onSelect={() => {}} />);
    fireEvent.change(screen.getByRole('combobox', { name: 'Viewing direction' }), {
      target: { value: '0' },
    });
    expect(
      screen.getByRole('button', { name: 'North gate · In your direction' }),
    ).toBeInTheDocument();
    act(() => vi.advanceTimersByTime(30002));
    expect(screen.queryByRole('button', { name: /In your direction/ })).toBeNull();
    expect(screen.getByText(/stale or too imprecise/)).toBeInTheDocument();
  } finally {
    cleanup();
    vi.useRealTimers();
  }
});

it('prioritizes Geunjeongjeon over nearby terraces when facing north in the palace courtyard', async () => {
  const { sites } = await import('../catalogue');
  const palace = sites.find((site) => site.id === 'gyeongbokgung')!;
  const augmented: Site = {
    ...palace,
    points: [
      ...palace.points,
      {
        id: 'terrace',
        title: '근정전 월대',
        kind: 'feature',
        lat: 37.5783,
        lon: 126.97696,
        description: '',
        sourceUrl: '',
      },
      {
        id: 'within-error',
        title: '위치 오차 안쪽',
        kind: 'building',
        lat: 37.57814,
        lon: 126.97696,
        description: '',
        sourceUrl: '',
      },
    ],
  };
  const result = nearbyCandidates(
    augmented,
    { lat: 37.57813, lon: 126.97696, accuracy: 6, timestamp: Date.now() },
    0,
  );
  expect(result.candidates.find((item) => item.point.id === result.recommended)?.point.title).toBe(
    '근정전',
  );
  expect(
    nearbyCandidates(
      augmented,
      { lat: 37.57813, lon: 126.97696, accuracy: 6, timestamp: Date.now() },
      180,
    ).candidates.find((item) => item.point.title === '근정문'),
  ).toBeDefined();
});

it('keeps Changgyeonggung greenhouse guidance active inside a square crop corner', async () => {
  const { sites, matchingSite } = await import('../catalogue');
  const { insideMap, distanceBearing, localMeters } = await import('../location');
  const palace = { ...sites.find((site) => site.title === '창경궁')!, radius: 450, center: undefined };
  const greenhouse = palace.points.find((point) => point.title.includes('대온실'))!;
  expect(greenhouse).toBeDefined();
  expect(distanceBearing(greenhouse, palace).distance).toBeGreaterThan(palace.radius);
  expect(insideMap(greenhouse, palace)).toBe(true);
  expect(
    nearbyCandidates(palace, { ...greenhouse, accuracy: 6, timestamp: Date.now() }, 0).reliable,
  ).toBe(true);
  expect(
    matchingSite({
      title: palace.title,
      contentId: palace.contentIds[0],
      latitude: greenhouse.lat,
      longitude: greenhouse.lon,
    })?.id,
  ).toBe(palace.id);
  const outside = {
    lat: palace.lat,
    lon: palace.lon + (palace.radius + 1) / (Math.cos((palace.lat * Math.PI) / 180) * 111320),
  };
  expect(insideMap(outside, palace)).toBe(false);
  expect(localMeters(outside, palace).x).toBeCloseTo(palace.radius + 1);
  expect(
    nearbyCandidates(palace, { ...outside, accuracy: 6, timestamp: Date.now() }, 0).recommended,
  ).toBeUndefined();
});
it('never suggests from future or invalid timestamps, outside fixes or poor accuracy', () => {
 for(const extra of [{timestamp:Date.now()+10000},{timestamp:NaN},{accuracy:100},{accuracy:-1},{lat:38}]) expect(nearbyCandidates(site,{...fix(),...extra},0).reliable).toBe(false);
});
it('keeps manual progress without location permission and stores only point IDs with undo', () => {
 localStorage.clear();
 const select=vi.fn();
 const {unmount}=render(<NearbyGuide site={site} fix={null} locationActive={false} en selected="north" onSelect={select}/>);
 fireEvent.click(screen.getByRole('button',{name:'North gate · Mark visited'}));
 expect(screen.getByText('Manually marked visits: 1 / 3')).toBeInTheDocument();
 expect(localStorage.getItem('tour-guide-visited:test')).toBe('["north"]');
 expect(select).not.toHaveBeenCalled();unmount();
 render(<NearbyGuide site={site} fix={null} locationActive={false} en selected="north" onSelect={select}/>);
 fireEvent.click(screen.getByRole('button',{name:'North gate · Undo visit'}));
 expect(localStorage.getItem('tour-guide-visited:test')).toBe('[]');localStorage.clear();
});
it('offers nearest and unvisited guides on request without overriding manual selection', () => {
 localStorage.clear();const select=vi.fn();
 const {rerender}=render(<NearbyGuide site={site} fix={fix()} locationActive en selected="east" onSelect={select}/>);
 expect(select).not.toHaveBeenCalled();
 fireEvent.click(screen.getByRole('button',{name:'Open nearest guide'}));expect(select).toHaveBeenCalledTimes(1);
 fireEvent.click(screen.getByRole('button',{name:'Open next guide'}));expect(select.mock.calls[1][0]).not.toBe(select.mock.calls[0][0]);
 fireEvent.click(screen.getByRole('button',{name:'동쪽 문 · Mark visited'}));
 rerender(<NearbyGuide site={site} fix={{...fix(),timestamp:Date.now()-60000}} locationActive en selected="east" onSelect={select}/>);
 expect(screen.queryByRole('button',{name:'Open nearest guide'})).not.toBeInTheDocument();
 expect(screen.queryByRole('button',{name:'Open next guide'})).not.toBeInTheDocument();
 localStorage.clear();
});
it.each([['ja','最寄りの解説を開く'],['zh-CN','打开最近地点解说']] as const)('localizes nearby actions in %s', (lang,name) => {
 render(<NearbyGuide site={site} fix={fix()} locationActive en lang={lang} selected="north" onSelect={()=>{}}/>);
 expect(screen.getByRole('button',{name})).toBeInTheDocument();
});
