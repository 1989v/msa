import {expect,it} from 'vitest'
import * as T from 'three'
import raw from '../../../../public/dioramas/tours/tour-128622.json'
import {SceneGeometry} from './scene-geometry'
import {addMappedSight} from './scene-sights'
import {dongnimmunFrame} from './scene-dongnimmun'
import {guideFromFace} from './guide-picking'
const b=raw.buildings.find(b=>b.osm==='relation/10776430')!
it('preserves official Dongnimmun envelope, open arch and exact guide faces',()=>{
 const g=new SceneGeometry();g.currentOsm=b.osm;expect(addMappedSight(g,b)).toBe(true);const root=g.finish();root.updateMatrixWorld(true)
 const o=dongnimmunFrame(b),frame=new T.Matrix4().makeRotationY(o.angle);frame.setPosition(o.x,0,o.z)
 const inverse=frame.clone().invert(),box=new T.Box3();root.traverse(m=>{if(m instanceof T.Mesh){const p=m.geometry.attributes.position;for(let i=0;i<p.count;i++)box.expandByPoint(new T.Vector3().fromBufferAttribute(p,i).applyMatrix4(inverse))}})
 expect(box.min.y).toBeCloseTo(0);expect(box.max.y).toBeCloseTo(14.28);expect(box.max.x-box.min.x).toBeCloseTo(11.48,3)
 const ray=(x:number,y:number)=>new T.Raycaster(new T.Vector3(x,y,20).applyMatrix4(frame),new T.Vector3(0,0,-1).transformDirection(frame),0,40).intersectObjects(root.children)
 expect(ray(0,1)).toHaveLength(0);expect(ray(0,9)).toHaveLength(0);expect(ray(0,10.8).length).toBeGreaterThan(0)
 for(const x of [-4,4]){const hit=ray(x,3)[0];expect(hit).toBeDefined();expect(guideFromFace(hit.faceIndex,hit.object.userData.guideFaceRanges,['relation-10776430'])).toBe('relation-10776430')}
 expect(root.children.length).toBeLessThanOrEqual(6);g.dispose()
})
it('replaces both Yeongeunmun bases with tapered square granite shafts',()=>{
 const bases=raw.buildings.filter(b=>b.osm==='relation/14390958');expect(bases).toHaveLength(2)
 for(const b of bases){const g=new SceneGeometry();expect(addMappedSight(g,b)).toBe(true);const box=new T.Box3().setFromObject(g.finish());expect(box.min.y).toBeCloseTo(0);expect(box.max.y).toBeCloseTo(4.665);g.dispose()}
})
it('suppresses the exact duplicate OSM roof overlapping the monument',()=>{const g=new SceneGeometry();expect(addMappedSight(g,{osm:'way/777660094',ring:[]})).toBe(true);expect(g.finish().children).toHaveLength(0);g.dispose()})
it('keeps the real crop central passage clear despite duplicate mapped building parts',async()=>{
 const {buildTourScene}=await import('./scene'),world=buildTourScene({id:'tour-128622',radius:300} as import('./types').Site,raw),o=dongnimmunFrame(b)
 world.root.updateMatrixWorld(true)
 const s=Math.sin(o.angle),c=Math.cos(o.angle),hits=new T.Raycaster(new T.Vector3(o.x+s*5,3,o.z+c*5),new T.Vector3(-s,0,-c),0,10).intersectObjects(world.root.children,true)
 expect(hits).toHaveLength(0);world.dispose()
})
