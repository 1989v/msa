import { OdiiStory } from '../OdiiStory';
import { render, screen, waitFor } from '@testing-library/react';
import TourIntroduction from '../TourIntroduction';
import { filterGuides } from '../guide-filter';
import palace from '../../../../../public/dioramas/odii/gyeongbokgung.json';
import { describe, expect, it, vi } from 'vitest';
import { regionLabel } from '../regionLabel';
import { localizedPoint, localizedPointTitle } from '../guide-locales';
import { odiiWidgetUrl } from '../odii-url';
import { matchingTranscript } from '../OdiiTranscript';
import type { TourPoint } from '../types';
describe('guide locales', () => {
  it('shows loaded localized audio and drops it immediately when language changes', async () => {
    const story = {pointId:'gate',lang:'ja',published:true,tlid:'3',slid:'4',title:'日本語の解説'};
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ok:true,json:async () => ({siteId:'gyeongbokgung',source:'https://www.data.go.kr/data/15101971/openapi.do',stories:[story]})}));
    try {
      const point = {id:'gate'} as TourPoint;
      const {rerender} = render(<OdiiStory siteId="gyeongbokgung" point={point} en lang="ja" />);
      await screen.findByText('日本語の解説');
      expect(screen.getByRole('button', {name:'音声ガイドを聴く'})).toBeInTheDocument();
      expect(screen.queryByText('この場所に対応する日本語の公式音声・解説文はありません。')).not.toBeInTheDocument();
      rerender(<OdiiStory siteId="gyeongbokgung" point={point} en lang="zh-CN" />);
      expect(screen.queryByRole('button', {name:'音声ガイドを聴く'})).not.toBeInTheDocument();
      await waitFor(() => expect(screen.getByText('此地点暂无对应的中文官方音频和解说文字。')).toBeInTheDocument());
    } finally { vi.unstubAllGlobals(); }
  });
  it('keeps a unique official identity per point and locale', () => {
    const localized = palace.stories.filter(s => s.lang === 'ja' || s.lang === 'zh-CN');
    expect(new Set(localized.map(s => `${s.pointId}-${s.lang}`)).size).toBe(localized.length);
    expect(localized.find(s => s.pointId === 'way-170199469' && s.lang === 'ja')?.slid).not.toBe('16938');
  });
  it('opens the selected language stories and finds localized point names', () => {
    render(<TourIntroduction siteId="gyeongbokgung" lang="ja" en pending={false} hasPoints intro="" detailLang="en" />);
    expect(screen.getByText('オディの観光地の物語を読む', {exact:false})).toBeInTheDocument();
    expect(filterGuides([{id:'way-170199440', title:'광화문'} as TourPoint], '光化门', 'all')).toHaveLength(1);
  });
  it('labels regions and original palace guides in each requested language', () => {
    expect(regionLabel('11', 'en')).toBe('Seoul');
    expect(regionLabel('11', 'ja')).toBe('ソウル');
    expect(regionLabel('11', 'zh-CN')).toBe('首尔');
    expect(localizedPoint('way-170199440', 'zh-CN')?.description).toContain('三座拱形');
  });
  it('provides short Japanese and Chinese translations for all seven travel highlights', () => {
    const ids = ['way-116910966', 'way-425282023', 'way-382873000', 'relation-10997588', 'way-477417220', 'node-368734307', 'relation-11694000'];
    for (const id of ids) {
      for (const lang of ['ja', 'zh-CN'] as const) {
        expect(localizedPoint(id, lang)?.title).toBeTruthy();
        expect(localizedPoint(id, lang)?.description).toBeTruthy();
      }
      expect(localizedPoint(id, 'en')).toBeUndefined();
    }
    expect(localizedPoint('way-477417220', 'zh-CN')?.description).toContain('并非某一座殿阁');
    expect(localizedPoint('relation-11694000', 'ja')?.description).toContain('一部');
  });
  it('requires the website locale and unique published exact point transcript', () => {
    expect(odiiWidgetUrl('https://www.odii.kr/smarttour_web/story/detail?tlid=3&slid=4&lang=ja', 'ja')).toContain('lang=ja');
    expect(odiiWidgetUrl('https://www.odii.kr/smarttour_web/story/detail?tlid=3&slid=4&lang=ja', 'zh-CN')).toBeNull();
    const point = {id:'gate'} as TourPoint;
    const story = {pointId:'gate', lang:'ja', tlid:'3',slid:'4',text:'公式解説',published:true};
    const doc = {siteId:'palace',source:'https://www.data.go.kr/data/15101971/openapi.do',stories:[story]};
    expect(matchingTranscript(doc,'palace',point,true,'ja')).toBe('公式解説');
    expect(matchingTranscript({...doc,stories:[{...story,published:false}]},'palace',point,true,'ja')).toBeNull();
    expect(matchingTranscript({...doc,stories:[story,story]},'palace',point,true,'ja')).toBeNull();
  });
});

it('uses manually verified Heungnyemun titles without inventing translated descriptions', () => {
 expect(localizedPointTitle('way-1583598361','ja')).toBe('興礼門');
 expect(localizedPointTitle('way-1583598361','zh-CN')).toBe('兴礼门');
 expect(localizedPoint('way-1583598361','ja')).toBeUndefined();
});
