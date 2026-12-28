import * as T from 'three'
import { fullJeongjeon } from './scene-seoul-landmarks'
type Building={osm?:string;name?:string;ring?:number[];height?:number}
export const fittedSites=['tour-2470006','tour-129703','tour-126510','tour-2492348','tour-126498']
const subjects:Record<string,string>={'tour-2470006':'relation/10647068','tour-129703':'way/168364800','tour-126510':'way/170403802','tour-2492348':'way/914963586','tour-126498':'way/914963586'}
/** Exact fit in camera coordinates. Preserve target and direction, and only move
 * outward when a corner would cross the 5% viewport inset. */
export function fitSubjectCamera(camera:T.PerspectiveCamera,target:T.Vector3,corners:readonly T.Vector3[],inset=.95){
  if(!corners.length)return false
  const direction=camera.position.clone().sub(target).normalize(),right=new T.Vector3().crossVectors(camera.up,direction).normalize(),up=new T.Vector3().crossVectors(direction,right).normalize()
  const tanV=Math.tan(T.MathUtils.degToRad(camera.fov)/2),tanH=tanV*camera.aspect
  let required=0
  for(const corner of corners){const q=corner.clone().sub(target),depth=q.dot(direction);required=Math.max(required,depth+Math.abs(q.dot(right))/(tanH*inset),depth+Math.abs(q.dot(up))/(tanV*inset),depth+camera.near*2)}
  if(required<=camera.position.distanceTo(target)+1e-7)return false
  camera.position.copy(target).addScaledVector(direction,required)
  camera.lookAt(target);camera.updateMatrixWorld(true);return true
}
/** Whole Adventure includes the tower and indoor adventure footprint. Focus on
 * Adventure itself remains the normal close view. All coordinates are metres. */
export function subjectCorners(siteId:string,raw:unknown,selected='whole'):T.Vector3[]{
  const osm=subjects[siteId];if(!osm)return []
  const buildings=((raw as {buildings?:Building[]})?.buildings??[])
  const whole=selected==='whole'||!selected
  const selectedOsm=selected.replace(/^(way|relation)-/,'$1/')
  if(!whole&&selectedOsm!==osm&&!(['tour-2492348','tour-126498'].includes(siteId)&&/sky|스카이/i.test(selected)))return []
  const result:T.Vector3[]=[]
  for(const b of buildings){
    if(b.osm!==osm&&!(whole&&siteId==='tour-126498'&&b.osm==='way/26281660'))continue
    const ring=siteId==='tour-126510'?fullJeongjeon:b.ring
    if(!ring?.length)continue
    const xs=ring.filter((_,i)=>i%2===0),zs=ring.filter((_,i)=>i%2===1),pad=siteId==='tour-126510'?4:1
    const height=b.osm===osm?({'tour-2470006':32,'tour-129703':47,'tour-126510':10.5,'tour-2492348':556,'tour-126498':556}[siteId]??b.height??20):b.height??30
    for(const x of [Math.min(...xs)-pad,Math.max(...xs)+pad])for(const z of [Math.min(...zs)-pad,Math.max(...zs)+pad])for(const y of [0,height])result.push(new T.Vector3(x,y,z))
  }
  return result
}
