import {expect,it} from 'vitest'
import * as T from 'three'
import raw from '../../../../public/dioramas/tours/tour-128162.json'
import {SceneGeometry} from './scene-geometry'
import {addHeritageGate,cityGateFrame,SUNGNYEMUN,supersededHeritagePart} from './scene-heritage'
import {guideFromFace} from './guide-picking'
const b=raw.buildings.find(b=>b.osm===SUNGNYEMUN)!
it('preserves the real gate orientation, open vault, estimated envelope and ownership',()=>{
 const g=new SceneGeometry();g.currentOsm=b.osm;expect(addHeritageGate(g,b)).toBe(true)
 const root=g.finish();root.updateMatrixWorld(true)
 const o=cityGateFrame(b.ring),frame=new T.Matrix4().makeRotationY(o.angle);frame.setPosition(o.x,0,o.z)
 expect(Math.abs(o.angle)).toBeGreaterThan(.6);expect(Math.abs(o.angle)).toBeLessThan(.9)
 const ray=(x:number,y:number)=>new T.Raycaster(new T.Vector3(x,y,25).applyMatrix4(frame),new T.Vector3(0,0,-1).transformDirection(frame),0,50).intersectObjects(root.children)
 expect(ray(0,1)).toHaveLength(0);expect(ray(0,4.6)).toHaveLength(0)
 expect(ray(2.3,4.6).length).toBeGreaterThan(0);expect(ray(0,5.7).length).toBeGreaterThan(0)
 const hit=ray(8,3)[0];expect(guideFromFace(hit.faceIndex,hit.object.userData.guideFaceRanges,['relation-10647050'])).toBe('relation-10647050')
 const box=new T.Box3().setFromObject(root);expect(box.max.y).toBeCloseTo(18.57,1);expect(root.children.length).toBeLessThan(12)
 g.dispose()
})
it('suppresses exactly six mapped gate parts only when their replacement exists',()=>{
 const parts=raw.buildings.filter(b=>supersededHeritagePart(b,raw.buildings));expect(parts).toHaveLength(6)
 expect(supersededHeritagePart(parts[0],[])).toBe(false)
 expect(supersededHeritagePart({osm:'way/other',ring:b.ring},raw.buildings)).toBe(false)
})
it('keeps the production scene passage open after overlapping OSM parts are removed',async()=>{
 const {buildTourScene}=await import('./scene'),world=buildTourScene({id:'tour-128162',radius:450} as import('./types').Site,raw),o=cityGateFrame(b.ring)
 const frame=new T.Matrix4().makeRotationY(o.angle);frame.setPosition(o.x,0,o.z)
 const ray=new T.Raycaster(new T.Vector3(0,2,12).applyMatrix4(frame),new T.Vector3(0,0,-1).transformDirection(frame),0,24)
 expect(ray.intersectObjects(world.root.children)).toHaveLength(0);world.dispose()
})
it('keeps Heunginjimun court empty and vault traversable on the real mapped C-wall',async()=>{
 const raw=(await import('../../../../public/dioramas/tours/tour-126514.json')).default,b=raw.buildings.find(b=>b.osm==='way/320783808')!
 const g=new SceneGeometry();g.currentOsm=b.osm;expect(addHeritageGate(g,b)).toBe(true);const root=g.finish();root.updateMatrixWorld(true)
 const f=new T.Matrix4().makeRotationY(-Math.atan2(51.01,8.48));f.setPosition(b.ring[0]-3.5,0,b.ring[1]+26.3)
 const ray=new T.Raycaster(new T.Vector3(0,2,6.5).applyMatrix4(f),new T.Vector3(0,0,-1).transformDirection(f),0,13)
 expect(ray.intersectObjects(root.children)).toHaveLength(0)
 const court=new T.Raycaster(new T.Vector3(10,3,8),new T.Vector3(0,-1,0),0,2.9)
 expect(court.intersectObjects(root.children)).toHaveLength(0)
 expect(new T.Box3().setFromObject(root).max.y).toBeGreaterThan(19);g.dispose()
})
it('uses individually selected heritage objects and preserves exact guide ownership',async()=>{
 const {addIndividualHeritage}=await import('./scene-heritage')
 for(const [file,id] of [['tour-125906','way/786450290'],['tour-128144','way/432721256'],['tour-126175','way/1512014366']]){
  const raw=(await import(`../../../../public/dioramas/tours/${file}.json`)).default,b=raw.buildings.find((b:{osm:string})=>b.osm===id)
  const g=new SceneGeometry();g.currentOsm=id;expect(addIndividualHeritage(g,b)).toBe(true)
  const root=g.finish();expect(root.children.length).toBeGreaterThan(2)
  for(const mesh of root.children)expect(mesh.userData.guideFaceRanges.every((r:{osm:string})=>r.osm===id)).toBe(true)
  g.dispose()
 }
 const g=new SceneGeometry();expect(addIndividualHeritage(g,{ring:b.ring,osm:'way/other'})).toBe(false);g.dispose()
})
it('preserves Janganmun mapped court and full-depth arched passage',async()=>{
 const data=(await import('../../../../public/dioramas/tours/tour-125555.json')).default
 const parts=data.buildings.filter(b=>b.osm==='relation/15611203'),tower=parts.find(b=>b.ring.length<30)!
 const o=cityGateFrame(tower.ring);if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
 const frame=new T.Matrix4().makeRotationY(o.angle);frame.setPosition(o.x,0,o.z)
 const g=new SceneGeometry();g.currentOsm=tower.osm
 for(const b of parts)expect(addHeritageGate(g,b)).toBe(true)
 const root=g.finish();root.updateMatrixWorld(true)
 const ray=(x:number,y:number)=>new T.Raycaster(new T.Vector3(x,y,o.d/2+2).applyMatrix4(frame),new T.Vector3(0,0,-1).transformDirection(frame),0,o.d+4).intersectObjects(root.children)
 expect(ray(0,2)).toHaveLength(0);expect(ray(0,4.6)).toHaveLength(0)
 expect(ray(5,2).length).toBeGreaterThan(0);expect(ray(0,6).length).toBeGreaterThan(0)
 expect(new T.Box3().setFromObject(root).max.y).toBeGreaterThan(18)
 g.dispose()
})
it('keeps the northeastern circular tower hollow with an open small entry',async()=>{
 const raw=(await import('../../../../public/dioramas/tours/tour-125555.json')).default
 const b=raw.buildings.find(b=>b.osm==='way/1026076007')!,o=cityGateFrame(b.ring)
 if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
 const frame=new T.Matrix4().makeRotationY(o.angle);frame.setPosition(o.x,0,o.z)
 const g=new SceneGeometry();addHeritageGate(g,b);const root=g.finish();root.updateMatrixWorld(true)
 const r=Math.max(o.w,o.d)*.88
 const ray=new T.Raycaster(new T.Vector3(0,1,r+1).applyMatrix4(frame),new T.Vector3(0,0,-1).transformDirection(frame),0,r+1)
 expect(ray.intersectObjects(root.children)).toHaveLength(0);g.dispose()
})
