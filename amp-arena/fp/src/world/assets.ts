// 에셋 불러오기. 경로는 전부 public/assets 아래다 (tools/fetch-assets.mjs · tools/character 가 채운다).
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const BASE = `${import.meta.env.BASE_URL}assets/`;
const gltfLoader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const hdrLoader = new HDRLoader();
const textureLoader = new THREE.TextureLoader();
// 파일 이름이 늘 같아서, 내용이 바뀐 판에서는 주소에 판 번호를 붙여 옛 파일이 남지 않게 한다 (tools/release.mjs)
const VERSION = import.meta.env.VITE_ASSET_VERSION as string | undefined;
if (VERSION) THREE.DefaultLoadingManager.setURLModifier((url) => (url.startsWith(BASE) ? `${url}?v=${VERSION}` : url));

/** 받는 동안 0~100 을 알린다. 받을 것이 도중에 늘어도 줄어들지 않는다. */
export function onLoading(show: (percent: number) => void): void {
  let best = 0;
  THREE.DefaultLoadingManager.onProgress = (_url, loaded, total) => { const now = Math.floor((loaded / total) * 100); if (now > best) show(best = now); };
}

let maxAnisotropy = 1;
export function setMaxAnisotropy(value: number): void { maxAnisotropy = value; }

const MAP_KEYS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap'] as const;

/** 비스듬히 보는 바닥·벽이 흐려지지 않게 이방성 필터를 올린다. */
function sharpen(material: THREE.MeshStandardMaterial): void {
  for (const key of MAP_KEYS) {
    const map = material[key];
    if (map) { map.anisotropy = maxAnisotropy; map.needsUpdate = true; }
  }
}

export function loadGltf(path: string): Promise<GLTF> { return gltfLoader.loadAsync(BASE + path); }

/** Poly Haven 소품 모델 하나. 그림자를 주고받게 켜서 돌려준다. */
export async function loadProp(id: string): Promise<THREE.Group> {
  const { scene } = await loadGltf(`ph/${id}/${id}.gltf`);
  scene.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    sharpen(mesh.material as THREE.MeshStandardMaterial);
  });
  return scene;
}

/** Poly Haven 재질 하나. 타일링은 형상의 UV 가 미터 단위로 갖고 있으므로 텍스처는 그대로 반복만 한다. */
export async function loadSurface(id: string): Promise<THREE.MeshStandardMaterial> {
  const { scene } = await loadGltf(`ph/${id}/${id}.gltf`);
  let found: THREE.MeshStandardMaterial | null = null;
  scene.traverse((o) => { const mesh = o as THREE.Mesh; if (mesh.isMesh && !found) found = mesh.material as THREE.MeshStandardMaterial; });
  if (!found) throw new Error(`재질 없음: ${id}`);
  const material = found as THREE.MeshStandardMaterial;
  for (const key of MAP_KEYS) {
    const map = material[key];
    if (map) { map.wrapS = THREE.RepeatWrapping; map.wrapT = THREE.RepeatWrapping; }
  }
  sharpen(material);
  return material;
}

/** 색 텍스처 한 장 (glTF 텍스처와 같은 방향으로 맞춘다). */
export async function loadColorMap(path: string): Promise<THREE.Texture> {
  const texture = await textureLoader.loadAsync(BASE + path);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.flipY = false;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.anisotropy = maxAnisotropy;
  return texture;
}

/** 하늘 사진 한 장(8비트)과 빛을 내는 작은 HDR. 사진은 밝기를 나눠 담았으므로 그릴 때 그만큼 곱한다. */
export async function loadSky(id: string): Promise<{ photo: THREE.Texture; light: THREE.DataTexture }> {
  const [photo, light] = await Promise.all([textureLoader.loadAsync(`${BASE}ph/${id}/${id}_4k.webp`), hdrLoader.loadAsync(`${BASE}ph/${id}/${id}_light.hdr`)]);
  photo.colorSpace = THREE.SRGBColorSpace;
  for (const texture of [photo, light]) texture.mapping = THREE.EquirectangularReflectionMapping;
  return { photo, light };
}
