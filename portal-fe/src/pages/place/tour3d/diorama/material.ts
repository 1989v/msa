import * as THREE from 'three';
import { drawWords } from './lettering';
import { COLOUR, KIND, VARIANT, layers } from './palette';
import { SURFACE_GLSL } from './surface.glsl';

/** three's light loop, with the shade between tile rows applied to each light. */
const LIGHTS = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', '$& { vec3 dl=(vec4(directLight.direction,0.)*viewMatrix).xyz; directLight.color*=dRows(vec3(dl.x,-dl.z,dl.y)); }')
  // Only the sun is mirrored. The second light stands for the sky, whose reflection is painted already.
  .replace(/(NUM_DIR_LIGHTS;[\s\S]*?)(RE_Direct\([^;]*;)/, '$1{ vec3 mirrored=reflectedLight.directSpecular; $2 if( UNROLLED_LOOP_INDEX > 0 ) reflectedLight.directSpecular=mirrored; }');

export interface SurfaceTextures { layers: ImageBitmap; court: ImageBitmap; slab: ImageBitmap; sky: ImageBitmap; ground: ImageBitmap }
export type SurfaceUniforms = Record<string, THREE.IUniform>;
const linear = (c: number) => (c / 255 <= 0.04045 ? c / 255 / 12.92 : ((c / 255 + 0.055) / 1.055) ** 2.4);

function pixels(image: ImageBitmap, x: number, y: number, w: number, h: number, outW = w, outH = h): Uint8ClampedArray {
  const canvas = document.createElement('canvas');
  canvas.width = outW; canvas.height = outH;
  const context = canvas.getContext('2d', { willReadFrequently: true })!;
  context.drawImage(image, x, y, w, h, 0, 0, outW, outH);
  return context.getImageData(0, 0, outW, outH).data;
}
const tiled = <T extends THREE.Texture>(texture: T, anisotropy = 8): T => Object.assign(texture, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, magFilter: THREE.LinearFilter, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy, needsUpdate: true });

/** Four octaves-sets of tiling value noise. Generated here so that weathering costs no download. */
function noiseTexture(): THREE.DataTexture {
  const size = 256, data = new Uint8Array(size * size * 4);
  let seed = 7;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  [[4, 8, 16, 32], [8, 16, 32, 64, 128], [64, 128, 256], [16, 32, 64, 128]].forEach((octaves, channel) => {
    const sum = new Float32Array(size * size);
    let gain = 1;
    for (const f of octaves) {
      const lattice = Float32Array.from({ length: f * f }, random);
      for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
        const u = (x * f) / size, v = (y * f) / size, i = u | 0, j = v | 0, sx = (u - i) ** 2 * (3 - 2 * (u - i)), sy = (v - j) ** 2 * (3 - 2 * (v - j));
        const at = (p: number, q: number) => lattice[(q % f) * f + (p % f)];
        sum[y * size + x] += gain * ((at(i, j) * (1 - sx) + at(i + 1, j) * sx) * (1 - sy) + (at(i, j + 1) * (1 - sx) + at(i + 1, j + 1) * sx) * sy);
      }
      gain *= 0.6;
    }
    const mean = sum.reduce((a, b) => a + b, 0) / sum.length, deviation = Math.sqrt(sum.reduce((a, b) => a + (b - mean) ** 2, 0) / sum.length);
    sum.forEach((value, i) => { data[i * 4 + channel] = Math.max(0, Math.min(255, 127.5 + ((value - mean) / deviation) * 42)); });
  });
  return tiled(new THREE.DataTexture(data, size, size), 1);
}

export function createSurface(textures: SurfaceTextures, mats: string[], radius: number, small: boolean) {
  const scale = small ? 0.5 : 1, w = layers.w * scale, h = layers.h * scale;
  const members = new Uint8Array(w * h * 4 * layers.layers);
  for (let i = 0; i < layers.layers; i++) members.set(pixels(textures.layers, 0, i * layers.h, layers.w, layers.h, w, h), i * w * h * 4);
  const memberArray = tiled(new THREE.DataArrayTexture(members, w, h, layers.layers));
  const p = textures.court.width * scale, paving = new Uint8Array(p * p * 8);
  paving.set(pixels(textures.court, 0, 0, textures.court.width, textures.court.height, p, p), 0);
  paving.set(pixels(textures.slab, 0, 0, textures.slab.width, textures.slab.height, p, p), p * p * 4);
  const pavingArray = tiled(new THREE.DataArrayTexture(paving, p, p, 2), 12);
  memberArray.colorSpace = pavingArray.colorSpace = THREE.SRGBColorSpace;
  // Six grey planes: road, planting, water / paving, bare soil, open sky; below them at half size, for the wider region, woodland, built-up land, water.
  const cell = textures.ground.width / 3, half = cell / 2;
  const planes = [0, 1, 2].map((row) => {
    const size = row === 2 ? half : cell, data = new Uint8Array(size * size * 4);
    for (let column = 0; column < 3; column++) {
      const source = pixels(textures.ground, column * size, row * cell, size, size);
      for (let i = 0; i < size * size; i++) data[i * 4 + column] = source[i * 4];
    }
    return { data, size };
  });
  const plan = ({ data, size }: { data: Uint8Array; size: number }) => Object.assign(tiled(new THREE.DataTexture(data, size, size), 4), { wrapS: THREE.ClampToEdgeWrapping, wrapT: THREE.ClampToEdgeWrapping });
  const [groundA, groundB, region] = planes.map(plan), noise = noiseTexture();
  const table = new THREE.DataTexture(new Float32Array(mats.length * 8), mats.length * 2, 1, THREE.RGBAFormat, THREE.FloatType);
  mats.forEach((name, i) => {
    const texture = layers.tex[name], colour = texture ? [1, 1, 1] : (COLOUR[name] ?? [128, 128, 128]).map(linear);
    (table.image.data as Float32Array).set([...colour, KIND[name] ?? 0, texture ? texture.layer : -1, VARIANT[name] ?? 0, 0, 0], i * 8);
  });
  table.needsUpdate = true;
  const { width, height } = textures.sky;
  const sky = new THREE.DataTexture(new Uint8Array(pixels(textures.sky, 0, 0, width, height)), width, height);
  Object.assign(sky, { wrapS: THREE.RepeatWrapping, wrapT: THREE.ClampToEdgeWrapping, magFilter: THREE.LinearFilter, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, needsUpdate: true });
  const ink = drawWords(), words = new THREE.DataTexture(ink.data, ink.width, ink.height, THREE.RedFormat);
  Object.assign(words, { magFilter: THREE.LinearFilter, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: 8, unpackAlignment: 1, needsUpdate: true });
  const uniforms: SurfaceUniforms = {
    uEV: { value: 1.5 }, uTab: { value: table }, uTex: { value: memberArray }, uPav: { value: pavingArray }, uNz: { value: noise }, uWord: { value: words }, uGa: { value: groundA }, uGb: { value: groundB }, uGc: { value: region }, uR: { value: radius }, uSeason: { value: 1 }, uFall: { value: 1 }, uNight: { value: 0 }, uRef: { value: 0 }, uTown: { value: 0 }, uMeadow: { value: 0 }, uMown: { value: 0 }, uPine: { value: new THREE.Vector3(1, 1, 1) }, uTurf: { value: 1 }, uSilt: { value: 0 }, uPond: { value: new THREE.Vector3(1, 1, 1) }, uSea: { value: 0 }, uDeep: { value: -1e9 }, uShoal: { value: Array.from({ length: 4 }, () => new THREE.Vector4()) },
    uCut: { value: -1e9 }, uMir: { value: null }, uAro: { value: null }, uAroAt: { value: new THREE.Vector4() }, uMirM: { value: new THREE.Matrix4() }, uMirL: { value: -1e9 },
    uSky: { value: new THREE.Color() }, uGnd: { value: new THREE.Color() }, uHaze: { value: new THREE.Color() }, uSkyMap: { value: sky }, uShot: { value: 0 },
  };
  const material = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, metalness: 0, roughness: 0.8 });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>\n${SURFACE_GLSL.vertexHead}`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=dOct(aN.xy);')
      .replace('#include <begin_vertex>', SURFACE_GLSL.vertexBody);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${SURFACE_GLSL.fragmentHead}`)
      .replace('#include <map_fragment>', 'gN=normalize(vNw)*(gl_FrontFacing||int(vA.w+.5)==10||int(vA.w+.5)==33||int(vA.w+.5)==36?1.:-1.); diffuseColor.rgb=dColor(gN);')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;')
      .replace('#include <normal_fragment_maps>', SURFACE_GLSL.normal)
      .replace('#include <lights_fragment_begin>', `${LIGHTS}\n${SURFACE_GLSL.light}`)
      .replace('#include <opaque_fragment>', SURFACE_GLSL.output)
      .replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', '');
  };
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms, vertexShader: 'varying vec3 d; void main(){ d=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }', fragmentShader: SURFACE_GLSL.dome }));
  dome.renderOrder = -1; dome.frustumCulled = false;
  return {
    material, uniforms, dome,
    /** Whether the map shows water at a point given as shares of the ground picture, from the west and from the north. */
    wet: (u: number, v: number) => planes[0].data[(Math.min(cell - 1, Math.floor(v * cell)) * cell + Math.min(cell - 1, Math.floor(u * cell))) * 4 + 2] > 136,
    dispose() { [memberArray, pavingArray, groundA, groundB, region, noise, table, sky].forEach((t) => t.dispose()); material.dispose(); dome.geometry.dispose(); (dome.material as THREE.Material).dispose(); },
  };
}
