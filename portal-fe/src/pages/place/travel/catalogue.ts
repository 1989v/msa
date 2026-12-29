import { sites } from '../tour3d/catalogue';
import { regionLabel } from '../tour3d/regionLabel';
import names from './names.json';
import type { Site } from '../tour3d/types';
export type TravelLang = 'ko' | 'en' | 'ja' | 'zh-CN';
export const prefix = (lang: TravelLang) => lang === 'ko' ? '' : lang === 'zh-CN' ? '/zh-cn' : `/${lang}`;
export function siteTitle(site: Site, lang: TravelLang): string {
  if (lang === 'ko') return site.title;
  if (lang === 'en') return site.titleEn ?? site.title;
  return (names as Record<string, Record<'ja' | 'zh-CN', string>>)[site.id]?.[lang] ?? site.titleEn ?? site.title;
}
export function searchSites(keyword: string, region = '') {
  const normalize = (text: string) => text.normalize('NFKC').toLocaleLowerCase().replace(/[\s·・()[\]-]/g, '');
  return sites.filter(site => (!region || site.sidoCode === region) && [regionLabel(site.sidoCode, 'ja'), regionLabel(site.sidoCode, 'zh-CN'), regionLabel(site.sidoCode, 'en'), site.title, site.titleEn ?? '', ...site.aliases, siteTitle(site, 'ja'), siteTitle(site, 'zh-CN')].some(name => normalize(name).includes(normalize(keyword))));
}
