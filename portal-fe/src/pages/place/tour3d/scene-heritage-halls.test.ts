import {expect,it} from 'vitest'
import * as T from 'three'
import school from '../../../../public/dioramas/tours/tour-126517.json'
import bulguk from '../../../../public/dioramas/tours/tour-126166.json'
import {cityGateFrame,addIndividualHeritage} from './scene-heritage'
import {heritageFootprintPieces,traditionalProfiles} from './scene-heritage-halls'
import {pointInRing,SceneGeometry} from './scene-geometry'
it('models all selected exact profiles from real maps without classifying neighbours',()=>{
 const scenes=Object.values(import.meta.glob(['../../../../public/dioramas/tours/tour-*.json','../../../../public/dioramas/tours/gyeongbokgung.json'],{eager:true,import:'default'}))
 expect(scenes).toHaveLength(105)
 const buildings=scenes.flatMap(d=>(d as {buildings:typeof school.buildings}).buildings)
 for(const id of Object.keys(traditionalProfiles)){
  const b=buildings.find(b=>b.osm===id)!;expect(b,id).toBeDefined()
  const g=new SceneGeometry();g.currentOsm=id;expect(addIndividualHeritage(g,b)).toBe(true)
  const root=g.finish();root.updateMatrixWorld(true)
  const box=new T.Box3().setFromObject(root)
  expect(box.max.y,id).toBeGreaterThan(3.5);expect(box.max.y,id).toBeLessThan(23)
  for(const mesh of root.children){expect(mesh.userData.guideFaceRanges.every((r:{osm:string})=>r.osm===id)).toBe(true);const p=(mesh as T.Mesh).geometry.attributes.position;for(let i=0;i<p.count;i++)expect(Number.isFinite(p.getY(i))).toBe(true)}
  g.dispose()
 }
 const g=new SceneGeometry();expect(addIndividualHeritage(g,{ring:school.buildings[0].ring,osm:'way/not-selected'})).toBe(false);g.dispose()
})
it('partitions the irregular Myeongnyundang without filling its mapped missing corners',()=>{
 const b=school.buildings.find(b=>b.osm==='way/415700719')!,o=cityGateFrame(b.ring)
 if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
 const ps=heritageFootprintPieces(b,o);expect(ps.length).toBeGreaterThan(1)
 const c=Math.cos(o.angle),s=Math.sin(o.angle)
 let area=0
 for(const p of ps){expect(pointInRing(o.x+c*p.x+s*p.z,o.z-s*p.x+c*p.z,b.ring)).toBe(true);area+=p.w*p.d}
 expect(area).toBeLessThan(o.w*o.d*.9)
})
it('retains traversable central gate bay while enclosing the two guardian chambers',()=>{
 const b=bulguk.buildings.find(b=>b.osm==='way/382655136')!,o=cityGateFrame(b.ring),g=new SceneGeometry()
 if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
 addIndividualHeritage(g,b);const root=g.finish();root.updateMatrixWorld(true)
 const f=new T.Matrix4().makeRotationY(o.angle);f.setPosition(o.x,0,o.z)
 const ray=(x:number)=>new T.Raycaster(new T.Vector3(x,2,12).applyMatrix4(f),new T.Vector3(0,0,-1).transformDirection(f),0,24).intersectObjects(root.children)
 expect(ray(0)).toHaveLength(0);expect(ray(o.w*.3).length).toBeGreaterThan(0);g.dispose()
})
it('renders both gabled roof slopes as upward-facing surfaces',()=>{
 const b=bulguk.buildings.find(b=>b.osm==='way/244539246')!,g=new SceneGeometry();addIndividualHeritage(g,b);const root=g.finish()
 const tile=root.children.find(m=>m.name==='tile') as T.Mesh,n=tile.geometry.attributes.normal
 for(let i=0;i<n.count;i++)expect(n.getY(i)).toBeGreaterThan(0)
 g.dispose()
})
it('leaves Imryugak undercroft open below its raised timber deck',async()=>{
 const raw=(await import('../../../../public/dioramas/tours/tour-125949.json')).default
 const b=raw.buildings.find(b=>b.osm==='way/1455100148')!,o=cityGateFrame(b.ring)
 if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
 const g=new SceneGeometry();addIndividualHeritage(g,b);const root=g.finish();root.updateMatrixWorld(true)
 const frame=new T.Matrix4().makeRotationY(o.angle);frame.setPosition(o.x,0,o.z)
 const ray=new T.Raycaster(new T.Vector3(0,1.5,20).applyMatrix4(frame),new T.Vector3(0,0,-1).transformDirection(frame),0,40)
 expect(ray.intersectObjects(root.children)).toHaveLength(0);g.dispose()
})
