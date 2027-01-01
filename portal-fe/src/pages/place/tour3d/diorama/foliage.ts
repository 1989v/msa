import * as THREE from 'three';
import trees from './trees.json';
import { SURFACE_GLSL } from './surface.glsl';
import { FOLIAGE_GLSL } from './foliage.glsl';
import type { SurfaceUniforms } from './material';

/** Address of a tree picture: `zelkova`, `zelkova-s` (for phones), `zelkova-n` (shape), `zelkova-bare` (winter). */
export type TreePictures = (name: string) => string;
/** Tree models of the packs, with the height each was built to. */
const SPECIES: Record<string, { name: keyof typeof trees; height: number; kind: number; evergreen?: boolean }> = {
  tree0: { name: 'zelkova', height: 9.5, kind: 0 }, tree1: { name: 'pagoda', height: 11, kind: 1 }, tree2: { name: 'plum', height: 6.8, kind: 2 }, tree3: { name: 'pine', height: 12, kind: 3, evergreen: true },
  tree5: { name: 'zelkova', height: 9.5, kind: 4, evergreen: true },
};
export const isPictured = (name: string) => name in SPECIES;
const WINTER = 3;

/** three's light loop: shade is looked up where the picture says the leaf is, and some light passes through the leaves. */
const LIGHTS = THREE.ShaderChunk.lights_fragment_begin
  .replace('vDirectionalShadowCoord[ i ]', '( directionalShadowMatrix[ i ] * vec4( tShade( directLight.direction ), 1. ) )')
  .replace(/(NUM_DIR_LIGHTS;[\s\S]*?RE_Direct\([^;]*;)/, `$1 ${FOLIAGE_GLSL.through}`);

export interface Foliage { meshes: THREE.InstancedMesh[]; setSeason(season: number): void; expose(k: number): void; /** Swaps to a material that writes packed depth, for the read-back. */ measure(on: boolean): void; dispose(): void }

/** Takes over the positions of the pack's own tree meshes. */
export function createFoliage(sources: { name: string; matrices: Float32Array }[], pictures: TreePictures, surface: SurfaceUniforms, small: boolean, load: (url: string) => Promise<ImageBitmap>, ready: () => void): Foliage {
  const quad = new THREE.PlaneGeometry(2, 2), shot = { value: 0 }, textures = new Map<string, Promise<THREE.Texture>>(), blank = new THREE.DataTexture(new Uint8Array(4), 1, 1);
  blank.needsUpdate = true;
  let disposed = false, season = -1;
  const picture = (name: string) => {
    let texture = textures.get(name);
    if (!texture) textures.set(name, (texture = load(pictures(name)).then((bitmap) => {
      const made = new THREE.Texture(bitmap);
      Object.assign(made, { flipY: false, premultiplyAlpha: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 1, colorSpace: name.endsWith('-n') ? THREE.NoColorSpace : THREE.SRGBColorSpace, needsUpdate: true });
      return made;
    })));
    return texture;
  };
  const items = sources.map(({ name, matrices }) => {
    const species = SPECIES[name], size = trees[species.name];
    const own = { uTree: { value: new THREE.Vector3(size.r, size.half * 1.01, species.height) }, uKind: { value: species.kind }, uShot: shot, uPicture: { value: blank as THREE.Texture }, uShape: { value: blank as THREE.Texture } };
    const shape = (shader: THREE.WebGLProgramParametersWithUniforms, body: string) => {
      Object.assign(shader.uniforms, own);
      shader.vertexShader = shader.vertexShader.replace('#include <common>', `#include <common>\n${FOLIAGE_GLSL.vertexHead}`).replace('#include <begin_vertex>', FOLIAGE_GLSL.vertexBody);
      shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `#include <common>\n${FOLIAGE_GLSL.fragmentHead}`).replace('#include <map_fragment>', body);
    };
    const material = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, metalness: 0, roughness: 0.9 });
    material.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, surface);
      shape(shader, FOLIAGE_GLSL.colour);
      shader.fragmentShader = shader.fragmentShader
        .replace(FOLIAGE_GLSL.fragmentHead, `uniform float uEV,uSeason,uFall,uNight,uRef,uCut,uKind; uniform sampler2D uSkyMap; uniform vec3 uSky,uGnd,uHaze,uPine; vec3 vP,gN;\n${SURFACE_GLSL.grade}\n${SURFACE_GLSL.tint}\n${SURFACE_GLSL.season}\n${FOLIAGE_GLSL.fragmentHead}`)
        .replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gN,0.)).xyz);')
        .replace('#include <shadowmap_pars_fragment>', `#include <shadowmap_pars_fragment>
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
vec3 tShade(vec3 toward){ return (vTo*vec4(tPoint,1.)).xyz+(vec4(toward,0.)*viewMatrix).xyz*.35; }
#endif`)
        .replace('#include <lights_fragment_begin>', `${LIGHTS}\n${FOLIAGE_GLSL.light}`)
        .replace('#include <opaque_fragment>', SURFACE_GLSL.output)
        .replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', '');
    };
    const depths = [THREE.BasicDepthPacking, THREE.RGBADepthPacking].map((depthPacking) => {
      const depth = new THREE.MeshDepthMaterial({ depthPacking, side: THREE.DoubleSide });
      depth.onBeforeCompile = (shader) => { shape(shader, FOLIAGE_GLSL.depth); shader.fragmentShader = shader.fragmentShader.replace('packDepthToRGBA( fragCoordZ )', 'packDepthToRGBA( gl_FragDepth )'); };
      return depth;
    });
    const count = matrices.length / 16, mesh: THREE.InstancedMesh<THREE.PlaneGeometry, THREE.Material> = new THREE.InstancedMesh(quad, material, count);
    (mesh.instanceMatrix.array as Float32Array).set(matrices);
    Object.assign(mesh, { name, castShadow: true, receiveShadow: true, customDepthMaterial: depths[0], frustumCulled: false, visible: false });
    return { mesh, material, depths, own, species };
  });
  return {
    meshes: items.map((item) => item.mesh),
    setSeason(next) {
      if (next === season) return;
      season = next;
      for (const { mesh, own, species } of items) {
        const name = next === WINTER && !species.evergreen ? `${species.name}-bare` : species.name;
        const colour = small ? `${name}-s` : name;
        void Promise.all([picture(colour), picture(`${name}-n`)]).then(([tint, form]) => {
          if (disposed || season !== next) return;
          own.uPicture.value = tint; own.uShape.value = form; mesh.visible = true;
          ready();
        }, () => { /* The place is shown without trees; the next season change asks again. */ textures.delete(colour); textures.delete(`${name}-n`); });
      }
    },
    expose(k) { shot.value = k < 0 ? 0 : k + 1; },
    measure(on) { for (const { mesh, material, depths } of items) mesh.material = on ? depths[1] : material; },
    dispose() {
      disposed = true;
      items.forEach(({ mesh, material, depths }) => { mesh.dispose(); material.dispose(); depths.forEach((depth) => depth.dispose()); });
      textures.forEach((texture) => void texture.then((made) => made.dispose(), () => undefined));
      quad.dispose(); blank.dispose();
    },
  };
}
