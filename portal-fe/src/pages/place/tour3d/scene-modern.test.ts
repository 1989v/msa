import { it,expect } from 'vitest'
import * as T from 'three'
import { readFileSync,readdirSync } from 'node:fs'
import { SceneGeometry } from './scene-geometry'
import { addModernSight,modernProfiles } from './scene-modern'
it('generates finite individually mapped structures and keeps all guide owners',()=>{
 const found=new Set<string>()
 const scenes=readdirSync('public/dioramas/tours').filter(x=>/^(gyeongbokgung|tour-\d+)\.json$/.test(x))
 expect(scenes).toHaveLength(105)
 for(const file of scenes){const data=JSON.parse(readFileSync('public/dioramas/tours/'+file,'utf8'));for(const b of data.buildings){if(!modernProfiles[b.osm]||found.has(b.osm))continue;found.add(b.osm);const g=new SceneGeometry();g.currentOsm=b.osm;expect(addModernSight(g,b)).toBe(true);const root=g.finish();expect(new T.Box3().setFromObject(root).min.y).toBeGreaterThanOrEqual(-.01);root.traverse(o=>{if(o instanceof T.Mesh){expect(Array.from(o.geometry.getAttribute('position').array).every(Number.isFinite)).toBe(true);expect(o.userData.guideFaceRanges.every((r:{osm:string})=>r.osm===b.osm)).toBe(true)}});g.dispose()}}
 expect([...found].sort()).toEqual(Object.keys(modernProfiles).sort())
})

it('leaves the MMCA courtyard open beneath a vertical sightline',()=>{
 const data=JSON.parse(readFileSync('public/dioramas/tours/tour-1934593.json','utf8')),b=data.buildings.find((b:{osm:string})=>b.osm==='relation/14956894'),hole=b.holes[1],xs=hole.filter((_:number,i:number)=>i%2===0),zs=hole.filter((_:number,i:number)=>i%2===1),x=(Math.min(...xs)+Math.max(...xs))/2,z=(Math.min(...zs)+Math.max(...zs))/2,g=new SceneGeometry();addModernSight(g,b);const root=g.finish();root.updateMatrixWorld(true);expect(new T.Raycaster(new T.Vector3(x,30,z),new T.Vector3(0,-1,0)).intersectObjects(root.children)).toHaveLength(0);g.dispose()
})
