import { expect,it,vi } from 'vitest'
import * as T from 'three'
import raw from '../../../../public/dioramas/tours/tour-126532.json'
import { SceneGeometry } from './scene-geometry'
import { guideFromFace } from './guide-picking'
import { addMappedSight,peaceGateFrame } from './scene-sights'
const gate=raw.buildings.find(b=>b.osm==='relation/16563734')!
it('keeps official gate envelope, ground contact and a traversable central opening',()=>{
 const g=new SceneGeometry();expect(addMappedSight(g,gate)).toBe(true);const root=g.finish(),box=new T.Box3().setFromObject(root),o=peaceGateFrame(gate)
 expect(box.min.y).toBeCloseTo(0);expect(box.max.y).toBeCloseTo(24)
 const c=Math.cos(o.angle),s=Math.sin(o.angle),ray=new T.Raycaster(new T.Vector3(o.x+s*100,8,o.z+c*100),new T.Vector3(-s,0,-c),0,200)
 expect(ray.intersectObjects(root.children)).toHaveLength(0)
 const inverse=new T.Matrix4().makeRotationY(-o.angle).multiply(new T.Matrix4().makeTranslation(-o.x,0,-o.z)),local=new T.Box3();root.traverse(o=>{if(o instanceof T.Mesh){const p=o.geometry.attributes.position;for(let i=0;i<p.count;i++)local.expandByPoint(new T.Vector3().fromBufferAttribute(p,i).applyMatrix4(inverse))}});const size=local.getSize(new T.Vector3())
 expect(size.x).toBeCloseTo(62,3);expect(size.z).toBeGreaterThanOrEqual(37);expect(size.z).toBeLessThan(37.1)
 root.traverse(o=>{if(o instanceof T.Mesh)expect([...o.geometry.attributes.position.array].every(Number.isFinite)).toBe(true)});g.dispose()
})
it('does not replace unknown buildings',()=>{const g=new SceneGeometry();expect(addMappedSight(g,{osm:'way/1',ring:gate.ring})).toBe(false);expect(g.finish().children).toHaveLength(0);g.dispose()})

it('stacks exactly seven pagoda roofs within the official 3.34m×7.52m envelope',async()=>{
 const {addNamgyewon}=await import('./scene-sights'),g=new SceneGeometry(),added=vi.spyOn(g,'add');addNamgyewon(g,12,-20);expect(added.mock.calls.filter(([geometry])=>geometry.type==='CylinderGeometry')).toHaveLength(7);const root=g.finish(),box=new T.Box3().setFromObject(root),size=box.getSize(new T.Vector3())
 expect(box.min.y).toBeCloseTo(0);expect(size.y).toBeCloseTo(7.52);expect(size.x).toBeCloseTo(3.34);expect(size.z).toBeCloseTo(3.34)
 expect((box.min.x+box.max.x)/2).toBeCloseTo(12);expect((box.min.z+box.max.z)/2).toBeCloseTo(-20)
 // The seven separate overhangs produce seven widening transitions above the base.
 const ray=new T.Raycaster(new T.Vector3(13.4,10,-20),new T.Vector3(0,-1,0));expect(ray.intersectObjects(root.children).some(h=>h.point.y>2.8)).toBe(true);g.dispose()
})
it('builds two open watergate arches instead of a closed block',async()=>{
 const {default:raw}=await import('../../../../public/dioramas/tours/tour-2470006.json'),b=raw.buildings.find(b=>b.osm==='way/754311138')!,g=new SceneGeometry()
 g.currentOsm=b.osm;expect(addMappedSight(g,b)).toBe(true);g.currentOsm=undefined;const root=g.finish();root.updateMatrixWorld(true);expect(new T.Box3().setFromObject(root).min.y).toBeCloseTo(0)
 // Local X=+-2.3 are the paired openings. Check with exact construction frame.
 let longest=0,angle=0;for(let i=2;i<b.ring.length;i+=2){const dx=b.ring[i]-b.ring[i-2],dz=b.ring[i+1]-b.ring[i-1],l=dx*dx+dz*dz;if(l>longest){longest=l;angle=Math.atan2(-dz,dx)}}
 const c=Math.cos(angle),s=Math.sin(angle),xs=b.ring.filter((_,i)=>i%2===0).map((x,i)=>c*x-s*b.ring[i*2+1]),zs=b.ring.filter((_,i)=>i%2===1).map((z,i)=>s*b.ring[i*2]+c*z),x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
 const top=new T.Raycaster(new T.Vector3(c*x+s*z,20,-s*x+c*z),new T.Vector3(0,-1,0)).intersectObjects(root.children)[0];expect(guideFromFace(top.faceIndex,top.object.userData.guideFaceRanges,['way-754311138'])).toBe('way-754311138')
 for(const centre of [-2.3,2.3]){const wx=c*(x+centre)+s*z,wz=-s*(x+centre)+c*z,ray=new T.Raycaster(new T.Vector3(wx+s*50,.7,wz+c*50),new T.Vector3(-s,0,-c),0,100);expect(ray.intersectObjects(root.children)).toHaveLength(0)}g.dispose()
})
