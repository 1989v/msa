import * as THREE from 'three';
import type { GuideFootprint } from './guide-mapping';
import { gateCameraSubject } from './guide-camera';

/** Allocate only for the Dongnimmun site. No orbit-driven shadow updates.
 * skyColor is the canvas's resolved CSS background (or the native QA sky).
 * Call lightChanged after changing the sun position, and setActive on focus. */
export function createGateLighting(renderer: THREE.WebGLRenderer, scene: THREE.Scene,
  sun: THREE.DirectionalLight, root: THREE.Object3D, footprint: GuideFootprint,
  skyColor: THREE.ColorRepresentation) {
  const centre = gateCameraSubject(footprint, 0).target;
  const original = {
    enabled: renderer.shadowMap.enabled, type: renderer.shadowMap.type,
    autoUpdate: renderer.shadowMap.autoUpdate,
    background: scene.background, fog: scene.fog, castShadow: sun.castShadow,
    target: sun.target, position: sun.position.clone(),
    shadowCamera: sun.shadow.camera.clone(), mapSize: sun.shadow.mapSize.clone(),
    bias: sun.shadow.bias, normalBias: sun.shadow.normalBias,
    shadowAutoUpdate: sun.shadow.autoUpdate,
  };
  const meshes: { mesh: THREE.Mesh; cast: boolean; receive: boolean }[] = [];
  root.traverse(object => {
    if (object instanceof THREE.Mesh) meshes.push({ mesh: object, cast: object.castShadow, receive: object.receiveShadow });
  });
  const target = new THREE.Object3D();
  target.position.copy(centre);
  scene.add(target);
  const sky = new THREE.Color(skyColor);
  const fog = new THREE.Fog(sky, 85, 650);
  const shadow = sun.shadow;
  function configureShadow() {
    shadow.mapSize.set(1024, 1024);
    shadow.camera.left = shadow.camera.bottom = -23;
    shadow.camera.right = shadow.camera.top = 23;
    shadow.camera.near = 1;
    shadow.camera.far = 130;
    shadow.camera.updateProjectionMatrix();
    shadow.bias = -.00015;
    shadow.normalBias = .035;
    shadow.autoUpdate = false;
  }
  let active = false;
  let disposed = false;
  function refresh() {
    const direction = original.position.clone().normalize();
    sun.position.copy(centre).addScaledVector(direction, 65);
    renderer.shadowMap.needsUpdate = true;
    shadow.needsUpdate = true;
  }
  function releaseMap() {
    shadow.map?.dispose();
    shadow.map = null;
    shadow.mapPass?.dispose();
    shadow.mapPass = null;
  }
  return {
    setActive(next: boolean) {
      if (disposed || next === active) return;
      active = next;
      if (active) {
        configureShadow();
        original.position.copy(sun.position);
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFShadowMap;
        renderer.shadowMap.autoUpdate = false;
        sun.castShadow = true;
        sun.target = target;
        for (const { mesh } of meshes) { mesh.castShadow = true; mesh.receiveShadow = true; }
        scene.background = sky;
        scene.fog = fog;
        refresh();
      } else {
        renderer.shadowMap.enabled = original.enabled;
        renderer.shadowMap.type = original.type;
        renderer.shadowMap.autoUpdate = original.autoUpdate;
        renderer.shadowMap.needsUpdate = false;
        sun.castShadow = original.castShadow;
        sun.target = original.target;
        sun.position.copy(original.position);
        for (const { mesh, cast, receive } of meshes) { mesh.castShadow = cast; mesh.receiveShadow = receive; }
        scene.background = original.background;
        scene.fog = original.fog;
        releaseMap();
        shadow.camera.copy(original.shadowCamera);
        shadow.mapSize.copy(original.mapSize);
        shadow.bias = original.bias;
        shadow.normalBias = original.normalBias;
        shadow.autoUpdate = original.shadowAutoUpdate;
        shadow.needsUpdate = false;
      }
    },
    lightChanged() {
      if (disposed) return;
      original.position.copy(sun.position);
      if (active) refresh();
    },
    dispose() {
      if (disposed) return;
      this.setActive(false);
      releaseMap();
      target.removeFromParent();
      disposed = true;
    },
  };
}
