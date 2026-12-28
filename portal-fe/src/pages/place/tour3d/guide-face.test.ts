import { describe, it, expect } from 'vitest';
import * as T from 'three';
import { SceneGeometry } from './scene-geometry';
import { guideFromFace, guidedGeometryOwner } from './guide-picking';
import { buildTourScene } from './scene';
import { localMeters } from './location';
import sites from './sites.json';
import palace from '../../../../public/dioramas/tours/gyeongbokgung.json';
import deoksu from '../../../../public/dioramas/tours/tour-126509.json';
import jeongdong from '../../../../public/dioramas/tours/tour-2778454.json';
import sungnyemun from '../../../../public/dioramas/tours/tour-128162.json';
import tower from '../../../../public/dioramas/tours/tour-2492348.json';
import type { Site } from './types';
function closest(root: T.Object3D, x: number, z: number) {
 root.updateMatrixWorld(true);
 return new T.Raycaster(new T.Vector3(x, 2000, z), new T.Vector3(0,-1,0)).intersectObject(root,true)[0];
}
describe('sparse guide identity on merged faces', () => {
 it('retains exact identity across batching without groups, and skips unstable ground', () => {
  const g = new SceneGeometry();
  g.box(20,2,0,10,4,10,'stone');
  g.currentOsm='way/1'; g.box(0,2,0,10,4,10,'stone'); g.box(0,5,0,4,2,4,'stone');
  g.polygon([-10,-10,10,-10,10,10,-10,10],0,'paving');
  g.currentOsm=undefined; g.box(40,2,0,10,4,10,'stone');
  const root=g.finish(), hit=closest(root,0,0);
  expect(guideFromFace(hit.faceIndex,hit.object.userData.guideFaceRanges,['way-1'])).toBe('way-1');
  expect(root.children).toHaveLength(2);
  for (const mesh of root.children as T.Mesh[]) expect(mesh.geometry.groups).toHaveLength(0);
  expect(root.children.find(m=>m.name==='stone')!.userData.guideFaceRanges).toHaveLength(1);
  expect(root.children.find(m=>m.name==='paving')!.userData.guideFaceRanges).toHaveLength(0);
  const other=closest(root,40,0);
  expect(guideFromFace(other.faceIndex,other.object.userData.guideFaceRanges,['way-1'])).toBeUndefined();
  g.dispose();
 });
 it('does not look through unassigned geometry or accept duplicate ids', () => {
  const g=new SceneGeometry();g.currentOsm='node/1';g.box(0,2,0,10,4,10,'stone');g.currentOsm=undefined;g.box(0,10,0,10,2,10,'leaf');
  const hit=closest(g.finish(),0,0);
  expect(guideFromFace(hit.faceIndex,hit.object.userData.guideFaceRanges,['node-1'])).toBeUndefined();
  expect(guideFromFace(0,[{start:0,count:2,osm:'node/1'}],['node-1','node/1'])).toBeUndefined();
  expect(guideFromFace(null,[{start:0,count:2,osm:'node/1'}],['node-1'])).toBeUndefined();
  g.dispose();
 });
 it.each([
  ['gyeongbokgung',palace,'근정문'],
  ['tour-2492348',tower,'롯데월드타워'],
  ['tour-126509',deoksu,'석조전'],
  ['tour-2778454',jeongdong,'중명전'],
  ['tour-128162',sungnyemun,'숭례문'],
 ] as const)('identifies actual %s guide despite overlapping footprints', (id,data,title) => {
  const site=sites.find(s=>s.id===id)! as Site;
  const point=site.points.find(p=>p.title.includes(title))!;
  expect(point).toBeDefined();
  const world=buildTourScene(site,data), p=localMeters(point,site), hit=closest(world.root,p.x,p.z);
  expect(hit).toBeDefined();
  expect(guideFromFace(hit.faceIndex,hit.object.userData.guideFaceRanges,site.points.map(p=>p.id))).toBe(point.id);
  world.dispose();
 });
});


it('assigns only verified contained roofs when their guide owner is present', () => {
 for (const [data, roofId, ownerId] of [
  [deoksu,'relation/19358510','relation/19357693'],
  [deoksu,'way/773001493','relation/19357693'],
  [jeongdong,'way/776578043','way/646147127'],
  [sungnyemun,'relation/10647048','relation/10647050'],
 ] as const) {
  for (const roof of data.buildings.filter(b=>b.osm===roofId)) {
   expect(guidedGeometryOwner(roof,new Set([ownerId]),data.buildings)).toBe(ownerId);
   expect(guidedGeometryOwner(roof,new Set(),data.buildings)).toBeUndefined();
   expect(guidedGeometryOwner({...roof,osm:'way/999'},new Set([ownerId]),data.buildings)).toBeUndefined();
   expect(guidedGeometryOwner({...roof,ring:roof.ring.map(v=>v+2000)},new Set([ownerId]),data.buildings)).toBeUndefined();
  }
 }
});
it('does not select the open Sojubang courtyard', () => {
 const site=sites.find(s=>s.id==='gyeongbokgung')! as Site;
 const point=site.points.find(p=>p.title==='소주방')!;
 const world=buildTourScene(site,palace), p=localMeters(point,site), hit=closest(world.root,p.x,p.z);
 expect(hit).toBeDefined();
 expect(guideFromFace(hit.faceIndex,hit.object.userData.guideFaceRanges,site.points.map(p=>p.id))).toBeUndefined();
 world.dispose();
});
