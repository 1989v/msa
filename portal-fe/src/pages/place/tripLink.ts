import { sameTripStop, TRIP_LIMIT, validateTrip, type TripLanguage, type TripStop } from './tripPlan';
export interface TripLink { v: 1; lang: TripLanguage; stops: { id: string; lang: 'ko' | 'en' }[] }
export function parseTripLink(hash: string): TripLink | null {
 if (!hash.startsWith('#trip=') || hash.length > 1200) return null;
 const parts = hash.slice(6).split('.');
 const [version, language, ...ids] = parts;
 if (version !== '1' || !['ko','en','ja','zh-CN'].includes(language) || !ids.length || ids.length > TRIP_LIMIT || ids.some(id => !/^[ke][1-9]\d{0,18}$/.test(id))) return null;
 return {v: 1, lang: language as TripLanguage, stops: ids.map(id => ({id: id.slice(1), lang: id[0] === 'k' ? 'ko' : 'en'}))};
}

export function tripLink(stops: TripStop[], lang: TripLanguage): string | null {
 if (!stops.length || stops.length > TRIP_LIMIT || validateTrip(stops).length !== stops.length || stops.some(s => !s.id || !/^[1-9]\d{0,18}$/.test(s.id))) return null;
 const payload: TripLink = { v: 1, lang, stops: stops.map(s => ({ id: s.id!, lang: s.lang })) };
 return `https://place.1989v.com${lang === 'ko' ? '' : '/' + lang.toLowerCase()}#trip=${['1', lang, ...payload.stops.map(s => `${s.lang === 'ko' ? 'k' : 'e'}${s.id}`)].join('.')}`;
}
export function mergeTrip(current: TripStop[], incoming: TripStop[]): TripStop[] | null {
 const remaining = [...current], additions: TripStop[] = [];
 for (const stop of incoming) {
   const index = remaining.findIndex(s => sameTripStop(s, stop));
   if (index >= 0) remaining.splice(index, 1);
   else additions.push(stop);
 }
 return current.length + additions.length > TRIP_LIMIT ? null : [...current, ...additions];
}
