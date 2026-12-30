import * as THREE from 'three';
import { readPack, type Pack, type PackNode } from './container';
import { drawBuildings, drawWalls } from './drawn';
import { packObject } from './geometry';
import { createSurface, type SurfaceTextures } from './material';
import { daylight } from './daylight';

export interface DioramaUrls { base: string; kit: { layers: string; court: string; slab: string; sky: string } }
export interface DioramaPart { term: string; at: THREE.Vector3; out: THREE.Vector3 }
export interface Diorama {
  root: THREE.Group;
  nodes: PackNode[];
  /** Named members of building `i`, in view coordinates. */
  parts: DioramaPart[][];
  heightAt(x: number, z: number): number;
  /** Requests detailed versions of the buildings nearest the view and keeps the light map around the view. */
  update(camera: THREE.PerspectiveCamera, target: THREE.Vector3): void;
  setTime(season: number, hour: number): void;
  detailed(i: number): boolean;
  view: { eye: THREE.Vector3; target: THREE.Vector3 };
  radius: number;
  /** Hides what must not count when the depth of the scene is read back. */
  backdrop: THREE.Object3D;
  dispose(): void;
}
/** Detailed buildings kept in memory at once. */
const CLOSE_TREES = 160, CLOSE_RANGE = 85;
export const NEAR_LIMIT = { small: 2, large: 5 };
export const toView = (p: readonly [number, number, number]) => new THREE.Vector3(p[0], p[2], -p[1]);

const image = async (url: string, signal?: AbortSignal) => {
  const response = await fetch(url, { signal });
  if (!response.ok) throw new Error(`Diorama image unavailable: ${response.status}`);
  return createImageBitmap(await response.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
};

/** Leaf cards cast round, broken shadows instead of squares. */
const leafDepthMaterial = () => {
  const material = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide });
  material.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aU; varying vec2 vLeaf;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLeaf=aU/512.;');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vLeaf;').replace('#include <map_fragment>', '{ vec2 q=vLeaf-.5; if(max(fwidth(vLeaf.x),fwidth(vLeaf.y))>0.&&length(q)*2.>.62+.36*sin(q.x*37.)*sin(q.y*41.)) discard; }');
  };
  return material;
};

export async function loadDiorama(urls: DioramaUrls, renderer: THREE.WebGLRenderer, options: { small: boolean; signal?: AbortSignal; invalidate: () => void }): Promise<Diorama> {
  const { small, signal, invalidate } = options;
  const folder = urls.base.slice(0, urls.base.lastIndexOf('/') + 1);
  const [base, layers, court, slab, sky] = await Promise.all([
    readPack(urls.base, signal), image(urls.kit.layers, signal), image(urls.kit.court, signal), image(urls.kit.slab, signal), image(urls.kit.sky, signal),
  ]);
  const header = base.header, radius = header.R!, nodes = header.nodes ?? [];
  const textures: SurfaceTextures = { layers, court, slab, sky, ground: await image(folder + header.ground, signal) };
  const surface = createSurface(textures, header.mats!, radius, small);
  Object.values(textures).forEach((bitmap: ImageBitmap) => bitmap.close());

  const root = new THREE.Group(), world = new THREE.Group();
  world.rotation.x = -Math.PI / 2;
  root.add(world, surface.dome);
  const alphaDepth = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide });
  const leafDepth = leafDepthMaterial();
  const far = nodes.map(() => new THREE.Group()), near = new Map<number, THREE.Group>(), used = new Map<number, number>(), pending = new Set<number>(), abort = new AbortController();
  const woods: Record<string, { light?: THREE.InstancedMesh; close?: THREE.InstancedMesh; all?: Float32Array }> = {};
  const place = (pack: Pack, group: (node?: number) => THREE.Object3D) => {
    for (const mesh of pack.header.meshes) {
      const object = packObject(pack, mesh, surface.material);
      const backdrop = mesh.name === 'mount' || mesh.name === 'ground';
      object.castShadow = !backdrop && !/^leaf/.test(mesh.name);
      object.receiveShadow = mesh.name !== 'mount';
      object.customDepthMaterial = alphaDepth;
      object.userData.ground = mesh.name === 'ground';
      object.userData.node = mesh.node;
      if (object instanceof THREE.InstancedMesh && /^tree/.test(mesh.name)) {
        const kind = mesh.name.slice(0, 5), pair = (woods[kind] ??= {});
        if (mesh.name.endsWith('h')) pair.close = object; else pair.light = object;
      }
      group(mesh.node).add(object);
    }
  };
  place(base, (node) => (node === undefined ? world : far[node]));
  const frames = nodes.map((node) => new THREE.Matrix4().makeRotationZ(node.a).setPosition(...node.c));
  const settle = (group: THREE.Group, i: number) => { group.userData.node = i; group.matrixAutoUpdate = false; group.matrix.copy(frames[i]); world.add(group); };
  far.forEach(settle);
  for (const [name, geometry] of [['city', header.city && drawBuildings(base.rows(header.city), header.mats!)], ['walls', header.walls && drawWalls(base.rows(header.walls), header.mats!)]] as const) {
    if (!geometry) continue;
    const object = new THREE.Mesh(geometry, surface.material);
    Object.assign(object, { name, castShadow: true, receiveShadow: true, customDepthMaterial: alphaDepth });
    world.add(object);
  }
  world.updateMatrixWorld(true);

  // Trees near the camera use the close-up model; the split is redone when the camera has moved a while.
  const wood = Object.values(woods).filter((pair) => pair.light && pair.close);
  for (const pair of wood) {
    pair.all = pair.light!.instanceMatrix.array.slice() as Float32Array;
    const close = new THREE.InstancedMesh(pair.close!.geometry, surface.material, CLOSE_TREES);
    Object.assign(close, { castShadow: true, receiveShadow: true, customDepthMaterial: leafDepth, frustumCulled: false, count: 0 });
    pair.light!.customDepthMaterial = leafDepth;
    pair.light!.frustumCulled = false;
    world.remove(pair.close!);
    pair.close!.dispose();
    pair.close = close;
    world.add(close);
  }
  const treesAt = new THREE.Vector3(1e9, 0, 0);
  const splitTrees = (camera: THREE.Vector3) => {
    if (camera.distanceTo(treesAt) < 14) return;
    treesAt.copy(camera);
    for (const pair of wood) {
      const all = pair.all!, light = pair.light!.instanceMatrix.array as Float32Array, close = pair.close!.instanceMatrix.array as Float32Array;
      let far = 0, near = 0;
      const count = Math.floor((all.length / 16) * (small ? 0.6 : 1));
      for (let i = 0; i < count; i++) {
        const o = i * 16, dx = all[o + 12] - camera.x, dy = -all[o + 13] - camera.z, dz = all[o + 14] - camera.y, row = all.subarray(o, o + 16);
        if (near < CLOSE_TREES && dx * dx + dy * dy + dz * dz < CLOSE_RANGE ** 2) close.set(row, near++ * 16);
        else light.set(row, far++ * 16);
      }
      pair.light!.count = far; pair.close!.count = near;
      pair.light!.instanceMatrix.needsUpdate = pair.close!.instanceMatrix.needsUpdate = true;
    }
    renderer.shadowMap.needsUpdate = true;
  };

  const sun = new THREE.DirectionalLight(0xffffff, 1);
  sun.castShadow = true;
  sun.shadow.mapSize.setScalar(small ? 2048 : 4096);
  sun.shadow.bias = -0.0004;
  sun.shadow.radius = 1.6;
  root.add(sun, sun.target);
  Object.assign(renderer.shadowMap, { enabled: true, type: THREE.PCFShadowMap, autoUpdate: false, needsUpdate: true });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;

  let direction = new THREE.Vector3(0, 1, 0);
  const centre = new THREE.Vector3(1e9, 0, 0);
  let span = 0;
  const shade = (at: THREE.Vector3, size: number, force = false) => {
    if (!force && Math.abs(Math.log(size / span)) < 0.3 && at.distanceTo(centre) < span * 0.3) return;
    centre.copy(at); span = size;
    const camera = sun.shadow.camera;
    Object.assign(camera, { left: -size, right: size, top: size, bottom: -size, near: 1, far: size * 4 + 900 });
    camera.updateProjectionMatrix();
    sun.target.position.copy(at);
    sun.position.copy(at).addScaledVector(direction, size * 2 + 450);
    sun.shadow.normalBias = Math.min(1.2, (size * 2 / sun.shadow.mapSize.x) * 1.6);
    root.updateMatrixWorld(true);
    renderer.shadowMap.needsUpdate = true;
  };

  let clock = 0;
  const limit = small ? NEAR_LIMIT.small : NEAR_LIMIT.large;
  async function detail(i: number) {
    pending.add(i);
    try {
      const pack = await readPack(folder + header.near![nodes[i].id], abort.signal);
      if (abort.signal.aborted) return;
      const group = new THREE.Group();
      place(pack, () => group);
      group.traverse((object) => { object.userData.node = i; });
      settle(group, i);
      group.updateMatrixWorld(true);
      near.set(i, group);
      far[i].visible = false;
      renderer.shadowMap.needsUpdate = true;
      for (const [old] of [...near.keys()].map((key) => [key, used.get(key)!] as const).sort((a, b) => a[1] - b[1]).slice(0, Math.max(0, near.size - limit))) release(old);
      invalidate();
    } catch (error) {
      // The distant version stays on screen; the next view change retries.
      if (!(error instanceof DOMException && error.name === 'AbortError')) used.delete(i);
    } finally { pending.delete(i); }
  }
  function release(i: number) {
    const group = near.get(i);
    if (!group) return;
    world.remove(group);
    group.traverse((object) => { if (object instanceof THREE.Mesh) object.geometry.dispose(); if (object instanceof THREE.InstancedMesh) object.dispose(); });
    near.delete(i);
    far[i].visible = true;
  }

  const relief = header.relief!, cell = (2 * radius) / (relief.n - 1);
  const heightAt = (x: number, z: number) => {
    const u = THREE.MathUtils.clamp((x + radius) / cell, 0, relief.n - 1.001), v = THREE.MathUtils.clamp((radius - z) / cell, 0, relief.n - 1.001), i = u | 0, j = v | 0, at = (p: number, q: number) => relief.z[p * relief.n + q] / 10;
    return (at(i, j) * (1 - u + i) + at(i + 1, j) * (u - i)) * (1 - v + j) + (at(i, j + 1) * (1 - u + i) + at(i + 1, j + 1) * (u - i)) * (v - j);
  };
  const centres = nodes.map((node) => toView(node.c).add(new THREE.Vector3(0, node.h / 2, 0)));
  const parts = nodes.map((node, i) => node.parts.map(([term, x, y, z, u, v, w]): DioramaPart => {
    const p = new THREE.Vector3(x, y, z).applyMatrix4(frames[i]), d = new THREE.Vector3(u, v, w).transformDirection(frames[i]);
    return { term, at: new THREE.Vector3(p.x, p.z, -p.y), out: new THREE.Vector3(d.x, d.z, -d.y) };
  }));
  const v = header.view ?? [-0.32 * radius, -0.95 * radius, 0.42 * radius, 0, 0, 0];
  const frustum = new THREE.Frustum(), sphere = new THREE.Sphere();

  return {
    root, nodes, parts, heightAt,
    detailed: (i) => near.has(i),
    view: { eye: toView([v[0], v[1], v[2]]), target: toView([v[3], v[4], v[5]]) }, radius, backdrop: surface.dome,
    update(camera, target) {
      const distance = camera.position.distanceTo(target);
      splitTrees(camera.position);
      shade(target, THREE.MathUtils.clamp(distance * 0.95, 55, radius * 1.15));
      frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
      const scale = 1 / Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
      const wanted = nodes.map((node, i) => {
        const range = Math.max(1, camera.position.distanceTo(centres[i]) - node.r * 0.5);
        sphere.set(centres[i], node.r);
        return { i, share: frustum.intersectsSphere(sphere) ? (node.r / range) * scale : 0 };
      }).filter((item) => item.share > 0.3).sort((a, b) => b.share - a.share).slice(0, limit);
      clock++;
      for (const { i } of wanted) {
        used.set(i, clock);
        if (!near.has(i) && !pending.has(i) && header.near?.[nodes[i].id]) void detail(i);
      }
    },
    setTime(season, hour) {
      const light = daylight(hour), u = surface.uniforms;
      direction = light.direction;
      sun.color.copy(light.sun);
      u.uSky.value.copy(light.sky); u.uGnd.value.copy(light.ground); u.uHaze.value.copy(light.haze);
      u.uEV.value = light.exposure; u.uNight.value = light.night; u.uSeason.value = season;
      if (span) shade(centre.clone(), span, true);
    },
    dispose() {
      abort.abort();
      root.traverse((object) => { if (object instanceof THREE.Mesh && object !== surface.dome) object.geometry.dispose(); if (object instanceof THREE.InstancedMesh) object.dispose(); });
      alphaDepth.dispose(); leafDepth.dispose(); sun.shadow.dispose(); surface.dispose();
    },
  };
}
