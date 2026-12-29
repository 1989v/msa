import { sites } from './catalogue';
export const normalizeTourName = (name: string) => name.toLowerCase().replace(/[\s()[\]·-]/g, '');
export const tourNameExact = (name: string, query: string) => normalizeTourName(name) === normalizeTourName(query) || normalizeTourName(name.replace(/ Hall$/i, '')) === normalizeTourName(query);
export function searchTourPoints(query: string) {
  const q = normalizeTourName(query);
  if (!q) return [];
  return sites.flatMap(site => site.points.map(point => ({ site, point })))
    .filter(({ point }) => [point.title, point.titleEn ?? ''].some(name => normalizeTourName(name).includes(q)))
    .sort((a, b) => Number([b.point.title, b.point.titleEn ?? ''].some(n => tourNameExact(n, query))) - Number([a.point.title, a.point.titleEn ?? ''].some(n => tourNameExact(n, query))));
}
export const siteInRegion = (siteCode: string, selected?: string) => !selected || siteCode === selected || (selected === '12' && ['29', '46'].includes(siteCode));
