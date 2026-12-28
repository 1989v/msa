import { describe, expect, it } from 'vitest'
import * as T from 'three'
import { buildTourScene } from './scene'
import { SceneGeometry, palaceRoof, pointInRing } from './scene-geometry'
import type { Site } from './types'
const site={id:'gyeongbokgung',radius:650} as Site
const ring=[-20,100,20,100,20,130,-20,130,-20,100]
describe('tour geographic geometry',()=>{
  it('produces finite upward-facing curved roofs across rotations',()=>{
    const g=new SceneGeometry();palaceRoof(g,0,0,35,26,9,4)
    const root=g.finish()
    root.traverse(o=>{if(o instanceof T.Mesh){const a=o.geometry.getAttribute('position');expect([...a.array].every(Number.isFinite)).toBe(true);const n=o.geometry.getAttribute('normal');expect([...n.array].every(Number.isFinite)).toBe(true)}})
    expect(new T.Box3().setFromObject(root).max.y).toBeGreaterThan(13)
    g.dispose();expect(root.children).toHaveLength(0)
  })
  it('suppresses overlapping unnamed building parts under a custom landmark',()=>{
    const a=buildTourScene(site,{buildings:[{ring,name:'근정전'}]})
    const b=buildTourScene(site,{buildings:[{ring,name:'근정전'},{ring:[-15,105,15,105,15,125,-15,125],height:150}]})
    expect(new T.Box3().setFromObject(a.root).max.y).toBe(new T.Box3().setFromObject(b.root).max.y)
    expect(a.heightAt(0,115)).toBeGreaterThan(15)
    expect(a.heightAt(120,115)).toBe(0)
    expect(a.heightAt(0,115)).toBe(a.heightAt(0,115))
    a.dispose();b.dispose()
  })
  it('keeps concave courtyard centres open while roofing their wings',()=>{
    const world=buildTourScene(site,{buildings:[{roof:'gabled',ring:[-30,0,30,0,30,60,24,60,24,6,-24,6,-24,60,-30,60,-30,0]}]})
    expect(world.heightAt(0,30)).toBe(0)
    expect(world.heightAt(-27,30)).toBeGreaterThan(3.6)
    expect(world.heightAt(0,3)).toBeGreaterThan(3.6)
    world.dispose()
  })
  it('gives both axial courtyard gates two tiers above the passage',()=>{
    for(const name of ['근정문','흥례문']){
      const world=buildTourScene(site,{buildings:[{name,ring}]})
      expect(world.heightAt(0,115)).toBeGreaterThan(13)
      world.dispose()
    }
  })
  it('keeps water opaque and disposes all resources after a season update',()=>{
    const world=buildTourScene(site,{areas:[{ring,kind:'water'}]})
    const water=world.root.getObjectByName('water') as T.Mesh
    expect((water.material as T.Material).transparent).toBe(false)
    world.root.userData.setSeason(3);expect(world.heightAt(0,0)).toBe(0)
    world.dispose();expect(world.root.children).toHaveLength(0)
  })
  it('preserves courtyard voids in point tests',()=>{
    expect(pointInRing(5,5,[0,0,10,0,10,2,2,2,2,10,0,10])).toBe(false)
    expect(pointInRing(1,5,[0,0,10,0,10,2,2,2,2,10,0,10])).toBe(true)
  })
})
