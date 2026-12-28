import { describe, expect, it } from 'vitest';
import * as T from 'three';
import { focusNamsanCamera, towerScreenStrip, avoidTowerLabel, overlaps } from './namsan-camera';
import { namsanTower, namsanOffset } from './namsan';
describe('native Namsan landmark framing', () => {
  for (const id of ['tour-126535', 'tour-126485']) for (const [w, h] of [[1440, 800], [390, 844]]) for (const close of [false, true]) {
    it(`${id} ${w}x${h} ${close ? 'guide' : 'opening/reset'}`, () => {
      const d = namsanTower(id), o = namsanOffset(id), base = new T.Vector3(d.x, d.y, d.z);
      const camera = new T.PerspectiveCamera(45, w / h, .5, 20000);
      camera.position.set(0, 1700, 1); // previous overhead orbit must not survive
      const target = new T.Vector3();
      focusNamsanCamera(camera, target, base, { eye: [-310+o.x,124,-410+o.z], target: [36.5+o.x,62,-23.7+o.z] }, close);
      const tip = base.clone().add(new T.Vector3(0,237,0)).project(camera), shaft = base.clone().project(camera);
      expect(tip.y).toBeLessThan(.94); expect(shaft.y).toBeGreaterThan(-.94);
      const occupancy = (tip.y-shaft.y)/2;
      expect(occupancy).toBeGreaterThan(close ? .70 : .49); expect(occupancy).toBeLessThan(close ? .80 : .62);
      expect(camera.position.y-target.y).toBeLessThan(camera.position.distanceTo(target)*.2);
      const strip=towerScreenStrip(camera,base,w,h)!;
      const label=avoidTowerLabel({x:w/2-60,y:h/2,w:120,h:44},strip,w,h);
      expect(label).toBeDefined(); expect(overlaps(label!,strip)).toBe(false);
      expect(label!.x).toBeGreaterThanOrEqual(4); expect(label!.x+label!.w).toBeLessThanOrEqual(w-4);
    });
  }
  it('rejects a tower behind the camera and crowded label bounds', () => {
    const camera=new T.PerspectiveCamera(45,1,.5,20000);
    camera.position.set(0,0,-100);camera.lookAt(0,0,-200);camera.updateMatrixWorld(true);
    expect(towerScreenStrip(camera,new T.Vector3(),390,844)).toBeUndefined();
    expect(avoidTowerLabel({x:100,y:100,w:200,h:44},{x:20,y:0,w:350,h:800},390,844)).toBeUndefined();
  });
});
