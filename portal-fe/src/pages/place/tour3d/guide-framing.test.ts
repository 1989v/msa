// @vitest-environment node
import { expect, it } from 'vitest';
import * as T from 'three';
import { readFileSync } from 'node:fs';
import { fitSubjectCamera } from './scene-camera-fit';
import { buildTourScene } from './scene';
import sites from './sites.json';
import type { Site } from './types';
import { createGuideFraming, focusGuideCamera, guideCameraDirection, openingGuide, overviewEnvelope } from './guide-framing';

it('fits actual guide triangle envelopes across every bundled map in both orientations', () => {
  let maps = 0, guides = 0;
  const openings: string[] = [];
  for (const site of sites as Site[]) {
    const raw = JSON.parse(readFileSync(new URL(`../../../../public/dioramas/tours/${site.id}.json`, import.meta.url), 'utf8'));
    const model = buildTourScene(site, raw), envelope = createGuideFraming(model.root);
    maps++;
    const opening = openingGuide(site,envelope);
    if (opening) openings.push(`${site.id}: ${opening}`);
    for (const point of site.points) {
      const subject = envelope(point.id);
      if (!subject) continue;
      guides++;
      expect(envelope(point.id)).toBe(subject);
      for (const aspect of [360/640, 640/360]) {
        const camera = new T.PerspectiveCamera(45, aspect, .5, 20000), target = new T.Vector3();
        const direction = guideCameraDirection(site.id,model.camera);
        focusGuideCamera(camera,target,subject,direction);
        expect(target.distanceTo(subject.box.getCenter(new T.Vector3()))).toBeLessThan(.000001);
        for (const corner of subject.corners) {
          const p = corner.clone().project(camera);
          expect(Math.abs(p.x), `${site.id}/${point.id}`).toBeLessThanOrEqual(.760001);
          expect(Math.abs(p.y), `${site.id}/${point.id}`).toBeLessThanOrEqual(.760001);
          expect(p.z).toBeLessThan(1);
        }
      }
    }
    if (!site.points.length) expect(openingGuide(site,envelope)).toBeUndefined();
    model.dispose();
  }
  console.info(`Framing ${maps} maps, ${guides} guides; opening candidates (${openings.length}): ${openings.join(', ')}`);
  expect(maps).toBe(105);
  expect(guides).toBeGreaterThan(60);
}, 60000);

it('keeps unowned triangles out and respects indexed geometry and world transforms', () => {
  const geometry = new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute([0,0,0,2,0,0,0,2,0, 999,999,999],3));
  geometry.setIndex([0,1,2,1,2,3]);
  const mesh = new T.Mesh(geometry); mesh.position.set(5,10,20);
  mesh.userData.guideFaceRanges = [{osm:'way/1',start:0,count:1}];
  const get = createGuideFraming(mesh);
  expect(get('way-1')!.box.min.toArray()).toEqual([5,10,20]);
  expect(get('way-1')!.box.max.toArray()).toEqual([7,12,20]);
  expect(get('way-2')).toBeUndefined();
});

it('keeps the full measured Seongsan coastal crop in view from the verified sea direction',()=>{
 const site=(sites as Site[]).find(s=>s.id==='tour-126435')!;
 const raw=JSON.parse(readFileSync(new URL('../../../../public/dioramas/tours/tour-126435.json',import.meta.url),'utf8'));
 const model=buildTourScene(site,raw),subject=overviewEnvelope(site,model.root)!;
 expect(model.camera.eye).toEqual([850,240,-640]);expect(model.camera.target).toEqual([0,-40,-80]);
 expect(subject.box.min.x).toBeGreaterThanOrEqual(-site.radius);expect(subject.box.max.z).toBeLessThanOrEqual(site.radius);
 for(const aspect of [360/640,640/360]){
  const camera=new T.PerspectiveCamera(45,aspect,.5,20000),target=new T.Vector3(...model.camera.target);
  camera.position.fromArray(model.camera.eye);const direction=camera.position.clone().sub(target).normalize();
  fitSubjectCamera(camera,target,subject.corners,.9);camera.lookAt(target);camera.updateMatrixWorld(true);
  expect(camera.position.clone().sub(target).normalize().dot(direction)).toBeCloseTo(1,10);
  for(const corner of subject.corners){const p=corner.clone().project(camera);expect(Math.abs(p.x)).toBeLessThanOrEqual(.900001);expect(Math.abs(p.y)).toBeLessThanOrEqual(.900001)}
 }
 model.dispose();
});
it('does not open a hero which is absent from the selectable guides',()=>{
 expect(openingGuide({...sites[0],id:'gyeongbokgung',points:[]} as Site,()=>({box:new T.Box3(),corners:[]}))).toBeUndefined();
});
it('opens only the verified central subjects and preserves existing palace/archive choices',()=>{
 const expected={'tour-130152':'way-196064787','tour-125555':'relation-15611203','tour-126397':'way-666037082','tour-126175':'way-1512014366','tour-126511':'way-380863260'};
 for(const [siteId,id] of Object.entries(expected)){
  const site=(sites as Site[]).find(s=>s.id===siteId)!;
  const raw=JSON.parse(readFileSync(new URL(`../../../../public/dioramas/tours/${siteId}.json`,import.meta.url),'utf8'));
  const model=buildTourScene(site,raw),get=createGuideFraming(model.root);
  expect(openingGuide(site,get)).toBe(id);expect(get(id)!.box.isEmpty()).toBe(false);model.dispose();
 }
});
it('frames Wolji halls and pond together without requiring new guide labels',()=>{
 const site=(sites as Site[]).find(s=>s.id==='tour-128526')!;
 const raw=JSON.parse(readFileSync(new URL('../../../../public/dioramas/tours/tour-128526.json',import.meta.url),'utf8'));
 const model=buildTourScene(site,raw),subject=overviewEnvelope(site,model.root)!;
 expect(model.camera.target).toEqual([-130,5,44]);expect(model.camera.eye).toEqual([-20,90,175]);
 for(const aspect of [360/640,640/360]){
  const camera=new T.PerspectiveCamera(45,aspect,.5,20000),target=new T.Vector3(...model.camera.target);
  camera.position.fromArray(model.camera.eye);fitSubjectCamera(camera,target,subject.corners,.9);camera.lookAt(target);camera.updateMatrixWorld(true);
  for(const corner of subject.corners){const p=corner.clone().project(camera);expect(Math.abs(p.x)).toBeLessThanOrEqual(.900001);expect(Math.abs(p.y)).toBeLessThanOrEqual(.900001)}
 }
 expect(subject).toBeDefined();expect(subject.box.min.x).toBeGreaterThanOrEqual(-236);expect(subject.box.max.x).toBeLessThanOrEqual(-25);
 expect(subject.box.min.z).toBeLessThan(10);expect(subject.box.max.z).toBeGreaterThan(125);expect(subject.box.max.y).toBeGreaterThan(7);
 expect(openingGuide(site,createGuideFraming(model.root))).toBeUndefined();model.dispose();
});
