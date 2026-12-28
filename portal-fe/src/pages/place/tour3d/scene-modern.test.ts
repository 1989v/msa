import { it,expect } from 'vitest'
import * as T from 'three'
import { readFileSync,readdirSync } from 'node:fs'
import { SceneGeometry } from './scene-geometry'
import { addModernSight,modernProfiles } from './scene-modern'
it('generates finite individually mapped structures and keeps all guide owners',()=>{
 const found=new Set<string>()
 for(const file of readdirSync('public/dioramas/tours').filter(x=>x.endsWith('.json'))){const data=JSON.parse(readFileSync('public/dioramas/tours/'+file,'utf8'));for(const b of data.buildings){if(!modernProfiles[b.osm]||found.has(b.osm))continue;found.add(b.osm);const g=new SceneGeometry();g.currentOsm=b.osm;expect(addModernSight(g,b)).toBe(true);const root=g.finish();expect(new T.Box3().setFromObject(root).min.y).toBeGreaterThanOrEqual(-.01);root.traverse(o=>{if(o instanceof T.Mesh){expect(Array.from(o.geometry.getAttribute('position').array).every(Number.isFinite)).toBe(true);expect(o.userData.guideFaceRanges.every((r:{osm:string})=>r.osm===b.osm)).toBe(true)}});g.dispose()}}
 expect([...found].sort()).toEqual(Object.keys(modernProfiles).sort())
})
