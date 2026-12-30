import rows from '../data/placeCenters.json';
export interface PlaceIdentity { id?: string | number | null; contentId?: string | null; alternateId?: string | null; siteId?: string | null }
export interface RepresentativeCenter { siteId: string; lat: number; lon: number; region?: string }
const bySite = new Map<string, RepresentativeCenter>();
const byId = new Map<string, RepresentativeCenter>();
const byContent = new Map<string, RepresentativeCenter>();
for (const row of rows) {
 const center = {siteId: row.siteId, lat: row.lat, lon: row.lon, region: row.region};
 bySite.set(row.siteId, center);
 for (const id of row.ids) byId.set(id, center);
 for (const id of row.contentIds) byContent.set(id, center);
}
/** Representative center only; no entrance, parking or device position is inferred. */
export function representativeCenter(place: PlaceIdentity): RepresentativeCenter | undefined {
 if (place.siteId) return bySite.get(place.siteId);
 return (place.id != null ? byId.get(String(place.id)) : undefined)
   ?? (place.alternateId ? byId.get(place.alternateId) : undefined)
   ?? (place.contentId ? byContent.get(place.contentId) : undefined);
}
export function withRepresentativeCoordinates<T extends PlaceIdentity & {latitude: number | null; longitude: number | null}>(place: T): T {
 const center = representativeCenter(place);
 return center && (center.lat !== place.latitude || center.lon !== place.longitude) ? {...place, latitude: center.lat, longitude: center.lon} : place;
}
/** National provider IDs use another namespace; require a reviewed site ID. */
export function withNationalCoordinates<T extends {siteId?:string;lat?:number;lon?:number}>(place:T):T {
 const center=place.siteId ? bySite.get(place.siteId) : undefined;
 return center ? {...place,lat:center.lat,lon:center.lon} : place;
}

export function publicDistanceKm(a: {lat:number;lon:number}, b: {lat:number;lon:number}): number {
 const rad=Math.PI/180;
 const h=Math.sin((b.lat-a.lat)*rad/2)**2+Math.cos(a.lat*rad)*Math.cos(b.lat*rad)*Math.sin((b.lon-a.lon)*rad/2)**2;
 return 6371*2*Math.asin(Math.sqrt(Math.min(1,h)));
}

export function siteAttractionId(siteId:string):string|undefined { return rows.find(row=>row.siteId===siteId)?.ids[0]; }
