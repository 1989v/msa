import { withNationalCoordinates } from '../../../lib/placeCenters';
export type NationalLang = 'ja' | 'zh-CN';
export interface NationalPlace { id: string; title: string; type: string; region: string; address: string; lat?: number; lon?: number; siteId?: string; otherId?: string; detail?: boolean; image?: string; phone?: string }
export interface NationalIndex { asOf: string; items: NationalPlace[] }
export interface NationalInfo { id: string; overview?: string; hours?: string; closed?: string; fee?: string; parking?: string; image?: string; phone?: string; experience?: string; age?: string; duration?: string; parkingFee?: string; modified?: string }
export class NationalLoadError extends Error { status: number; constructor(status: number) { super('National catalogue unavailable'); this.status = status; } }
export const nationalShard = (id: string) => /^\d{1,20}$/.test(id) ? id.slice(-2).padStart(2, '0') : undefined;
export async function loadNational<T>(lang: NationalLang, file: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`/travel-national/${lang}/${file}.json`, { signal });
  if (!response.ok) throw new NationalLoadError(response.status);
  const data = await response.json();
  return (data && Array.isArray(data.items) ? {...data,items:data.items.map(withNationalCoordinates)} : data) as T;
}
export const normalizeTravel = (value: string) => value.normalize('NFKC').toLocaleLowerCase().replace(/[\s·・()[\]-]/g, '');
export const nationalKey = (lang: NationalLang) => ['travel-national', lang];
export function validCoordinates(place: NationalPlace) { return Number.isFinite(place.lat) && Number.isFinite(place.lon) && Math.abs(place.lat!) <= 90 && Math.abs(place.lon!) <= 180 && (place.lat !== 0 || place.lon !== 0); }
export function nationalImage(value?: string) {
  if (!value) return undefined;
  try { const url = new URL(value); return url.protocol === 'https:' && url.host === 'tong.visitkorea.or.kr' && !url.username && !url.password ? url.href : undefined; } catch { return undefined; }
}
export function plainNational(value?: string) { return value?.replace(/<br\s*\/?\s*>/gi, '\n').replace(/<[^>]*>/g, '').trim(); }
