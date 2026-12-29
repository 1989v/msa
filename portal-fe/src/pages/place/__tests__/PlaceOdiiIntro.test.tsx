import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { OdiiSiteStories } from '../PlaceOdiiIntro';
const story = { lang: 'ko', tid: '2943', tlid: '4598', stid: '1', stlid: '2', title: '공식 이야기', text: '공식 본문' };
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
function expand(details: HTMLDetailsElement) { details.open = true; fireEvent(details, new Event('toggle')); }
it('omits unavailable destinations and fetches nothing until opened', () => {
  const fetcher = vi.fn(); vi.stubGlobal('fetch', fetcher);
  const { container, rerender } = render(<OdiiSiteStories siteId="missing" lang="ko" />);
  expect(container.innerHTML).toBe('');
  rerender(<OdiiSiteStories siteId="tour-2470006" lang="ko" />);
  expect(screen.getByText(/오디 관광지 이야기 읽기/)).toBeInTheDocument();
  expect(fetcher).not.toHaveBeenCalled();
});
it('loads a same-origin destination file and reveals plain text only on story expansion', async () => {
  const fetcher = vi.fn().mockResolvedValue({ ok: true, json: async () => ({siteId:'tour-2470006',lang:'ko',association:'theme',stories:[story]}) });
  vi.stubGlobal('fetch', fetcher);
  const { container } = render(<OdiiSiteStories siteId="tour-2470006" lang="ko" />);
  expand(container.querySelector('details')!);
  await screen.findByText('공식 이야기');
  expect(fetcher.mock.calls[0][0]).toBe('/destination-stories/tour-2470006-ko.json');
  expect(screen.queryByText('공식 본문')).not.toBeInTheDocument();
  expand(container.querySelector('details details')!);
  expect(await screen.findByText('공식 본문')).toBeInTheDocument();
});
it('labels missing English as Korean fallback and rejects a mismatched response', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ok:true,json:async () => ({siteId:'wrong',lang:'ko',association:'theme',stories:[story]})}));
  const {container} = render(<OdiiSiteStories siteId="tour-132183" lang="en" />);
  expand(container.querySelector('details')!);
  expect(screen.getByText(/English text is unavailable/)).toBeInTheDocument();
  await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('이야기를 불러오지 못했습니다.'));
});
