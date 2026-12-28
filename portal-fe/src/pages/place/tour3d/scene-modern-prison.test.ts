import { expect,it } from 'vitest'
import * as T from 'three'
import { SceneGeometry } from './scene-geometry'
import { addModernPrison } from './scene-modern-prison'
import prison from '../../../../public/dioramas/tours/tour-130152.json'
import park from '../../../../public/dioramas/tours/tour-128622.json'
it('preserves five guide owners and finite mapped geometry in both overlapping crops',()=>{
 for(const source of [prison,park])for(const name of ['중앙사','12옥사','9옥사','사형장','여옥사']){
  const b=source.buildings.find(b=>b.name===name)!,g=new SceneGeometry();g.currentOsm=b.osm
  expect(addModernPrison(g,b)).toBe(true);const root=g.finish(),bounds=new T.Box3().setFromObject(root)
  expect(bounds.min.y).toBeCloseTo(0);expect(bounds.max.y).toBeGreaterThan(name==='사형장'?5:9)
  expect(bounds.max.x-bounds.min.x).toBeLessThan(90)
  root.traverse(o=>{if(o instanceof T.Mesh){expect(o.userData.guideFaceRanges.every((r:{osm:string})=>r.osm===b.osm)).toBe(true);expect(Array.from(o.geometry.getAttribute('position').array).every(Number.isFinite)).toBe(true)}});g.dispose()
 }
})
it('declines unrelated buildings',()=>expect(addModernPrison(new SceneGeometry(),{osm:'way/1',ring:[0,0,1,0,1,1]})).toBe(false))
