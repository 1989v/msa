import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { focusGateCamera, gateCameraSubject, isGateCloseView } from '../../src/pages/place/tour3d/guide-camera';

const footprint = { ring: [182.83, 241.15, 203.82, 241.15, 203.82, 261.06, 182.83, 261.06] };
describe('Dongnimmun close camera', () => {
  for (const [width, height] of [[1280, 800], [390, 844], [844, 390]]) {
    it(`frames the entire gate at ${width}x${height}`, () => {
      const camera = new THREE.PerspectiveCamera(45, width / height, .5, 20000);
      const target = new THREE.Vector3();
      focusGateCamera(camera, target, footprint, 0);
      const projected = gateCameraSubject(footprint, 0).corners.map(p => p.project(camera));
      for (const p of projected) {
        expect(Math.abs(p.x)).toBeLessThanOrEqual(.760001);
        expect(Math.abs(p.y)).toBeLessThanOrEqual(.760001);
        expect(p.z).toBeGreaterThan(-1);
        expect(p.z).toBeLessThan(1);
      }
      if (width > height) {
        const coverage = (Math.max(...projected.map(p => p.y)) - Math.min(...projected.map(p => p.y))) / 2;
        expect(coverage).toBeGreaterThan(.70);
        expect(coverage).toBeLessThanOrEqual(.80);
      }
      expect(camera.position.x).toBeGreaterThan(target.x);
      expect(camera.position.z).toBeGreaterThan(target.z);
    });
  }
  it('reselecting restores a deterministic close pose after orbit or zoom', () => {
    const camera = new THREE.PerspectiveCamera(45, 1.6, .5, 20000);
    const target = new THREE.Vector3();
    focusGateCamera(camera, target, footprint, 0);
    const eye = camera.position.clone();
    camera.position.set(-400, 400, 200);
    target.set(100, 90, 0);
    focusGateCamera(camera, target, footprint, 0);
    expect(camera.position.distanceTo(eye)).toBeLessThan(1e-9);
    expect(target.toArray()).toEqual([193.325, 7.14, 251.10500000000002]);
  });
  it('whole-park reset and other sites retain their existing camera path', () => {
    expect(isGateCloseView('tour-128622', '')).toBe(false);
    expect(isGateCloseView('tour-128622', 'whole')).toBe(false);
    expect(isGateCloseView('other', 'relation-10776430')).toBe(false);
    expect(isGateCloseView('tour-128622', 'relation-10776430')).toBe(true);
  });
});
