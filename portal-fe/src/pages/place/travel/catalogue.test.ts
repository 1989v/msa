import { describe, expect, it } from 'vitest';
import { searchSites, siteTitle } from './catalogue';
import { languagePath } from './paths';
import { sites } from '../tour3d/catalogue';
describe('localized travel catalogue', () => {
  it('has original Japanese and simplified Chinese names for every guide', () => {
    expect(sites).toHaveLength(182);
    for (const site of sites) for (const lang of ['ja', 'zh-CN'] as const) {
      expect(siteTitle(site, lang)).not.toBe(site.titleEn);
      expect(searchSites(siteTitle(site, lang)).some(result => result.id === site.id)).toBe(true);
    }
  });
  it('searches multilingual aliases and filters by legal region', () => {
    expect(searchSites('景福宫')[0].id).toBe('gyeongbokgung');
    expect(searchSites('Ｇｙｅｏｎｇｂｏｋｇｕｎｇ')[0].id).toBe('gyeongbokgung');
    expect(searchSites('景福宮', '26')).toHaveLength(0);
  });
  it('keeps known destinations across languages', () => {
    const site = sites[0];
    expect(languagePath(`/attractions/${site.attractionId}`, 'ja')).toBe('/ja/attractions/gyeongbokgung');
    expect(languagePath('/zh-cn/attractions/gyeongbokgung', 'ko')).toBe(`/attractions/${site.attractionId}`);
    expect(languagePath('/en/place', 'zh-CN')).toBe('/zh-cn');
  });
});
