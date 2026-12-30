import { withRepresentativeCoordinates } from '../../lib/placeCenters';
import siteIds from './travel/identities.json';
import siteNames from './travel/names.json';
import identityPairs from './tripIdentityPairs.json';
const canonicalIds = new Map(identityPairs.map(([ko, en]) => [en, ko]));
const stopSignature = (stop: TripStop) => JSON.stringify([stop.id ? 'place' : stop.lang, stop.id ? (stop.lang === 'en' ? canonicalIds.get(stop.id) ?? stop.id : stop.id) : stop.name]);
import type { Attraction, CourseStop } from '../../api/placeApi';
export type TripLanguage = 'ko' | 'en' | 'ja' | 'zh-CN';
export const tripTitle = (lang: TripLanguage) => ({ ko: '내 여행 일정', en: 'My trip', ja: '旅程', 'zh-CN': '我的行程' })[lang];
export interface TripStop { id: string | null; name: string; lang: 'ko' | 'en'; latitude: number | null; longitude: number | null }
export const TRIP_KEY = 'place.trip.v1';
export const TRIP_LIMIT = 50;
export function coordinates(latitude: unknown, longitude: unknown): [number, number] | null {
  return typeof latitude === 'number' && typeof longitude === 'number' && Number.isFinite(latitude) && Number.isFinite(longitude)
    && Math.abs(latitude) <= 90 && Math.abs(longitude) <= 180 ? [latitude, longitude] : null;
}
export function validateTrip(value: unknown, limit = TRIP_LIMIT): TripStop[] {
  if (!Array.isArray(value)) return [];
  return value.slice(0, limit).flatMap((v): TripStop[] => {
    if (!v || typeof v !== 'object' || (v.id !== null && (typeof v.id !== 'string' || !/^\d{1,19}$/.test(v.id))) || typeof v.name !== 'string'
      || !v.name.trim() || v.name.length > 300 || !['ko', 'en'].includes(v.lang)) return [];
    const point = coordinates(v.latitude, v.longitude);
    const stop = {id:v.id,name:v.name,lang:v.lang,latitude:point?.[0] ?? null,longitude:point?.[1] ?? null};
    return [point ? withRepresentativeCoordinates(stop) : stop];
  });
}
export function tripDistance(a: TripStop, b: TripStop): number | null {
  const p = coordinates(a.latitude, a.longitude), q = coordinates(b.latitude, b.longitude);
  if (!p || !q) return null;
  const r = Math.PI / 180;
  const h = Math.sin((q[0] - p[0]) * r / 2) ** 2 + Math.cos(p[0] * r) * Math.cos(q[0] * r) * Math.sin((q[1] - p[1]) * r / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(Math.min(1, h)));
}
export function importedStops(attraction: Attraction): { stops: TripStop[]; missing: number } {
  const lang = attraction.lang === 'en' ? 'en' : 'ko';
  if (attraction.contentTypeId !== '25') return { stops: validateTrip([{ id: String(attraction.id), name: attraction.title, lang, latitude: attraction.latitude, longitude: attraction.longitude }]), missing: 0 };
  const ordered = [...(attraction.courseStops ?? [])].sort((a, b) => a.order - b.order);
  return { stops: validateTrip(ordered.map((s: CourseStop) => ({ id: s.attractionId == null ? null : String(s.attractionId), name: s.name, lang, latitude: s.latitude, longitude: s.longitude })), Infinity), missing: ordered.filter(s => s.attractionId == null).length };
}

/** Public itinerary text contains no saved coordinates or browser metadata. */
export function tripShareText(value: unknown, lang: TripLanguage, pairs: TripLocalePair[] = []): string {
  const stops = validateTrip(value).map(stop => tripPresentation(stop, lang, pairs));
  if (!stops.length) return '';
  return [tripTitle(lang), ...stops.map((stop, index) => {
    const name = Array.from(stop.name, char => char.charCodeAt(0) < 32 || char.charCodeAt(0) === 127 ? ' ' : char).join('').trim();
    const path = stop.href;
    const fallback = stop.fallback && (lang === 'ja' || lang === 'zh-CN') ? ` (${lang === 'ja' ? '原文' : '原文'}: ${stop.lang === 'ko' ? '한국어' : 'English'})` : '';
    return `${index + 1}. ${name}${fallback}${stop.id ? `\nhttps://place.1989v.com${path}` : ''}`;
  })].join('\n');
}

/** Order-independent occurrence counts prevent a reordered course being imported twice. */
export function containsCourse(current: TripStop[], incoming: TripStop[], pairs: TripLocalePair[] = []): boolean {
  if (!incoming.length) return false;
  const signature = (original: TripStop) => stopSignature(localizedStop(original, 'ko', pairs));
  const counts = new Map<string, number>();
  for (const stop of current) counts.set(signature(stop), (counts.get(signature(stop)) ?? 0) + 1);
  for (const stop of incoming) {
    const key = signature(stop), count = counts.get(key) ?? 0;
    if (!count) return false;
    counts.set(key, count - 1);
  }
  return true;
}

export interface TripLocalePair { ko: { id: string; name: string }; en: { id: string; name: string } }
/** A presentation projection only: never persist translated stops over v1 originals. */
export function localizedStop(stop: TripStop, lang: 'ko' | 'en', pairs: TripLocalePair[] = []): TripStop {
  if (stop.lang === lang) return stop;
  const pair = pairs.find(pair => pair[stop.lang].id === stop.id);
  return pair ? { ...stop, ...pair[lang], lang } : stop;
}
export function sameTripStop(a: TripStop, b: TripStop, pairs: TripLocalePair[] = []): boolean {
  const left = localizedStop(a, 'ko', pairs), right = localizedStop(b, 'ko', pairs);
  return stopSignature(left) === stopSignature(right);
}

export function tripPresentation(stop: TripStop, lang: TripLanguage, pairs: TripLocalePair[] = []) {
  const projected = localizedStop(stop, lang === 'ko' ? 'ko' : 'en', pairs);
  const site = stop.id ? siteIds.find(site => (stop.lang === 'ko' ? site.attractionId : site.alternateId) === stop.id) : undefined;
  const translated = (lang === 'ja' || lang === 'zh-CN') && site ? (siteNames as Record<string, Record<'ja' | 'zh-CN', string>>)[site.id]?.[lang] : undefined;
  return translated ? { ...projected, name: translated, href: `/${lang === 'ja' ? 'ja' : 'zh-cn'}/attractions/${site!.id}`, fallback: false } : {
    ...projected, href: projected.id ? `${projected.lang === 'en' ? '/en' : ''}/attractions/${projected.id}` : '', fallback: projected.lang !== lang,
  };
}

/** Explicit replacement preserves the first matching visit's position and all other stops. */
export function replaceTripPlace(current: TripStop[], target: TripStop, candidate: TripStop, alternateId?: string | null): { stops: TripStop[]; changed: boolean; reason?: 'duplicate' | 'full'; mode?: 'added' | 'replaced' } {
  const index = current.findIndex(stop => sameTripStop(stop, target) || (stop.lang !== target.lang && stop.id === alternateId));
  if (current.some((stop, i) => i !== index && sameTripStop(stop, candidate))) return { stops: current, changed: false, reason: 'duplicate' };
  if (index < 0 && current.length >= TRIP_LIMIT) return { stops: current, changed: false, reason: 'full' };
  if (index < 0) return { stops: [...current, candidate], changed: true, mode: 'added' };
  return { stops: current.map((stop, i) => i === index ? candidate : stop), changed: true, mode: 'replaced' };
}
