import { it,expect } from 'vitest'
import * as T from 'three'
import { readFileSync } from 'node:fs'
import { SceneGeometry } from './scene-geometry'
import { addRegionalModern,regionalModernCoverage } from './scene-modern-regions'
it('uses mapped footprints and limits Gamcheon detailed houses to the central 480',()=>{
 const data=JSON.parse(readFileSync('public/dioramas/tours/tour-1997221.json','utf8'));let count=0,faces=0
 for(const b of data.buildings){const g=new SceneGeometry();if(addRegionalModern(g,b)){count++;const root=g.finish();root.traverse(o=>{if(o instanceof T.Mesh)faces+=o.geometry.getAttribute('position').count/3})}g.dispose()}
 expect(count).toBe(480);expect(regionalModernCoverage().gamcheon).toBe(480);expect(faces).toBeLessThan(100000)
})
it('constructs finite named regional structures without camera or terrain modifications',()=>{
 const ids=new Set(regionalModernCoverage().structures)
 for(const cid of ['2465107','132532','2675068','730441'])for(const b of JSON.parse(readFileSync('public/dioramas/tours/tour-'+cid+'.json','utf8')).buildings){if(!ids.has(b.osm))continue;ids.delete(b.osm);const g=new SceneGeometry();g.currentOsm=b.osm;expect(addRegionalModern(g,b)).toBe(true);g.finish().traverse(o=>{if(o instanceof T.Mesh)expect(Array.from(o.geometry.getAttribute('position').array).every(Number.isFinite)).toBe(true)});g.dispose()}
 expect(ids.size).toBe(0)
})
