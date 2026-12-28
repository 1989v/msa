import {describe,it,expect} from 'vitest'
import {woodlandTrees} from './scene-forest'
import {pointInRing} from './scene-geometry'
const square=[-200,-200,200,-200,200,200,-200,200]
const hole=[-35,-35,35,-35,35,35,-35,35]
describe('bounded clustered woodland',()=>{
  it('is deterministic, irregular and cheaper than the previous lattice',()=>{
    const areas=[{kind:'forest',ring:square}]
    const a=woodlandTrees(areas,[],[],[])
    expect(a).toEqual(woodlandTrees(areas,[],[],[]))
    expect(a.length).toBeGreaterThan(100)
    expect(a.length*20).toBeLessThanOrEqual(25*25*100)
    expect(new Set(a.map(t=>Math.round(t.h)) ).size).toBeGreaterThan(5)
    expect(new Set(a.map(t=>Math.round(t.x%16)) ).size).toBeGreaterThan(10)
  })
  it('respects woodland holes, ocean, building footprints and routes',()=>{
    const trees=woodlandTrees([{kind:'forest',ring:square,holes:[hole]}],[{ring:[80,80,150,80,150,150,80,150]}],[{line:[-200,-90,200,-90],width:6}],[],(x)=>x< -140)
    for(const t of trees){
      expect(pointInRing(t.x,t.z,hole)).toBe(false)
      expect(t.x-t.r).toBeGreaterThanOrEqual(-140)
      expect(Math.abs(t.z+90)).toBeGreaterThanOrEqual(6)
      expect(pointInRing(t.x,t.z,[80,80,150,80,150,150,80,150])).toBe(false)
    }
  })
  it('retains mapped coordinates and can disable inferred woodland for grassland',()=>{
    const trees=woodlandTrees([{kind:'forest',ring:square}],[],[],[10,20,-70,30],()=>false,false)
    expect(trees.map(({x,z})=>[x,z])).toEqual([[10,20],[-70,30]])
    expect(trees.every(t=>t.mapped)).toBe(true)
  })
})
