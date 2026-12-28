import { expect,it } from 'vitest'
import * as T from 'three'
import museumData from '../../../../public/dioramas/tours/tour-129703.json'
import ddpData from '../../../../public/dioramas/tours/tour-2470006.json'
import { buildTourScene } from './scene'
import { landmarkFrame,fullJeongjeon } from './scene-seoul-landmarks'
import type { Site } from './types'
const data=(id:string)=>id==='tour-129703'?museumData:ddpData
it('keeps the museum central passage open beneath its bridge',()=>{
  const raw=data('tour-129703'),b=raw.buildings.find((b:{osm:string})=>b.osm==='way/168364800')!,o=landmarkFrame(b.ring)
  const world=buildTourScene({id:'tour-129703',radius:600} as Site,{buildings:[b]})
  const x=-o.w*.16,c=Math.cos(o.angle),s=Math.sin(o.angle),wx=o.x+c*x,wz=o.z-s*x
  const ray=new T.Raycaster(new T.Vector3(wx+s*200,10,wz+c*200),new T.Vector3(-s,0,-c),0,400)
  expect(world.heightAt(wx,wz)).toBeGreaterThan(40)
  expect(ray.intersectObjects(world.root.children).filter(hit=>hit.object.name==='plaster')).toHaveLength(0)
  expect(new T.Box3().setFromObject(world.root).max.y).toBeLessThan(48);world.dispose()
})
it('retains the asymmetric DDP footprint and finite curved cladding',()=>{
  const raw=data('tour-2470006'),b=raw.buildings.find((b:{osm:string})=>b.osm==='relation/10647068')!,world=buildTourScene({id:'tour-2470006',radius:600} as Site,{buildings:[b]})
  const metal=world.root.getObjectByName('towerMetal') as T.Mesh
  expect([...metal.geometry.getAttribute('position').array].every(Number.isFinite)).toBe(true)
  expect(new T.Box3().setFromObject(metal).max.y).toBeGreaterThan(30)
  expect(world.camera.target[2]).toBeLessThan(-50);world.dispose()
})
it('uses the recovered full Jeongjeon footprint beyond the crop with a 19-bay hall',()=>{
  const world=buildTourScene({id:'tour-126510',radius:450} as Site,{buildings:[{name:'정전',ring:fullJeongjeon,osm:'way/170403802'}]})
  expect(new T.Box3().setFromObject(world.root.getObjectByName('tile')!).min.z).toBeLessThan(-450)
  expect(world.camera.target[2]).toBeLessThan(-400)
  expect(world.root.getObjectByName('timber')).toBeTruthy();world.dispose()
})

it('keeps south-facing glazing and shrine steps on the visible local positive-Z side',()=>{
  const museum=museumData.buildings.find(b=>b.osm==='way/168364800')!
  for(const ring of [museum.ring,fullJeongjeon]){
    const o=landmarkFrame(ring)
    expect(Math.cos(o.angle)).toBeGreaterThan(.8)
    // A displacement along local positive Z must move south in map coordinates.
    expect(o.z+Math.cos(o.angle)*10).toBeGreaterThan(o.z)
  }
})
