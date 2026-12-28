import { describe, expect, it } from 'vitest'
import * as T from 'three'
import { buildTourScene } from './scene'
import { SceneGeometry, palaceRoof, pointInRing } from './scene-geometry'
import changdeok from '../../../../public/dioramas/tours/tour-127642.json'
import changgyeong from '../../../../public/dioramas/tours/tour-126511.json'
import deoksu from '../../../../public/dioramas/tours/tour-126509.json'
import gyeonghui from '../../../../public/dioramas/tours/tour-126484.json'
import park from '../../../../public/dioramas/tours/tour-126485.json'
import { namsanTower } from './namsan'
import namsan from '../../../../public/dioramas/tours/tour-126535.json'
import unhyeon from '../../../../public/dioramas/tours/tour-127454.json'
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
  it('renders the mapped throne halls with distinct tier counts and window materials',()=>{
    for(const [id,data,name,tiered,gold] of [
      ['127642',changdeok,'인정전',true,true],['126511',changgyeong,'명정전',false,false],
      ['126509',deoksu,'중화전',false,true],['126484',gyeonghui,'숭정전',false,false],
    ] as const){
      const building=data.buildings.find(b=>b.name===name)!
      const xs=building.ring.filter((_,i)=>i%2===0),zs=building.ring.filter((_,i)=>i%2===1)
      const x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2
      const world=buildTourScene({id:'tour-'+id,radius:450} as Site,{buildings:[building]})
      expect(world.heightAt(x,z)).toBeGreaterThan(tiered?17:10)
      expect(world.heightAt(x,z)).toBeLessThan(tiered?19:12)
      expect(world.root.getObjectByName(gold?'gold':'green')).toBeDefined()
      if(name==='명정전'){const size=new T.Box3().setFromObject(world.root.getObjectByName('tile')!).getSize(new T.Vector3());expect(size.z).toBeGreaterThan(size.x)}
      const duplicate=buildTourScene({id:'tour-'+id,radius:450} as Site,{buildings:[building,{ring:[x-2,z-2,x+2,z-2,x+2,z+2,x-2,z+2],height:120}]})
      expect(duplicate.heightAt(x,z)).toBe(world.heightAt(x,z))
      duplicate.dispose();world.dispose()
    }
  })
  it('preserves the mapped Unhyeongung inner courtyard and undecorated timber',()=>{
    const building=unhyeon.buildings.find(b=>b.name==='운현궁')!
    const hole=building.holes![0],xs=hole.filter((_,i)=>i%2===0),zs=hole.filter((_,i)=>i%2===1)
    const world=buildTourScene({id:'tour-127454',radius:450} as Site,{buildings:[building]})
    expect(world.root.getObjectByName('bark')).toBeDefined()
    expect(world.root.getObjectByName('green')).toBeUndefined()
    expect(world.heightAt((Math.min(...xs)+Math.max(...xs))/2,(Math.min(...zs)+Math.max(...zs))/2)).toBe(0)
    world.dispose()
  })
  it('builds the official-height Seoul Tower, separate lattice transmitter and open octagonal pavilion',()=>{
    const buildings=namsan.buildings.filter(b=>['relation/16474080','way/238866254','way/1555991263'].includes(b.osm))
    const world=buildTourScene({id:'tour-126535',radius:450} as Site,{buildings})
    expect(new T.Box3().setFromObject(world.root).max.y).toBeCloseTo(237)
    expect(world.heightAt(36.5,-23.7)).toBeCloseTo(237)
    expect(world.heightAt(50,-23.7)).toBeGreaterThan(140)
    expect(world.root.getObjectByName('towerGlass')).toBeDefined()
    const pavilion=buildTourScene({id:'tour-126535',radius:450} as Site,{buildings:buildings.filter(b=>b.osm==='way/1555991263')})
    expect(pavilion.heightAt(-19.9,-67.3)).toBeGreaterThan(7)
    expect(pavilion.heightAt(-19.9,-61.7)).toBeLessThan(1.3)
    pavilion.dispose();world.dispose()
  })
  it('renders both native crops with the same 237 metre tower and northwest summit camera',()=>{
    for(const [id,data] of [['tour-126535',namsan],['tour-126485',park]] as const){
      const world=buildTourScene({id,radius:data.radius} as Site,data),tower=namsanTower(id)
      expect(world.heightAt(tower.x,tower.z)).toBeCloseTo(237)
      expect(new T.Box3().setFromObject(world.root).max.y).toBeCloseTo(237)
      expect(world.camera.eye[0]).toBeLessThan(tower.x)
      expect(world.camera.eye[2]).toBeLessThan(tower.z)
      expect(world.camera.target[0]).toBeCloseTo(tower.x)
      expect(world.camera.target[2]).toBeCloseTo(tower.z)
      world.dispose()
    }
  })
  it('matches an independent downward ray across curved roofs, terraces and empty ground',()=>{
    const world=buildTourScene(site,{buildings:[{name:'근정전',ring}]})
    const ray=new T.Raycaster()
    for(const x of [-31,-14,0,13,32])for(const z of [87,101,115,127,145]){
      ray.set(new T.Vector3(x,200,z),new T.Vector3(0,-1,0))
      const reference=ray.intersectObjects(world.root.children,false)[0]?.point.y??0
      expect(world.heightAt(x,z)).toBeCloseTo(Math.max(0,reference),7)
    }
    world.dispose()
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
