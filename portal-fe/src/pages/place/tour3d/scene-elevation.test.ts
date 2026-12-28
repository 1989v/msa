import { describe, expect, it } from 'vitest'
import * as T from 'three'
import { applySceneElevation, sampleElevation, terrainHeight, isOcean } from './scene-elevation'
import type { Site } from './types'
import dem from './seoul-elevation.json'
import { namsanOffset, namsanScale, namsanTower } from './namsan'
import { elevationSiteIds } from './elevation-sites'

describe('Seoul source terrain',()=>{
  it('has source tile checksums and metre grid dimensions',()=>{
    expect(elevationSiteIds.filter(id=>id!=='tour-126485').sort()).toEqual(Object.keys(dem.grids).sort())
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
  it('shares the actual summit DEM and native GPS positions in both crops',()=>{
    const o=namsanOffset('tour-126485'),scale=namsanScale('tour-126485')
    for(const [x,z] of [[36.5,-23.7],[-20,-67],[600,0],[-400,200]]){
      expect(terrainHeight('tour-126485',x*scale+o.x,z+o.z)).toBeCloseTo(terrainHeight('tour-126535',x,z),8)
    }
    expect(namsanTower('tour-126485').height).toBe(237)
    expect(terrainHeight('tour-126485',namsanTower('tour-126485').x,namsanTower('tour-126485').z)).toBe(0)
  })
  it('retains measured relief inside both mountain site cores',()=>{
    for(const id of ['tour-809190','tour-126479']){
      expect(terrainHeight(id,100,0)).toBeCloseTo(sampleElevation(id,100,0)-sampleElevation(id,0,0),5)
      expect(Math.abs(terrainHeight(id,100,0))).toBeGreaterThan(1)
    }
  })
  it('anchors new crops geographically with bounded source grids',()=>{
    for(const id of ['tour-126435','tour-1997221','tour-125586','tour-129501'] as const){
      const grid=dem.grids[id]
      expect(grid.size).toBe(33)
      expect(grid.spacing*(grid.size-1)).toBe(grid.extent*2)
      expect(terrainHeight(id,0,0)).toBe(0)
      expect(sampleElevation(id,0,0)).toBe(grid.metres[(grid.metres.length-1)/2])
    }
    // Cone north of tourist coordinate; sea east. No invented summit relocation.
    expect(sampleElevation('tour-126435',-75,-225)).toBeGreaterThan(140)
    expect(sampleElevation('tour-126435',1200,0)).toBe(0)
    expect(sampleElevation('tour-125586',0,0)).toBe(440)
    expect(sampleElevation('tour-125586',1100,-1600)).toBeGreaterThan(1000)
    expect(sampleElevation('tour-1997221',0,0)).toBe(148)
    expect(sampleElevation('tour-1997221',300,800)).toBeGreaterThan(300)
  })
  it('uses source coastlines rather than positive DEM ocean noise',()=>{
    for(const id of ['tour-126435','tour-126848','tour-125773','tour-126438','tour-126437'] as const){
      const g=dem.grids[id]
      expect(g.landMask).toHaveLength(g.size*g.size)
      expect(g.landMask).toContain('0');expect(g.landMask).toContain('1')
      for(let j=0;j<g.size;j++)for(let i=0;i<g.size;i++){
        const x=i*g.spacing-g.extent,z=j*g.spacing-g.extent
        if(isOcean(id,x,z))expect(sampleElevation(id,x,z)).toBe(0)
      }
    }
    expect(isOcean('tour-126435',0,-225)).toBe(false)
    expect(isOcean('tour-126435',900,-225)).toBe(true)
    expect(isOcean('tour-126435',-1050,-1050)).toBe(false)
  })
  it('keeps mapped coastal water level at the sea datum',()=>{
    const root=new T.Group(),geometry=new T.PlaneGeometry(100,100)
    geometry.rotateX(-Math.PI/2)
    const mesh=new T.Mesh(geometry,new T.MeshStandardMaterial());mesh.name='water';root.add(mesh)
    applySceneElevation(root,{id:'tour-126435'} as Site)
    const p=mesh.geometry.getAttribute('position')
    for(let i=0;i<p.count;i++)expect(p.getY(i)).toBeCloseTo(-99,5)
    root.traverse(o=>{if(o instanceof T.Mesh)o.geometry.dispose()})
  })
  it('leaves protected palace batches untouched without subdivision',()=>{
    const root=new T.Group(),geometry=new T.PlaneGeometry(1300,1300)
    geometry.rotateX(-Math.PI/2)
    const mesh=new T.Mesh(geometry,new T.MeshStandardMaterial());mesh.name='paving';root.add(mesh)
    const before=Array.from(geometry.getAttribute('position').array)
    applySceneElevation(root,{id:'gyeongbokgung'} as Site)
    expect(mesh.geometry).toBe(geometry)
    expect(Array.from(geometry.getAttribute('position').array)).toEqual(before)
    root.traverse(o=>{if(o instanceof T.Mesh)o.geometry.dispose()})
  })
  it('moves mountain tree solids rigidly with one shared elevation offset',()=>{
    const root=new T.Group(),geometry=new T.IcosahedronGeometry(4,1)
    geometry.translate(100,5,100)
    const mesh=new T.Mesh(geometry,new T.MeshStandardMaterial());mesh.name='leaf';root.add(mesh)
    const p=geometry.getAttribute('position'),before=Array.from(p.array)
    applySceneElevation(root,{id:'tour-126479'} as Site)
    const delta=p.getY(0)-before[1]
    for(let i=0;i<p.count;i++){
      expect(p.getX(i)).toBe(before[i*3])
      expect(p.getZ(i)).toBe(before[i*3+2])
      expect(p.getY(i)-before[i*3+1]).toBeCloseTo(delta,4)
    }
    root.traverse(o=>{if(o instanceof T.Mesh)o.geometry.dispose()})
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
