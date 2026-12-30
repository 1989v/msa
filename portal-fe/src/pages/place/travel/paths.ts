import sites from './identities.json';
export type TravelLang = 'ko' | 'en' | 'ja' | 'zh-CN';
export const prefix = (lang: TravelLang) => lang === 'ko' ? '' : lang === 'zh-CN' ? '/zh-cn' : `/${lang}`;
export function languagePath(path: string, target: TravelLang, search = ''): string {
  const bare = path.replace(/^\/(?:en|ja|zh-cn)(?=\/|$)/i, '').replace(/^\/place(?=\/|$)/, '') || '/';
  const match = bare.match(/^\/attractions\/([^/]+)$/);
  if (match) {
    if (match[1].startsWith('kto-') || (/^\/(?:ja|zh-cn)(?:\/|$)/.test(path) && /^\d+$/.test(match[1]))) {
      const source = path.startsWith('/ja') ? 'ja' : path.startsWith('/zh-cn') ? 'zh-CN' : undefined;
      return target === source ? `${prefix(target)}${bare}${search}` : `${prefix(target)}${target === 'ko' ? '/' : target === 'en' ? '/place' : ''}${search}`;
    }
    const site = sites.find(site => [site.id, site.attractionId, site.alternateId].includes(match[1]));
    if (site) {
      const id = target === 'ko' ? site.attractionId : target === 'en' ? site.alternateId : site.id;
      if (id) return `${prefix(target)}/attractions/${id}`;
    }
    if (target === 'en') return '/en/place';
    if (target === 'ja' || target === 'zh-CN') return `${prefix(target)}?q=${encodeURIComponent(match[1])}`;
  }
  return `${prefix(target)}${bare === '/' ? (target === 'ko' ? '/' : '') : bare}${search}`;
}

export const hasTravelDestination = (id: string) => sites.some(site => [site.id, site.attractionId, site.alternateId].includes(id));
