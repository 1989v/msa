import {it,expect} from 'vitest'
import * as T from 'three'
import raw from '../../../../public/dioramas/tours/tour-128526.json'
import {SceneGeometry} from './scene-geometry'
import {cityGateFrame,addIndividualHeritage} from './scene-heritage'
it('keeps the three actual Wolji hall plans separate and their viewing bays open',()=>{
 for(const id of ['way/477417217','way/477417218','way/477417219']){
  const b=raw.buildings.find(b=>b.osm===id)!,g=new SceneGeometry(),o=cityGateFrame(b.ring)
  g.currentOsm=id;expect(addIndividualHeritage(g,b)).toBe(true)
  const root=g.finish();root.updateMatrixWorld(true)
  if(o.d>o.w){[o.w,o.d]=[o.d,o.w];o.angle+=Math.PI/2}
  const f=new T.Matrix4().makeRotationY(o.angle);f.setPosition(o.x,0,o.z)
  // Cast inside a bay rather than through a column at the centre line.
  const x=o.w*.04
  const ray=new T.Raycaster(new T.Vector3(x,2.5,20).applyMatrix4(f),new T.Vector3(0,0,-1).transformDirection(f),0,40)
  expect(ray.intersectObjects(root.children),id).toHaveLength(0)
  const box=new T.Box3().setFromObject(root);expect(box.max.y).toBeLessThan(12);expect(box.max.y).toBeGreaterThan(7)
  for(const m of root.children)expect(m.userData.guideFaceRanges.every((r:{osm:string})=>r.osm===id)).toBe(true)
  g.dispose()
 }
})
