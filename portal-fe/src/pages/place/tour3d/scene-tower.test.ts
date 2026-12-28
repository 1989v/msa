import { expect, it } from 'vitest'
import * as T from 'three'
import { SceneGeometry } from './scene-geometry'
import { addTowerBuilding } from './scene-tower'
const plaza={osm:'relation/16474080',ring:[20,-40,60,-40,60,0,20,0]}
it('preserves 237m tower height with visible banded mast above the deck',()=>{
  const g=new SceneGeometry()
  expect(addTowerBuilding(g,plaza)).toBe(true)
  const root=g.finish(),bounds=new T.Box3().setFromObject(root)
  expect(bounds.min.y).toBeCloseTo(0)
  expect(bounds.max.y).toBeCloseTo(237)
  for(const name of ['towerRed','towerWhite']){
    const mast=new T.Box3().setFromObject(root.getObjectByName(name)!)
    expect(mast.min.y).toBeGreaterThan(160)
    expect(mast.max.y).toBeGreaterThan(225)
    expect(mast.max.x-mast.min.x).toBeGreaterThan(4)
  }
  const ray=new T.Raycaster(new T.Vector3(36.5,220,-40),new T.Vector3(0,0,1))
  expect(ray.intersectObjects(root.children).length).toBeGreaterThan(0)
  expect(root.children.length).toBeLessThan(10)
  g.dispose()
})
it('offsets the fixed centre without shifting an already projected plaza twice',()=>{
  const g=new SceneGeometry(),offset={x:400,z:-300}
  addTowerBuilding(g,{...plaza,ring:plaza.ring.map((v,i)=>v+(i%2?offset.z:offset.x))},offset)
  const root=g.finish(),mast=new T.Box3().setFromObject(root.getObjectByName('towerRed')!)
  expect(mast.getCenter(new T.Vector3()).x).toBeCloseTo(436.5,0)
  const base=new T.Box3().setFromObject(root.getObjectByName('modern')!)
  expect(base.min.x).toBe(420)
  expect(base.min.z).toBe(-340)
  g.dispose()
})
