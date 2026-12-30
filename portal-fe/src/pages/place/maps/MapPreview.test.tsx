import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import MapWaitHint from './MapWaitHint';
import { previewLayout } from './previewProjection';
afterEach(cleanup);
const places = [{ title: '경복궁', latitude: 37.5796, longitude: 126.977 }, { title: '종묘', latitude: 37.574, longitude: 126.994 }];
it('shows public places before explicit map activation', () => {
 const request = vi.fn();
 const { container, rerender } = render(<MapWaitHint lang="ko" places={places} onRequest={request} />);
 expect(request).not.toHaveBeenCalled();
 expect(screen.getByRole('group')).toBeInTheDocument();
 expect(container.querySelector('.place-map-preview-legend')).toHaveTextContent('경복궁');
 fireEvent.click(screen.getByRole('button', { name: '지도에서 탐색' }));
 expect(request).toHaveBeenCalledTimes(1);
 rerender(<MapWaitHint lang="en" places={places} requested onRequest={request} />);
 expect(screen.getByRole('status')).toHaveTextContent('Loading the map');
 expect(screen.queryByRole('button', { name: 'Explore map' })).not.toBeInTheDocument();
});
it('projects east right and north up with a local scale', () => {
 const layout = previewLayout(places);
 expect(layout.national).toBe(false);
 expect(layout.pins[0].x).toBeLessThan(layout.pins[1].x);
 expect(layout.pins[0].y).toBeLessThan(layout.pins[1].y);
 expect(layout.scaleWidth).toBeGreaterThan(0);
 expect(layout.scaleWidth).toBeLessThanOrEqual(100);
});
it('uses national coastline scale and excludes invalid coordinates', () => {
 expect(previewLayout([...places, { title: '제주', latitude: 33.4, longitude: 126.5 }]).national).toBe(true);
 expect(previewLayout([{ title: '없음', latitude: null, longitude: null }, { title: 'invalid', latitude: NaN, longitude: 127 }]).pins).toHaveLength(0);
});
it('keeps the current public place and declutters overlapping coordinates', () => {
 const clustered = Array.from({ length: 20 }, (_, i) => ({ title: `Place ${i}`, latitude: 37.57, longitude: 126.98, current: i === 19 }));
 const layout = previewLayout(clustered);
 expect(layout.pins).toHaveLength(1);
 expect(layout.pins[0].title).toBe('Place 19');
});
it('labels every visible pin and describes distances only with a local selected anchor', () => {
 const { container, rerender } = render(<MapWaitHint lang="en" places={places.map((p, i) => ({ ...p, current: i === 0 }))} />);
 expect(container.querySelectorAll('.place-map-preview-pin')).toHaveLength(container.querySelectorAll('.place-map-preview-legend li').length);
 expect(screen.getByText('Selected place')).toBeInTheDocument();
 expect(screen.getByText(/Straight-line distance from selected place/)).toBeInTheDocument();
 rerender(<MapWaitHint lang="en" places={[...places, { title: 'Jeju', latitude: 33.4, longitude: 126.5 }]} />);
 expect(screen.queryByText(/Straight-line distance/)).not.toBeInTheDocument();
});
it('centers a lone location on its local surroundings', () => {
 const { container } = render(<MapWaitHint lang="en" places={[{ ...places[0], current: true }]} />);
 expect(container.querySelector('.place-map-preview-basemap')).toBeInTheDocument();
 expect(screen.getByRole('link', { name: '© OpenStreetMap contributors' })).toHaveAttribute('href', 'https://www.openstreetmap.org/copyright');
 expect(screen.getByText('N ↑ North')).toBeInTheDocument();
 expect(container.querySelector('.place-map-preview .place-map-activation')).toBeInTheDocument();
});
it('preserves non-geographic map surfaces when places were not supplied', () => {
 const { container } = render(<MapWaitHint lang="en" />);
 expect(container.querySelector('svg')).not.toBeInTheDocument();
 expect(screen.getByRole('button', { name: 'Open interactive map' })).toBeInTheDocument();
});
it('loads bounded same-origin geometry only while the preview is visible, without activating a map', async () => {
 const { act, waitFor } = await import('@testing-library/react');
 let observe!: IntersectionObserverCallback;
 vi.stubGlobal('IntersectionObserver', class {
   constructor(callback: IntersectionObserverCallback) { observe = callback; }
   observe() {} disconnect() {}
 });
 const fetcher = vi.fn().mockResolvedValue(new Response(JSON.stringify({ road: ['M0 0L4096 4096'] })));
 vi.stubGlobal('fetch', fetcher);
 const request = vi.fn();
 const { unmount } = render(<MapWaitHint lang="en" places={places} onRequest={request} />);
 expect(fetcher).not.toHaveBeenCalled();
 await act(async () => observe([{ isIntersecting: true, intersectionRatio: 1 } as IntersectionObserverEntry], {} as IntersectionObserver));
 await waitFor(() => expect(fetcher).toHaveBeenCalled());
 expect(fetcher.mock.calls.length).toBeLessThanOrEqual(16);
 expect(fetcher.mock.calls.every(([url]) => /^\/place-osm\/v1\/\d+\/\d+(?:-\d-\d)?\.bin$/.test(url))).toBe(true);
 expect(request).not.toHaveBeenCalled();
 unmount(); vi.unstubAllGlobals();
});

it('selects pins by keyboard and synchronizes named rows without map activation', () => {
 const request = vi.fn(), select = vi.fn();
 const { container } = render(<MapWaitHint lang="en" places={places} onRequest={request} onSelect={select} />);
 const pin = container.querySelectorAll('.place-map-preview-pin')[1];
 fireEvent.keyDown(pin, { key: 'Enter' });
 expect(select).toHaveBeenCalledWith(expect.objectContaining({title:'종묘'}));
 expect(container.querySelector('.place-map-preview-legend button[aria-pressed="true"]')).toHaveTextContent('종묘');
 expect(request).not.toHaveBeenCalled();
});
it('loads facilities on demand, selects them without SDK activation, and clears them on site switch', async () => {
 const { waitFor } = await import('@testing-library/react');
 const fetcher = vi.fn().mockResolvedValue(new Response(JSON.stringify([{id:'wc1',name:'Public WC',lat:37.5798,lon:126.977}])));
 vi.stubGlobal('fetch', fetcher);
 const request = vi.fn();
 const { container, rerender } = render(<MapWaitHint lang="en" places={[{...places[0],current:true}]} onRequest={request} />);
 expect(fetcher).not.toHaveBeenCalled();
 fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));
 await waitFor(() => expect(screen.getByRole('button',{name:/W1 · Public WC/})).toBeInTheDocument());
 fireEvent.click(screen.getByRole('button',{name:/W1 · Public WC/}));
 expect(container.querySelector('.is-facility')).toHaveAttribute('aria-pressed','true');
 expect(fetcher.mock.calls.every(([url])=>url==='/place-osm/toilets.json')).toBe(true);
 expect(request).not.toHaveBeenCalled();
 rerender(<MapWaitHint lang="en" places={[{...places[1],current:true}]} onRequest={request} />);
 expect(screen.queryByText(/W1 · Public WC/)).not.toBeInTheDocument();
 expect(screen.getByRole('button',{name:'Nearby toilets'})).toHaveAttribute('aria-pressed','false');
 vi.unstubAllGlobals();
});

it('shows empty and failed facility records and allows an explicit retry', async () => {
 const { waitFor } = await import('@testing-library/react');
 const fetcher = vi.fn().mockRejectedValueOnce(Error('offline')).mockResolvedValue(new Response('[]'));
 vi.stubGlobal('fetch',fetcher);
 render(<MapWaitHint lang="en" places={[{...places[0],current:true}]} />);
 fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));
 await waitFor(()=>expect(screen.getByRole('alert')).toHaveTextContent('Could not load facilities'));
 fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));
 fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));
 await waitFor(()=>expect(screen.getByText('No facility records within 1 km.')).toBeInTheDocument());
 expect(fetcher).toHaveBeenCalledTimes(2);
 vi.unstubAllGlobals();
});
it('uses bounded public parking shards and shows the facility name rather than its record ID', async () => {
 const { waitFor } = await import('@testing-library/react');
 const fetcher=vi.fn().mockImplementation((url:string)=>Promise.resolve(new Response(JSON.stringify(url.endsWith('manifest.json')?{parkingShards:['375-1269']}:[['record-id',37.5797,126.977,'Public parking']]))));
 vi.stubGlobal('fetch',fetcher);
 render(<MapWaitHint lang="en" places={[{...places[0],current:true}]} />);
 fireEvent.click(screen.getByRole('button',{name:'Nearby parking'}));
 await waitFor(()=>expect(screen.getByRole('button',{name:/P1 · Public parking/})).toBeInTheDocument());
 expect(fetcher.mock.calls.map(([url])=>url)).toEqual(['/place-visit/manifest.json','/place-visit/parking/375-1269.json']);
 vi.unstubAllGlobals();
});
