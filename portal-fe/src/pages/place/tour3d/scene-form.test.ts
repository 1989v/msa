import { expect, it } from 'vitest'
import * as T from 'three'
import { SceneGeometry, palaceRoof } from './scene-geometry'
import { addLotteTower } from './scene-lotte'
import { buildTourScene } from './scene'
import type { Site } from './types'
it('preserves measured heights above the former 140m cap',()=>{
  const scene=buildTourScene({id:'test',radius:600} as Site,{buildings:[{height:555,ring:[-10,-10,10,-10,10,10,-10,10]}]})
  expect(scene.heightAt(0,0)).toBe(555);scene.dispose()
})
it('tapers Lotte crown to less than one quarter of its base width',()=>{
  const g=new SceneGeometry();addLotteTower(g,[-35,-35,35,-35,35,35,-35,35]);const root=g.finish()
  const mesh=root.getObjectByName('towerGlass') as T.Mesh,p=mesh.geometry.getAttribute('position')
  const widths=(low:number,high:number)=>{const xs=[];for(let i=0;i<p.count;i++)if(p.getY(i)>=low&&p.getY(i)<=high)xs.push(p.getX(i));return Math.max(...xs)-Math.min(...xs)}
  expect(widths(554,556)).toBeLessThan(widths(0,1)*.25)
  expect(new T.Box3().setFromObject(root).max.y).toBeCloseTo(555,0);g.dispose()
})
it('builds a hollow axial stair approach in each terrace',()=>{
  const scene=buildTourScene({id:'gyeongbokgung',radius:650} as Site,{buildings:[{name:'근정전',ring:[-20,-15,20,-15,20,15,-20,15]}]})
  expect(scene.heightAt(0,18.8)).toBeLessThan(scene.heightAt(10,18.8))
  expect(scene.heightAt(0,17)).toBeGreaterThan(scene.heightAt(0,18.8));scene.dispose()
})
it('adds raised tile ribs without nonfinite roof coordinates',()=>{
  const g=new SceneGeometry();palaceRoof(g,0,0,35,26,9,4);const root=g.finish()
  root.traverse(o=>{if(o instanceof T.Mesh)expect([...o.geometry.getAttribute('position').array].every(Number.isFinite)).toBe(true)})
  expect((root.getObjectByName('tileEdge') as T.Mesh).geometry.getAttribute('position').count).toBeGreaterThan(1000);g.dispose()
})
