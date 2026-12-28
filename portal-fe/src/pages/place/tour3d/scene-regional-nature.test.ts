import { describe, expect, it } from 'vitest'
import * as T from 'three'
import { addRegionalNature, regionalNatureCamera } from './scene-regional-nature'
import { isOcean, sampleElevation } from './scene-elevation'
import dem from './seoul-elevation.json'
import peaks from '../../../../public/dioramas/tours/tour-125913.json'
describe('source registered regional nature',()=>{
  it('keeps lighthouse landward and five coastal crops bounded',()=>{
    expect(isOcean('tour-128022',10,-5)).toBe(false)
    for(const id of ['tour-128022','tour-126081','tour-127515','tour-753306','tour-879086'] as const){
      const g=dem.grids[id];expect(g.size).toBe(33);expect(g.landMask).toHaveLength(1089)
      expect(g.landMask).toContain('0');expect(g.landMask).toContain('1')
      for(let i=0;i<1089;i++)if(g.landMask[i]==='0')expect(sampleElevation(id,i%33*50-800,Math.floor(i/33)*50-800)).toBe(0)
    }
  })
  it('uses mapped rock holes and central pavilion',()=>{
    const root=new T.Group();addRegionalNature(root,'tour-125913',peaks.areas)
    const rock=root.children.find(c=>c.name==='stone') as T.Mesh;rock.geometry.computeBoundingBox()
    expect(rock.geometry.boundingBox!.min.x).toBeCloseTo(-123.67,2)
    expect(rock.geometry.boundingBox!.max.z).toBeCloseTo(71.18,2)
    expect(root.children.some(c=>c.name==='tile')).toBe(true)
  })
  it('leaves unverified waterfall geometry out',()=>{
    for(const id of ['tour-126438','tour-126437']){const root=new T.Group();addRegionalNature(root,id,[]);expect(root.children).toHaveLength(0);expect(regionalNatureCamera(id)).toBeUndefined()}
  })
})
