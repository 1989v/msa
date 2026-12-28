import { describe, expect, it } from 'vitest'
import * as T from 'three'
import { applySceneElevation, sampleElevation, terrainHeight } from './scene-elevation'
import type { Site } from './types'
import dem from './seoul-elevation.json'

describe('Seoul source terrain',()=>{
  it('has source tile checksums and metre grid dimensions',()=>{
    expect(Object.keys(dem.tilesSha256).length).toBeGreaterThan(0)
    for(const grid of Object.values(dem.grids))expect(grid.metres).toHaveLength(grid.size**2)
    expect(Object.values(dem.tilesSha256).every(hash=>/^[0-9a-f]{64}$/.test(hash))).toBe(true)
  })
  it('keeps palace platforms level and resolves north and west mountains',()=>{
    expect(terrainHeight('gyeongbokgung',0,0)).toBe(0)
    expect(terrainHeight('gyeongbokgung',500,-600)).toBe(0)
    expect(terrainHeight('gyeongbokgung',450,-2600)).toBeGreaterThan(200)
    expect(terrainHeight('gyeongbokgung',-1650,-500)).toBeGreaterThan(150)
  })
  it('preserves summit structures while descending Namsan slopes',()=>{
    expect(terrainHeight('tour-126535',-20,-67)).toBe(0)
    expect(terrainHeight('tour-126535',600,0)).toBeLessThan(-50)
    expect(sampleElevation('tour-126535',0,0)).toBeGreaterThan(200)
  })
  it('retains measured relief inside both mountain site cores',()=>{
    for(const id of ['tour-809190','tour-126479']){
      expect(terrainHeight(id,100,0)).toBeCloseTo(sampleElevation(id,100,0)-sampleElevation(id,0,0),5)
      expect(Math.abs(terrainHeight(id,100,0))).toBeGreaterThan(1)
    }
  })
  it('provides a finite upward terrain mesh before height queries',()=>{
    const root=new T.Group()
    applySceneElevation(root,{id:'gyeongbokgung'} as Site)
    const mesh=root.children[0] as T.Mesh
    const p=mesh.geometry.getAttribute('position'),n=mesh.geometry.getAttribute('normal')
    expect(p.count).toBeGreaterThan(10000)
    expect([...p.array].every(Number.isFinite)).toBe(true)
    for(let i=0;i<n.count;i++)expect(n.getY(i)).toBeGreaterThan(0)
    expect(root.userData.elevation.source).toContain('Terrarium')
    mesh.geometry.dispose()
  })
})
