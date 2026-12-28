/** Both crops retain their original GPS origin; one DEM and summit frame. */
const towerOrigin={lat:37.5510545366352,lon:126.987882083295}
const parkOrigin={lat:37.5556863093,lon:126.9922311881}
export const isNamsan=(id:string)=>id==='tour-126535'||id==='tour-126485'
export function namsanOffset(id:string):{x:number;z:number} {
  return id==='tour-126485'?{x:(towerOrigin.lon-parkOrigin.lon)*111320*Math.cos(parkOrigin.lat*Math.PI/180),z:-(towerOrigin.lat-parkOrigin.lat)*110574}:{x:0,z:0}
}
export const namsanScale=(id:string)=>id==='tour-126485'?Math.cos(parkOrigin.lat*Math.PI/180)/Math.cos(towerOrigin.lat*Math.PI/180):1
export function namsanTower(id:string){const o=namsanOffset(id);return {x:o.x+36.5*namsanScale(id),y:0,z:o.z-23.7,height:237}}
