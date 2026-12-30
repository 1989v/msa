import { nearestParking, type ParkingRow } from './PlaceVisitExtrasData';
export type Amenity = {id:string;lat:number;lon:number;name:string;address:string;phone:string;date:string;hours?:string;accessible?:number|null;children?:number|null;diaper?:string;start?:string;end?:string;note?:string};
/** A seasonal listing is never a live open status. Restrict registry listings to June–September and a source date no older than one year.
 * Registry hours are reference data and do not establish a confirmed seasonal opening. */
export function currentShelter(p:Amenity, today:string) {
 const month=Number(today.slice(5,7));
 const age=Date.parse(today)-Date.parse(p.date);
 return month>=6 && month<=9 && Number.isFinite(age) && age>=0 && age<=366*86400000;
}
export function nearestAmenities(rows:Amenity[],lat:number,lon:number,kind:string,today:string) {
 const eligible=rows.filter(p=>kind!=='shelter'||currentShelter(p,today));
 const byId=new Map(eligible.map(p=>[p.id,p]));
 return nearestParking(eligible.map(p=>[p.id,p.lat,p.lon] as ParkingRow),lat,lon).map(({p,distance})=>({row:byId.get(p[0])!,distance}));
}
