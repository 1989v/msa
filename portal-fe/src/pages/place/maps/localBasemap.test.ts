import { afterEach, expect, it, vi } from 'vitest';
import { readLocalCell } from './localBasemap';
import { previewLayout } from './previewProjection';
afterEach(() => vi.unstubAllGlobals());
it('reads only local cells with no credentials or referrer and caches successful cells', async () => {
 const fetcher = vi.fn().mockResolvedValue(new Response(JSON.stringify({ road: ['M0 0L100 100'], water: ['M0 0Z'] })));
 vi.stubGlobal('fetch', fetcher);
 const signal = new AbortController().signal;
 expect(await readLocalCell(100, 200, signal)).toEqual({ road: ['M0 0L100 100'], water: ['M0 0Z'] });
 await readLocalCell(100, 200, signal);
 expect(fetcher).toHaveBeenCalledTimes(1);
 expect(fetcher).toHaveBeenCalledWith('/place-osm/v1/100/200.bin', { signal, credentials: 'omit', referrerPolicy: 'no-referrer' });
});
it('rejects missing and oversized cells', async () => {
 vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 404 })));
 await expect(readLocalCell(101, 200, new AbortController().signal)).rejects.toThrow();
 vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { headers: { 'content-length': '3000000' } })));
 await expect(readLocalCell(102, 200, new AbortController().signal)).rejects.toThrow();
});
it('keeps selected public place centered despite distant results and caps the viewport', () => {
 const layout = previewLayout([{ title: 'Seoul', latitude: 37.57, longitude: 126.98, current: true }, { title: 'Jeju', latitude: 33.4, longitude: 126.5 }]);
 expect(layout.national).toBe(false);
 expect(layout.pins[0].x).toBeCloseTo(300);
 expect(layout.pins[0].y).toBeCloseTo(170);
 expect(layout.cells.length).toBeLessThanOrEqual(12);
 expect(layout.pins).toHaveLength(1);
});
