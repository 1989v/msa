import { fireEvent, render, screen, cleanup } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it } from 'vitest';
import { TravelLanguages } from './TravelLanguages';
import { languagePath } from './paths';
import identities from './identities.json';
afterEach(cleanup);
it('keeps a known destination through Japanese, Korean, English and Chinese routes', () => {
  const site = identities.find(site => site.id === 'gyeongbokgung')!;
  const ko = languagePath('/ja/attractions/gyeongbokgung','ko');
  expect(ko).toBe(`/attractions/${site.attractionId}`);
  expect(languagePath(ko,'zh-CN')).toBe('/zh-cn/attractions/gyeongbokgung');
  if (site.alternateId) expect(languagePath(`/en/attractions/${site.alternateId}`,'ja')).toBe('/ja/attractions/gyeongbokgung');
});
it('uses actual place hub aliases on non-place hosts and exposes native keyboard-accessible options', () => {
  render(<MemoryRouter initialEntries={['/ja?q=Seoul']}><TravelLanguages lang="ja" /></MemoryRouter>);
  const summary = screen.getByLabelText('Language');
  expect(summary.tagName).toBe('SUMMARY');
  fireEvent.click(summary);
  expect(screen.getByRole('link',{name:'한국어'})).toHaveAttribute('href','/place?q=Seoul');
  expect(screen.getByRole('link',{name:'English'})).toHaveAttribute('href','/en/place?q=Seoul');
});
it('preserves region aliases and avoids English detail URLs with Korean IDs', () => {
  expect(languagePath('/ja/place/regions/11','zh-CN')).toBe('/zh-cn/regions/11');
  const unpaired = identities.find(site => site.attractionId && !site.alternateId);
  if (unpaired) expect(languagePath(`/ja/attractions/${unpaired.id}`,'en')).toBe('/en/place');
});

it('never treats national public IDs as internal Korean or English IDs', () => {
  expect(languagePath('/ja/attractions/kto-912345','ja','?q=test')).toBe('/ja/attractions/kto-912345?q=test');
  expect(languagePath('/ja/attractions/kto-912345','en')).toBe('/en/place');
  expect(languagePath('/zh-cn/attractions/912345','ko')).toBe('/');
});
