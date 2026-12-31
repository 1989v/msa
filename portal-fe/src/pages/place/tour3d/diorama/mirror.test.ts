import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { facingWater, gatherWaters } from './mirror';

const spot = (x: number, y: number, z: number, area = 100) => ({ at: new THREE.Vector3(x, y, z), area });
const eye = (x: number, y: number, z: number, tx: number, ty: number, tz: number) => {
  const camera = new THREE.PerspectiveCamera(45, 1.6, 0.5, 5000);
  camera.position.set(x, y, z);
  camera.lookAt(tx, ty, tz);
  camera.updateMatrixWorld(true);
  return camera;
};

describe('water that mirrors', () => {
  it('gathers points of one height into one surface and leaves out specks', () => {
    const waters = gatherWaters([spot(0, 2, 0), spot(10, 2.1, 0), spot(50, 9, 0), spot(90, -4, 0, 20)]);
    expect(waters.map((water) => [water.level, water.spots.length])).toEqual([[2, 2], [9, 1]]);
  });

  it('picks the surface in front of the eye, not a larger one behind it', () => {
    const waters = gatherWaters([spot(0, 0, -30, 200), spot(0, 5, 60, 5000)]);
    expect(facingWater(waters, eye(0, 8, 0, 0, 0, -30))?.level).toBe(0);
    expect(facingWater(waters, eye(0, 8, 0, 0, 5, 60))?.level).toBe(5);
  });

  it('finds none from below the surface or with no water in view', () => {
    const waters = gatherWaters([spot(0, 10, -30, 500)]);
    expect(facingWater(waters, eye(0, 4, 0, 0, 10, -30))).toBeNull();
    expect(facingWater(waters, eye(0, 14, 0, 0, 10, 30))).toBeNull();
  });
});
