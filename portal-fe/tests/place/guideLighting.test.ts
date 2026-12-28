import { describe, expect, it, vi } from 'vitest';
import * as THREE from 'three';
import { createGateLighting } from '../../src/pages/place/tour3d/guide-lighting';

function fixture() {
  const shadowMap = { enabled: false, type: THREE.BasicShadowMap, autoUpdate: true, needsUpdate: false };
  const renderer = { shadowMap } as unknown as THREE.WebGLRenderer;
  const scene = new THREE.Scene();
  const root = new THREE.Group();
  const mesh = new THREE.Mesh();
  root.add(mesh);
  const sun = new THREE.DirectionalLight();
  sun.position.set(450, 500, 135);
  scene.add(root, sun);
  const position = sun.position.clone();
  const lighting = createGateLighting(renderer, scene, sun, root,
    { ring: [182.83, 241.15, 203.82, 241.15, 203.82, 261.06, 182.83, 261.06] }, 'lightgray');
  return { lighting, shadowMap, scene, mesh, sun, position };
}
describe('focused Dongnimmun lighting', () => {
  it('fits a local PCF1024 shadow and fog only on entry', () => {
    const { lighting, shadowMap, scene, mesh, sun } = fixture();
    expect(shadowMap.enabled).toBe(false);
    expect(scene.fog).toBeNull();
    lighting.setActive(true);
    expect(shadowMap).toMatchObject({ enabled: true, type: THREE.PCFShadowMap, autoUpdate: false, needsUpdate: true });
    expect(sun.shadow.autoUpdate).toBe(false);
    expect(sun.shadow.mapSize.toArray()).toEqual([1024, 1024]);
    expect(sun.shadow.camera.left).toBe(-23);
    expect(sun.shadow.camera.right).toBe(23);
    expect(sun.target.position.y).toBe(7.14);
    expect(mesh.castShadow && mesh.receiveShadow).toBe(true);
    expect(scene.fog).toBeInstanceOf(THREE.Fog);
    // Repeating focus (including resize) must not refresh the shadow or change the sun.
    shadowMap.needsUpdate = false;
    sun.shadow.needsUpdate = false;
    const eye = sun.position.clone();
    lighting.setActive(true);
    expect(shadowMap.needsUpdate).toBe(false);
    expect(sun.shadow.needsUpdate).toBe(false);
    expect(sun.position.equals(eye)).toBe(true);
    sun.position.set(200, 300, 135);
    lighting.lightChanged();
    expect(shadowMap.needsUpdate).toBe(true);
    lighting.dispose();
  });
  it('reset restores the park and disposes the allocated depth map', () => {
    const { lighting, shadowMap, scene, mesh, sun, position } = fixture();
    const originalTarget = sun.target;
    lighting.setActive(true);
    const map = new THREE.WebGLRenderTarget(1024, 1024);
    sun.shadow.map = map;
    const disposed = vi.spyOn(map, 'dispose');
    lighting.setActive(false);
    expect(disposed).toHaveBeenCalledOnce();
    expect(sun.shadow.map).toBeNull();
    expect(shadowMap).toMatchObject({ enabled: false, type: THREE.BasicShadowMap, autoUpdate: true });
    expect(sun.castShadow).toBe(false);
    expect(sun.target).toBe(originalTarget);
    expect(sun.position.equals(position)).toBe(true);
    expect(mesh.castShadow || mesh.receiveShadow).toBe(false);
    expect(scene.background).toBeNull();
    expect(scene.fog).toBeNull();
    lighting.dispose();
    lighting.dispose();
    expect(scene.children).toHaveLength(2);
  });
});
