import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import OdiiTranscript, { matchingTranscript } from '../OdiiTranscript';
vi.mock('../odii-available.json', () => ({default:['palace']}));
import type { TourPoint } from '../types';
const point: TourPoint = { id:'gate', title:'Gate', description:'', lat:0, lon:0, sourceUrl:'https://www.odii.kr/', audioUrl:'https://www.odii.kr/smarttour_web/story/detail?tlid=12&slid=34&lang=ko' };
const story = { pointId:'gate', lang:'ko', tlid:'12', slid:'34', text:'Official test transcript' };
const data = { siteId:'palace', source:'https://www.data.go.kr/data/15101971/openapi.do', stories:[story] };
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
it('requires exact site, source, point, language and audio story identifiers', () => {
  expect(matchingTranscript(data, 'palace', point, false)).toBe(story.text);
  expect(matchingTranscript(data, 'other', point, false)).toBeNull();
  expect(matchingTranscript({...data, source:'other'}, 'palace', point, false)).toBeNull();
  for (const field of ['pointId','lang','tlid','slid']) expect(matchingTranscript({...data, stories:[{...story,[field]:'wrong'}]}, 'palace', point, false)).toBeNull();
  expect(matchingTranscript({...data, stories:[story,story]}, 'palace', point, false)).toBeNull();
});
it('does not request a transcript before expansion or for an unavailable site', async () => {
  const fetcher = vi.fn().mockResolvedValue({ok:true,json:async () => []}); vi.stubGlobal('fetch', fetcher);
  const {container} = render(<OdiiTranscript siteId="unavailable" point={point} en={false} />);
  expect(fetcher).not.toHaveBeenCalled();
  const details = container.querySelector('details')!; details.open = true; fireEvent(details, new Event('toggle'));
  await waitFor(() => expect(fetcher).not.toHaveBeenCalled());
  expect(await screen.findByText('이 해설에 맞는 공식 글을 제공할 수 없습니다.')).toBeInTheDocument();
});
it('loads only the eligible file and renders matching plain text with source', async () => {
  const fetcher = vi.fn().mockResolvedValueOnce({ok:true,json:async () => data}); vi.stubGlobal('fetch', fetcher);
  const {container} = render(<OdiiTranscript siteId="palace" point={point} en={false} />);
  const details = container.querySelector('details')!; details.open = true; fireEvent(details, new Event('toggle'));
  expect(await screen.findByText(story.text)).toBeInTheDocument();
  expect(fetcher.mock.calls[0][0]).toBe('/dioramas/odii/palace.json');
});
