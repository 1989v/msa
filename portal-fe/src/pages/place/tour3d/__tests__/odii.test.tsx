import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import { OdiiStory } from '../OdiiStory';
import { odiiWidgetUrl } from '../odii-url';
import type { TourPoint } from '../types';
afterEach(cleanup);
const point: TourPoint = { id: 'gate', title: '문', description: '설명', lat: 0, lon: 0, sourceUrl: 'https://www.odii.kr/', audioUrl: 'https://www.odii.kr/smarttour_web/story/detail?tlid=2573&slid=16377&lang=ko', audioUrlEn: 'https://www.odii.kr/smarttour_web/story/detail?tlid=2573&slid=16378&lang=en' };
it('validates origin, route, numeric story identifiers and language', () => {
  expect(odiiWidgetUrl(point.audioUrl, false)).toContain('/theme/widget?tlid=2573&slid=16377&lang=ko');
  for (const value of [point.audioUrl?.replace('www.odii.kr', 'evil.test'), point.audioUrl?.replace('2573', 'bad'), point.audioUrl?.replace('lang=ko', 'lang=en'), 'javascript:alert(1)']) expect(odiiWidgetUrl(value, false)).toBeNull();
});
it('requests no widget until expanded and removes it on close, point or language change', () => {
  const { container, rerender } = render(<OdiiStory point={point} en={false} />);
  expect(container.querySelector('iframe')).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: '음성 해설 듣기' }));
  expect(container.querySelector('iframe')).toHaveAttribute('sandbox', 'allow-scripts allow-same-origin');
  expect(container.querySelector('iframe')).toHaveAttribute('referrerpolicy', 'no-referrer');
  expect(container.querySelector('audio')).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: '음성 해설 닫기' }));
  expect(container.querySelector('iframe')).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: '음성 해설 듣기' }));
  rerender(<OdiiStory point={point} en />);
  expect(container.querySelector('iframe')).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: 'Listen to audio guide' }));
  rerender(<OdiiStory point={{ ...point, id: 'other' }} en />);
  expect(container.querySelector('iframe')).toBeNull();
});
