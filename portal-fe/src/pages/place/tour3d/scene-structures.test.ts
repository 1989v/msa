import { expect,it } from 'vitest';
import * as T from 'three';
import { SceneGeometry } from './scene-geometry';
import { addMappedStructure } from './scene-structures';
import { createGuideFraming,focusGuideCamera,guideCameraDirection } from './guide-framing';

it('builds a 47m front steeple and 23m cruciform nave with owned, inset-safe geometry',()=>{
  const g=new SceneGeometry();g.currentOsm='way/210335697';
  expect(addMappedStructure(g,{osm:g.currentOsm,ring:[]})).toBe(true);
  const root=g.finish(),subject=createGuideFraming(root)('way-210335697')!;
  expect(subject.box.max.y).toBeCloseTo(47,3);
  const front=new T.Vector3(199,60,-150),hits=new T.Raycaster(front,new T.Vector3(0,-1,0)).intersectObject(root,true);
  expect(hits[0].point.y).toBeGreaterThan(40);
  expect(root.children.map(o=>o.name)).toEqual(expect.arrayContaining(['timber','tile','towerGlass','stone']));
  for(const aspect of [.5625,1.777]){
    const camera=new T.PerspectiveCamera(45,aspect,.5,20000),target=new T.Vector3();
    focusGuideCamera(camera,target,subject,guideCameraDirection('tour-264311',{eye:[0,1,1],target:[0,0,0]}));
    for(const p of subject.corners){const ndc=p.clone().project(camera);expect(Math.abs(ndc.x)).toBeLessThan(.76001);expect(Math.abs(ndc.y)).toBeLessThan(.76001)}
  }
  expect(g.frame).toBeUndefined();g.dispose();
});
it('leaves unrelated structures to their existing models',()=>{
  expect(addMappedStructure(new SceneGeometry(),{osm:'way/123',ring:[]})).toBe(false);
});

it('models the verified greenhouse as a concave well with tall exterior ribs',()=>{
 const g=new SceneGeometry();g.currentOsm='way/643248046';
 addMappedStructure(g,{osm:g.currentOsm,ring:[-50,-50,50,-50,50,50,-50,50]});
 const root=g.finish(),subject=createGuideFraming(root)('way-643248046')!;
 expect(subject.box.max.y).toBeGreaterThan(24);expect(subject.box.max.y).toBeLessThan(27);
 const hit=(x:number)=>new T.Raycaster(new T.Vector3(x,40,0),new T.Vector3(0,-1,0)).intersectObject(root,true)[0].point.y;
 expect(hit(0)).toBeGreaterThanOrEqual(14);expect(hit(0)).toBeLessThan(14.3);expect(hit(45)).toBeGreaterThan(19);
 expect(subject.box.max.x-subject.box.min.x).toBeGreaterThan(100);g.dispose();
});
it('keeps the Jeongnim pagoda stone throughout its measured 8.33m height',()=>{
 const g=new SceneGeometry();g.currentOsm='way/860922356';
 addMappedStructure(g,{osm:g.currentOsm,ring:[-4,-4,4,-4,4,4,-4,4]});
 const root=g.finish(),subject=createGuideFraming(root)('way-860922356')!;
 expect(subject.box.max.y).toBeCloseTo(8.33,4);
 expect(root.children.every(o=>['stone','gateGranite','gateGraniteCool'].includes(o.name))).toBe(true);
 expect(subject.box.max.x-subject.box.min.x).toBeCloseTo(5.2,4);g.dispose();
});
