import type { Attraction } from '../../api/placeApi';
import catalogue from './gyeongju-sites.json';

export const GYEONGJU_DIORAMA = '/dioramas/gyeongju/gyeongju.html';
export const GYEONGJU_SITES = catalogue.sites;

// Only spelling/established names of the SAME designation. Never map a temple to
// its pagoda, a museum to an excavated object, or a nearby attraction to a site.
const ALIASES: Record<string, readonly string[]> = {
  '1113700200000': ['다보탑', '불국사 다보탑', 'Dabotap Pagoda', 'Bulguksa Dabotap Pagoda'],
  '1113700210000': ['석가탑', '불국사 석가탑', 'Seokgatap Pagoda', 'Three-story Stone Pagoda of Bulguksa Temple'],
  '1113700240000': ['석굴암', 'Seokguram', 'Seokguram Grotto'],
  '1113700310000': ['첨성대', 'Cheomseongdae', 'Cheomseongdae Observatory'],
  '1123700660000': ['석빙고', 'Seokbinggo', 'Seokbinggo Ice Storage'],
  '1333700010000': ['포석정', '포석정지', 'Poseokjeong', 'Poseokjeong Pavilion Site'],
  '1333700060000': ['황룡사지', '황룡사 터', 'Hwangnyongsa Temple Site'],
  '1333700160000': ['월성', '반월성', 'Wolseong Palace Site', 'Wolseong Fortress'],
  '1333700180000': ['동궁과 월지', '안압지', 'Donggung Palace and Wolji Pond', 'Anapji Pond'],
  '1333700190000': ['계림', 'Gyerim', 'Gyerim Forest'],
  '1333700200000': ['무열왕릉', '태종무열왕릉', 'Royal Tomb of King Muyeol', 'Tomb of King Muyeol'],
  '1333700210000': ['김유신묘', '김유신 장군 묘', 'Tomb of Kim Yu-sin', 'Tomb of General Kim Yusin'],
  '1333700260000': ['원성왕릉', '괘릉', 'Royal Tomb of King Wonseong'],
  '1333700960000': ['경주읍성', 'Gyeongju Eupseong Fortress'],
  '1333701380000': ['서출지', 'Seochulji Pond'],
  '1333701540000': ['옥산서원', 'Oksanseowon Confucian Academy', 'Oksan Seowon'],
  '1333701580000': ['문무대왕릉', '문무왕릉', '대왕암', 'Underwater Tomb of King Munmu', 'Royal Tomb of King Munmu'],
  '1333701720000': ['오릉', 'Oreung', 'Oreung Royal Tombs'],
  '1333701820000': ['선덕여왕릉', 'Royal Tomb of Queen Seondeok'],
  '1333702190000': ['배동 삼릉', '삼릉', 'Samneung', 'Samneung Royal Tombs'],
  '1333705020000': ['불국사', 'Bulguksa', 'Bulguksa Temple'],
  '1333705120000': ['대릉원', '대릉원 일원', 'Daereungwon', 'Daereungwon Tomb Complex', 'Daereungwon Ancient Tombs'],
  '1483701890000': ['양동마을', 'Yangdong Village'],
  '2113701910000': ['경주향교', 'Gyeongjuhyanggyo Confucian School'],
};

const normalize = (name: string) => name.normalize('NFKC').toLowerCase().replace(/[\s·‧.,'’()-]/g, '');
// TourAPI can append this exact designation to otherwise canonical titles.
// Strip only known editorial suffixes, never arbitrary parenthesized words.
const withoutCity = (name: string) => name
  .replace(/\s*[[(](?:유네스코 세계(?:문화)?유산|UNESCO World (?:Cultural )?Heritage(?: Site)?)[\])]\s*$/i, '')
  .replace(/^(?:경주시?\s*|gyeongju(?:-si)?\s+)/i, '');
const cityName = (name: string) => /^(?:경주시?|gyeongju(?:-si)?(?: city)?)$/i.test(name.trim());

/** City search/filter/landing signals, independent of whether the API returns any rows. */
export function isGyeongjuContext({ keyword = '', sidoCode, sigunguCode }: {
  keyword?: string; sidoCode?: string | null; sigunguCode?: string | null;
}): boolean {
  const citySearch = /(?:^|\s)(?:경주시?|gyeongju(?:-si)?)(?=\s|$)/i.test(keyword.trim());
  return citySearch || sigunguCode === '47130' || (sidoCode === '47' && sigunguCode === '130');
}

/** Coordinates verify a NAME match; proximity alone never selects an exhibit. */
export function gyeongjuExhibit(attraction: Pick<Attraction, 'title' | 'titleLocal' | 'address' | 'sigunguName' | 'latitude' | 'longitude' | 'contentTypeId'>) {
  if (attraction.contentTypeId && !['12', '14', '76', '78'].includes(attraction.contentTypeId)) return null;
  const city = cityName(attraction.sigunguName ?? '')
    || /(?:경주시|\bGyeongju(?:-si)?\b)/i.test(attraction.address ?? '')
    || /^(?:경주시?\s|Gyeongju\s)/i.test(attraction.title);
  if (!city || !Number.isFinite(attraction.latitude) || !Number.isFinite(attraction.longitude)) return null;
  const names = [attraction.title, attraction.titleLocal].filter((s): s is string => !!s)
    .map(n => normalize(withoutCity(n)));
  const matches = GYEONGJU_SITES.filter(site => {
    if (site.latitude == null || site.longitude == null) return false;
    if (![site.name, ...(ALIASES[site.id] ?? [])].some(n => names.includes(normalize(withoutCity(n))))) return false;
    const rad = Math.PI / 180;
    const dLat = (attraction.latitude - site.latitude) * rad;
    const dLon = (attraction.longitude - site.longitude) * rad;
    const h = Math.sin(dLat / 2) ** 2 + Math.cos(site.latitude * rad) * Math.cos(attraction.latitude * rad) * Math.sin(dLon / 2) ** 2;
    return 6371008.8 * 2 * Math.asin(Math.min(1, Math.sqrt(h))) <= 600;
  });
  return matches.length === 1 ? { ...matches[0], href: `/dioramas/gyeongju/exhibits.html#/${matches[0].id}` } : null;
}
