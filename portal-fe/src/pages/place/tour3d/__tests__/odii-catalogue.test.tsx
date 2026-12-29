import { readFileSync } from 'node:fs';
import { cleanup, fireEvent, render, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import sites from '../sites.json';
import available from '../odii-available.json';
import { matchingTranscript } from '../OdiiTranscript';
import { OdiiStory } from '../OdiiStory';
import type { TourPoint } from '../types';
function documentFor(id: string) {
  return JSON.parse(readFileSync(`${process.cwd()}/public/dioramas/odii/${id}.json`, 'utf8'));
}
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
it('matches all 264 committed official bindings', () => {
  let ko = 0, en = 0;
  expect(available).toHaveLength(15);
  for (const site of sites) {
    if (!available.includes(site.id)) continue;
    const document = documentFor(site.id);
    let matched = 0;
    for (const point of site.points) for (const english of [false, true]) {
      const href = english ? (point as TourPoint).audioUrlEn : (point as TourPoint).audioUrl;
      if (!href?.startsWith('https://www.odii.kr/')) continue;
      expect(Boolean(matchingTranscript(document, site.id, point as TourPoint, english)), `${site.id}/${point.id}/${english}`).toBe(true);
      if (english) en++; else ko++;
      matched++;
    }
    expect(document.stories.filter((story: {lang: string}) => story.lang === 'ko' || story.lang === 'en').length).toBe(matched);
  }
  expect({ ko, en }).toEqual({ ko: 137, en: 127 });
});
it.each([false, true])('loads real Gwanghwamun text without opening audio (en=%s)', async en => {
  const site = sites.find(s => s.id === 'gyeongbokgung')!;
  const point = site.points.find(p => p.id === 'way-170199440')! as TourPoint;
  const document = documentFor(site.id);
  const expected = matchingTranscript(document, site.id, point, en)!;
  expect(Boolean(expected)).toBe(true);
  const fetcher = vi.fn().mockResolvedValue({ ok: true, json: async () => document });
  vi.stubGlobal('fetch', fetcher);
  const { container } = render(<OdiiStory siteId={site.id} point={point} en={en} />);
  expect(fetcher).not.toHaveBeenCalled();
  expect(container.querySelector('iframe')).toBeNull();
  const details = container.querySelector('details')!;
  details.open = true;
  fireEvent(details, new Event('toggle'));
  await waitFor(() => expect(Array.from(container.querySelectorAll('p')).some(p => p.textContent === expected)).toBe(true));
  expect(fetcher).toHaveBeenCalledTimes(1);
  expect(fetcher.mock.calls[0][0]).toBe('/dioramas/odii/gyeongbokgung.json');
  expect(container.querySelector('iframe')).toBeNull();
  expect(container.querySelector('button')?.getAttribute('aria-expanded')).toBe('false');
});
