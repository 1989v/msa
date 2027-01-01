import * as THREE from 'three';
import { readPack, type Pack, type PackNode } from './container';
import { drawBuildings, drawWalls } from './drawn';
import { packObject, packPlaces } from './geometry';
import { createSurface, type SurfaceTextures, type SurfaceUniforms } from './material';
import { daylight } from './daylight';
import { createFoliage, isPictured, type TreePictures } from './foliage';
import { gatherHomes } from './homes';
import { gatherWaters, type Water } from './mirror';
import { KIND } from './palette';

export interface DioramaUrls { base: string; kit: { layers: string; court: string; slab: string; sky: string }; trees: TreePictures }
export interface DioramaPart { term: string; at: THREE.Vector3; out: THREE.Vector3 }
export interface Diorama {
  root: THREE.Group;
  nodes: PackNode[];
  /** Named members of building `i`, in view coordinates. */
  parts: DioramaPart[][];
  heightAt(x: number, z: number): number;
  /** Height of what one stands on: the ground, or the floor of a place cut into it. */
  floorAt(x: number, z: number): number;
  /** Requests detailed versions of the buildings nearest the view and keeps the light map around the view. */
  update(camera: THREE.PerspectiveCamera, target: THREE.Vector3): void;
  setTime(season: number, hour: number): void;
  /** Sets the light for one exposure of a resting view: the sun within its disc, the sky from one direction. -1 restores the moving view. */
  expose(k: number): void;
  uniforms: SurfaceUniforms;
  /** Still water, for reflections. */
  waters: Water[];
  /** Whether any building has glass that shows its surroundings. */
  glass: boolean;
  detailed(i: number): boolean;
  view: { eye: THREE.Vector3; target: THREE.Vector3 };
  radius: number;
  /** Hides what must not count when the depth of the scene is read back. */
  backdrop: THREE.Object3D;
  /** The trees, drawn by a material of their own; `measure` makes them write packed depth. */
  trees: { group: THREE.Object3D; measure(on: boolean): void };
  dispose(): void;
}
/** Detailed buildings kept in memory at once. */
const CLOSE_TREES = 160, CLOSE_RANGE = 85;
/** Half-width of the sun seen through thin haze, in radians. */
const SUN_DISC = 0.008;
/** Layer that holds only the trees. */
export const TREES = 1;
export const NEAR_LIMIT = { small: { hall: 4, range: 2, home: 5 }, large: { hall: 14, range: 8, home: 22 } };
export const toView = (p: readonly [number, number, number]) => new THREE.Vector3(p[0], p[2], -p[1]);

const image = async (url: string, signal?: AbortSignal) => {
  const response = await fetch(url, { signal });
  if (!response.ok) throw new Error(`Diorama image unavailable: ${response.status}`, { cause: response.status });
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

/** Bamboo leaves let about half of the light through: their shade is cut into blades and thinned by a pattern that changes with every exposure. */
const bambooDepthMaterial = (leaves: number[], shot: THREE.IUniform<number>) => {
  const material = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide });
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uShot = shot;
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aU; attribute vec4 aP; varying vec3 vLeaf;').replace('#include <begin_vertex>', `#include <begin_vertex>\nfloat leafId=mod(floor(aP.w*65535.+.5),2048.); vLeaf=vec3(aU/256.,min(1.,${leaves.map((leaf) => `step(abs(leafId-(${leaf}.)),.5)`).join('+')}));`);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vLeaf; uniform float uShot;').replace('#include <map_fragment>', '#include <map_fragment>\nif(vLeaf.z>.5){ float e=abs(vLeaf.y-.5), n=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))+uShot*.61803399); if(abs(fract(vLeaf.x*3.4-e*3.)-.5)>.30-.34*e||n<.5) discard; }');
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
  surface.uniforms.uSea.value = header.sea ? 1 : 0;
  surface.uniforms.uTown.value = header.town ? 1 : 0;
  surface.uniforms.uMeadow.value = header.meadow ? 1 : 0;
  surface.uniforms.uMown.value = header.mown ? 1 : 0;
  surface.uniforms.uPine.value.set(...(Array.isArray(header.pinetone) ? header.pinetone : Array<number>(3).fill(header.pinetone ?? 1)));
  surface.uniforms.uTurf.value = header.turf ?? 1;
  surface.uniforms.uFall.value = header.autumn ?? 1;
  surface.uniforms.uSilt.value = header.silt ?? 0;
  surface.uniforms.uPond.value.fromArray(header.pondtone ?? [1, 1, 1]);
  surface.uniforms.uDeep.value = header.deep ? header.deep.z : -1e9;
  header.deep?.shoals.forEach((shoal, i) => (surface.uniforms.uShoal.value as THREE.Vector4[])[i]?.set(...shoal));
  Object.values(textures).forEach((bitmap: ImageBitmap) => bitmap.close());

  const root = new THREE.Group(), world = new THREE.Group();
  world.rotation.x = -Math.PI / 2;
  root.add(world, surface.dome);
  const alphaDepth = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide });
  const leafDepth = leafDepthMaterial(), bambooDepth = bambooDepthMaterial(['bambooleaf', 'bamboosun', 'bambooshade'].map((name) => header.mats!.indexOf(name)), surface.uniforms.uShot);
  const far = nodes.map(() => new THREE.Group()), near = new Map<number, THREE.Group>(), used = new Map<number, number>(), pending = new Set<number>(), abort = new AbortController();
  const pictured = new Map<string, Float32Array[]>();
  /** What stands outdoors only on summer days, such as the parasols of a bathing beach: its names start with `summer`. */
  const seasonal: THREE.Object3D[] = []; let summer = false;
  const woods: Record<string, { light?: THREE.InstancedMesh; close?: THREE.InstancedMesh; all?: Float32Array }> = {};
  const place = (pack: Pack, group: (node?: number) => THREE.Object3D) => {
    for (const mesh of pack.header.meshes) {
      if (/^tree/.test(mesh.name) && isPictured(mesh.name.slice(0, 5))) {
        if (mesh.name.endsWith('h')) continue;
        const kind = mesh.name.slice(0, 5);
        pictured.set(kind, [...(pictured.get(kind) ?? []), packPlaces(pack, mesh)]);
        continue;
      }
      const object = packObject(pack, mesh, surface.material);
      const backdrop = mesh.name === 'mount' || mesh.name === 'ground';
      object.castShadow = !backdrop && !/^(leaf|falls|clear)/.test(mesh.name);
      object.receiveShadow = mesh.name !== 'mount';
      object.customDepthMaterial = /^(birch|willow|plum)/.test(mesh.name) ? leafDepth : /^bamb/.test(mesh.name) ? bambooDepth : alphaDepth;
      object.userData.ground = mesh.name === 'ground';
      object.name = mesh.name;
      // The land is drawn last: whatever stands in front of it keeps it from being shaded.
      if (backdrop || mesh.name === 'beds') object.renderOrder = 1;
      object.userData.node = mesh.node;
      if (mesh.name.startsWith('summer')) { object.visible = summer; seasonal.push(object); }
      if (object instanceof THREE.InstancedMesh && /^tree/.test(mesh.name)) {
        const kind = mesh.name.slice(0, 5), pair = (woods[kind] ??= {});
        if (mesh.name.endsWith('h')) pair.close = object; else pair.light = object;
      }
      group(mesh.node).add(object);
    }
  };
  place(base, (node) => (node === undefined ? world : far[node]));
  // Village houses come after the named buildings in every list of this function; they are drawn in one piece until the view is near.
  const homes = gatherHomes(base, world), sites = [...nodes, ...homes];
  const frames = sites.map((node) => new THREE.Matrix4().makeRotationZ(node.a).setPosition(...node.c));
  const distant = (i: number, on: boolean) => { if (i < nodes.length) far[i].visible = on; else homes[i - nodes.length].show(on); };
  const settle = (group: THREE.Group, i: number) => { group.userData.node = i; group.matrixAutoUpdate = false; group.matrix.copy(frames[i]); world.add(group); };
  far.forEach(settle);
  for (const [name, geometry] of [['city', header.city && drawBuildings(base.rows('city'), header.mats!)], ['walls', header.walls && drawWalls(base.rows('walls'), header.mats!)]] as const) {
    if (!geometry) continue;
    const object = new THREE.Mesh(geometry, surface.material);
    Object.assign(object, { name, castShadow: true, receiveShadow: true, customDepthMaterial: alphaDepth });
    world.add(object);
  }
  const foliage = createFoliage([...pictured].map(([name, lists]) => {
    const matrices = new Float32Array(lists.reduce((n, list) => n + list.length, 0));
    lists.reduce((at, list) => (matrices.set(list, at), at + list.length), 0);
    return { name, matrices };
  }), urls.trees, surface.uniforms, small, (url) => image(url, signal), () => { renderer.shadowMap.needsUpdate = true; invalidate(); });
  const forest = new THREE.Group();
  if (foliage.meshes.length) forest.add(...foliage.meshes);
  foliage.meshes.forEach((mesh) => mesh.layers.enable(TREES));
  world.add(forest);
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
      for (let i = 0; i < all.length / 16; i++) {
        if (small && i % 5 > 2) continue;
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
  // The sky as a light of its own, used only while a resting view is refined.
  const vault = new THREE.DirectionalLight(0xffffff, 1);
  vault.castShadow = true;
  vault.visible = false;
  vault.shadow.mapSize.setScalar(small ? 1024 : 2048);
  vault.shadow.bias = -0.0006;
  vault.shadow.radius = 2;
  root.add(vault, vault.target);
  Object.assign(renderer.shadowMap, { enabled: true, type: THREE.PCFShadowMap, autoUpdate: false, needsUpdate: true });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;

  let direction = new THREE.Vector3(0, 1, 0);
  const centre = new THREE.Vector3(1e9, 0, 0);
  let span = 0;
  const aim = (light: THREE.DirectionalLight, toward: THREE.Vector3, size: number, at: THREE.Vector3) => {
    const camera = light.shadow.camera;
    Object.assign(camera, { left: -size, right: size, top: size, bottom: -size, near: 1, far: size * 4 + 900 });
    camera.updateProjectionMatrix();
    light.target.position.copy(at);
    light.position.copy(at).addScaledVector(toward, size * 2 + 450);
    light.shadow.normalBias = Math.min(1.2, (size * 2 / light.shadow.mapSize.x) * 1.6);
    light.updateMatrixWorld(true);
    light.target.updateMatrixWorld(true);
  };
  const shade = (at: THREE.Vector3, size: number, force = false) => {
    if (!force && Math.abs(Math.log(size / span)) < 0.3 && at.distanceTo(centre) < span * 0.3) return;
    centre.copy(at); span = size;
    aim(sun, direction, size, at);
    renderer.shadowMap.needsUpdate = true;
  };

  let clock = 0;
  const limit = small ? NEAR_LIMIT.small : NEAR_LIMIT.large, kind = (i: number): 'hall' | 'range' | 'home' => (i >= nodes.length ? 'home' : nodes[i].e ? 'range' : 'hall');
  async function detail(i: number) {
    pending.add(i);
    try {
      const pack = await readPack(folder + header.near![sites[i].id], abort.signal);
      if (abort.signal.aborted) return;
      const group = new THREE.Group();
      place(pack, () => group);
      group.traverse((object) => { object.userData.node = i; });
      settle(group, i);
      group.updateMatrixWorld(true);
      near.set(i, group);
      distant(i, false);
      renderer.shadowMap.needsUpdate = true;
      const same = [...near.keys()].filter((key) => kind(key) === kind(i)).sort((a, b) => used.get(a)! - used.get(b)!);
      for (const old of same.slice(0, Math.max(0, same.length - limit[kind(i)]))) release(old);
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
    distant(i, true);
  }

  const relief = header.relief!, cell = (2 * radius) / (relief.n - 1);
  const heightAt = (x: number, z: number) => {
    const u = THREE.MathUtils.clamp((x + radius) / cell, 0, relief.n - 1.001), v = THREE.MathUtils.clamp((radius - z) / cell, 0, relief.n - 1.001), i = u | 0, j = v | 0, at = (p: number, q: number) => relief.z[p * relief.n + q] / 10;
    return (at(i, j) * (1 - u + i) + at(i + 1, j) * (u - i)) * (1 - v + j) + (at(i, j + 1) * (1 - u + i) + at(i + 1, j + 1) * (u - i)) * (v - j);
  };
  const inside = (outline: number[], x: number, y: number) => {
    let odd = false;
    for (let i = 1, j = outline.length - 2; i < outline.length; j = i, i += 2) if (outline[i + 1] > y !== outline[j + 1] > y && x < ((outline[j] - outline[i]) * (y - outline[i + 1])) / (outline[j + 1] - outline[i + 1]) + outline[i]) odd = !odd;
    return odd;
  };
  const floorAt = (x: number, z: number) => header.sunk?.find((floor) => inside(floor, x, -z))?.[0] ?? heightAt(x, z);
  const centres = sites.map((node) => toView(node.c).add(new THREE.Vector3(0, node.h / 2, 0)));
  const parts = nodes.map((node, i) => node.parts.map(([term, x, y, z, u, v, w]): DioramaPart => {
    const p = new THREE.Vector3(x, y, z).applyMatrix4(frames[i]), d = new THREE.Vector3(u, v, w).transformDirection(frames[i]);
    return { term, at: new THREE.Vector3(p.x, p.z, -p.y), out: new THREE.Vector3(d.x, d.z, -d.y) };
  }));
  /** Distance from a point to the box round a range. */
  const reach = (i: number, from: THREE.Vector3) => {
    const { c, a, e, h } = nodes[i], x = from.x - c[0], y = -from.z - c[1], u = Math.abs(x * Math.cos(a) + y * Math.sin(a)), w = Math.abs(y * Math.cos(a) - x * Math.sin(a));
    return Math.hypot(Math.max(0, u - e![0]), Math.max(0, w - e![1]), Math.max(0, from.y - c[2] - h));
  };
  /** Ponds cut into the ground are meshes of their own; other water is painted on the ground. */
  /** Wet ground on a bank slopes. Only level ground carries a reflection. */
  const lies = (x: number, z: number, reach: number) => [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, b]) => Math.abs(heightAt(x + a * reach, z + b * reach) - heightAt(x, z)) < 0.2);
  const wetPoints = () => {
    const points: Water['spots'] = [], steps = 72, side = (2 * radius) / steps;
    world.getObjectsByProperty('name', 'pond').forEach((object) => {
      const { geometry, matrixWorld } = object as THREE.Mesh, at = geometry.getAttribute('position'), index = geometry.getIndex(), corner = (i: number) => new THREE.Vector3().fromBufferAttribute(at, index ? index.getX(i) : i).applyMatrix4(matrixWorld);
      for (let i = 0; i < (index?.count ?? at.count); i += 3) { const [a, b, c] = [corner(i), corner(i + 1), corner(i + 2)], area = b.clone().sub(a).cross(c.clone().sub(a)).length() / 2; points.push({ at: a.add(b).add(c).divideScalar(3), area }); }
    });
    for (let i = 0; i < steps * steps; i++) { const u = ((i % steps) + 0.5) / steps, v = (Math.floor(i / steps) + 0.5) / steps, x = u * 2 * radius - radius, z = v * 2 * radius - radius; if (surface.wet(u, v) && lies(x, z, side / 2)) points.push({ at: new THREE.Vector3(x, heightAt(x, z), z), area: side * side }); }
    return points;
  };
  const v = header.view ?? [-0.32 * radius, -0.95 * radius, 0.42 * radius, 0, 0, 0];
  const frustum = new THREE.Frustum(), sphere = new THREE.Sphere();

  return {
    root, nodes, parts, heightAt, floorAt,
    // A structure without a close-up file is already complete in the first one.
    detailed: (i) => near.has(i) || !header.near?.[nodes[i].id],
    view: { eye: toView([v[0], v[1], v[2]]), target: toView([v[3], v[4], v[5]]) }, radius, backdrop: surface.dome, trees: { group: forest, measure: foliage.measure },
    update(camera, target) {
      const distance = camera.position.distanceTo(target);
      splitTrees(camera.position);
      shade(target, THREE.MathUtils.clamp(distance * 0.95, 55, radius * 1.15));
      frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
      const scale = 1 / Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
      const shares = sites.map((node, i) => {
        sphere.set(centres[i], node.r);
        if (!frustum.intersectsSphere(sphere)) return { i, share: 0 };
        // A long range counts by its height and by the distance to its nearest part.
        if ('e' in node && node.e) return { i, share: ((node.h * 0.8) / Math.max(1, reach(i, camera.position))) * scale };
        return { i, share: (node.r / Math.max(1, camera.position.distanceTo(centres[i]) - node.r * 0.5)) * scale };
      }).filter((item) => item.share > 0.3).sort((a, b) => b.share - a.share);
      const wanted = (['hall', 'range', 'home'] as const).flatMap((group) => shares.filter(({ i }) => kind(i) === group).slice(0, limit[group]));
      clock++;
      for (const { i } of wanted) {
        used.set(i, clock);
        if (!near.has(i) && !pending.has(i) && header.near?.[sites[i].id]) void detail(i);
      }
    },
    uniforms: surface.uniforms, waters: gatherWaters(wetPoints()), glass: header.mats!.some((name) => KIND[name] === 26),
    expose(k) {
      vault.visible = k >= 0;
      surface.uniforms.uRef.value = k >= 0 ? 1 : 0;
      surface.uniforms.uShot.value = Math.max(k, -1) + 1;
      foliage.expose(k);
      if (k < 0) { aim(sun, direction, span, centre); renderer.shadowMap.needsUpdate = true; return; }
      const a = k * 2.399963, r = Math.sqrt((k * 0.618034 + 0.5) % 1), east = new THREE.Vector3(0, 1, 0).cross(direction).normalize(), up = direction.clone().cross(east);
      aim(sun, direction.clone().addScaledVector(east, Math.cos(a) * r * SUN_DISC).addScaledVector(up, Math.sin(a) * r * SUN_DISC).normalize(), span, centre);
      const height = 0.04 + 0.96 * ((k * 0.754878 + 0.31) % 1), turn = k * 0.569840 * Math.PI * 2, flat = Math.sqrt(1 - height * height);
      aim(vault, new THREE.Vector3(Math.cos(turn) * flat, height, Math.sin(turn) * flat), span, centre);
      vault.color.copy(surface.uniforms.uSky.value).multiplyScalar(2 * Math.PI);
      renderer.shadowMap.needsUpdate = true;
    },
    setTime(season, hour) {
      const light = daylight(hour), u = surface.uniforms;
      direction = light.direction;
      sun.color.copy(light.sun);
      u.uSky.value.copy(light.sky); u.uGnd.value.copy(light.ground); u.uHaze.value.copy(light.haze);
      u.uEV.value = light.exposure; u.uNight.value = light.night; u.uSeason.value = season;
      foliage.setSeason(season);
      summer = season === 1 && light.night < .5;
      seasonal.forEach((object) => { object.visible = summer; });
      if (span) shade(centre.clone(), span, true);
    },
    dispose() {
      abort.abort();
      root.traverse((object) => { if (object instanceof THREE.Mesh && object !== surface.dome) object.geometry.dispose(); if (object instanceof THREE.InstancedMesh) object.dispose(); });
      alphaDepth.dispose(); leafDepth.dispose(); bambooDepth.dispose(); sun.shadow.dispose(); vault.shadow.dispose(); foliage.dispose(); surface.dispose();
    },
  };
}
