// 맵의 보이는 형상을 짓는 데 쓰는 도우미. 충돌 상자에 재질을 입히고, 소품을 바닥 기준으로 놓는다.
import * as THREE from 'three/webgpu';
import type { Box } from '@amp/shared';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { loadColorMap } from './assets.ts';

/** 한 면이 실제 크기(m) ÷ tile 만큼 텍스처를 반복하도록 UV 를 잡은 상자. */
export function tiledBox(w: number, h: number, d: number, tile: number): THREE.BoxGeometry {
  const geometry = new THREE.BoxGeometry(w, h, d);
  const uv = geometry.attributes.uv!;
  const faces: [number, number][] = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) {
    for (let i = 0; i < 4; i++) {
      const k = f * 4 + i;
      uv.setXY(k, (uv.getX(k) * faces[f]![0]) / tile, (uv.getY(k) * faces[f]![1]) / tile);
    }
  }
  return geometry;
}

export type Skin = THREE.Material | THREE.Material[];

export function solid(w: number, h: number, d: number, material: Skin, tile: number): THREE.Mesh {
  const mesh = new THREE.Mesh(tiledBox(w, h, d, tile), material);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

export function boxMesh(b: Box, material: Skin, tile: number): THREE.Mesh {
  const mesh = solid(b.maxX - b.minX, b.maxY - b.minY, b.maxZ - b.minZ, material, tile);
  mesh.position.set((b.minX + b.maxX) / 2, (b.minY + b.maxY) / 2, (b.minZ + b.maxZ) / 2);
  return mesh;
}

/**
 * 방의 벽·지붕과 계단. 뒤에서 보는 시점에서 내 몸을 가리면 비치게 해야 해서 재질을 따로 갖는다.
 * 비침은 알파를 점으로 흩어 낸다(alphaHash). 처음부터 켜 두는 까닭은 도중에 켜면 셰이더를 새로 만들어 그 프레임이 끊기기 때문이다.
 */
export function coverMesh(b: Box, material: THREE.Material, tile: number): THREE.Mesh {
  const own = material.clone();
  own.alphaHash = true;
  const mesh = boxMesh(b, own, tile);
  mesh.userData.cover = b;
  return mesh;
}
/** 벽에 붙은 소품. 그 방의 벽이 비치면 같이 숨긴다. */
export function onWall<T extends THREE.Object3D>(prop: T, room: number): T { prop.userData.onWall = room; return prop; }

/** 소품을 바닥 중심이 원점에 오도록 감싼다 — 모델마다 원점 위치가 달라서. */
export function grounded(prop: THREE.Object3D): THREE.Group {
  prop.position.set(0, 0, 0);
  prop.updateWorldMatrix(false, true);
  const box = new THREE.Box3().setFromObject(prop);
  const center = box.getCenter(new THREE.Vector3());
  prop.position.set(-center.x, -box.min.y, -center.z);
  const holder = new THREE.Group();
  holder.add(prop);
  return holder;
}

export function placed(prop: THREE.Object3D, x: number, y: number, z: number, turnDeg = 0, scale = 1): THREE.Group {
  const holder = grounded(prop);
  holder.position.set(x, y, z);
  holder.rotation.y = THREE.MathUtils.degToRad(turnDeg);
  holder.scale.setScalar(scale);
  return holder;
}

/** 1m 나무 상자: 판자 몸통에 모서리 각목 12개. 한 덩어리 메시로 합친다 — 상자마다 그리기 한 번이면 된다. */
export function buildCrate(planks: THREE.Material): THREE.Mesh {
  const parts: THREE.BufferGeometry[] = [];
  const add = (w: number, h: number, d: number, x: number, y: number, z: number) => parts.push(tiledBox(w, h, d, 0.9).translate(x, y + 0.5, z));
  add(0.92, 0.92, 0.92, 0, 0, 0);
  const beam = 0.085, half = 0.5 - beam / 2;
  for (const a of [-half, half]) {
    for (const b of [-half, half]) {
      add(1, beam, beam, 0, a, b);
      add(beam, 1, beam, a, 0, b);
      add(beam, beam, 1, a, b, 0);
    }
  }
  const crate = new THREE.Mesh(mergeGeometries(parts), planks);
  crate.castShadow = true;
  crate.receiveShadow = true;
  return crate;
}

/** 실외기의 팬 그릴은 변환된 glTF 에서 색 대신 투명도 그림이 들어가 있다. 색을 다시 넣고 투명도는 잘라 내기로 쓴다. */
export async function fixAirconGrille(unit: THREE.Object3D): Promise<void> {
  const diffuse = await loadColorMap('ph/exterior_aircon_unit/textures/exterior_aircon_unit_rusted_02_diff_2k.webp');
  unit.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const material = mesh.material as THREE.MeshStandardMaterial;
    if (!material.name.endsWith('rusted_02')) return;
    material.alphaMap = material.map;
    material.map = diffuse;
    material.transparent = false;
    material.alphaTest = 0.5;
    material.depthWrite = true;
    material.needsUpdate = true;
  });
}

export function pick(scene: THREE.Object3D, name: string): THREE.Object3D {
  const found = scene.getObjectByName(name);
  if (!found) throw new Error(`소품 부품 없음: ${name}`);
  return found.clone();
}
