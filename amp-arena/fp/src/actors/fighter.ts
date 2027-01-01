// 인물 한 명. tools/character/build_fighter.py 가 만든 GLB 를 불러 재질을 손보고 뼈대 도구를 붙인다.
import * as THREE from 'three/webgpu';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { loadGltf } from '../world/assets.ts';
import { Rig } from './pose.ts';
import type { Side } from './pose.ts';
import { BODY_LAYER } from '../render/pipeline.ts';

export interface Fighter {
  /** 발밑 가운데가 원점. +Z 를 본다. */
  group: THREE.Group;
  rig: Rig;
  /** 똑바로 선 자세에서 두 눈 사이의 위치 (group 기준). */
  eye: THREE.Vector3;
  height: number;
  /** 두 손에 무기를 붙이는 자리. +Z 가 손목에서 손가락 쪽, +Y 가 손등 쪽이다. */
  mounts: Record<Side, THREE.Group>;
  /** 이 인물이 한 번이라도 든 악세서리의 모습 [오른손, 왼손]. */
  arsenal: Map<string, [THREE.Object3D | null, THREE.Object3D | null]>;
  /** 주워서 쥔 적이 있는 물건의 모델. */
  tools: Map<string, THREE.Object3D>;
}

const HEAD_PARTS = ['high-poly', 'eyebrow', 'eyelashes', 'teeth', 'tongue', 'short', 'hair'];
const isHeadPart = (name: string) => HEAD_PARTS.some((part) => name.includes(part));

function tune(mesh: THREE.SkinnedMesh): void {
  const material = mesh.material as THREE.MeshStandardMaterial;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  mesh.frustumCulled = false; // 자세를 바꾸면 처음 계산한 경계 상자를 벗어난다
  const name = mesh.name;
  // 내보낸 재질은 전부 반투명으로 표시돼 있다. 그대로 두면 깊이를 쓰지 않아 입 안·콧속 면이 얼굴 위로 올라온다
  material.transparent = false;
  material.depthWrite = true;
  if (name.includes('eyebrow') || name.includes('eyelashes') || name.includes('short') || name.includes('hair')) {
    // 머리카락·눈썹은 알파 카드다. 블렌딩 대신 잘라 내야 깊이·그림자가 맞는다
    material.alphaTest = 0.08;
    material.alphaHash = true; // 가장자리를 점으로 흩어 프레임 누적으로 부드럽게 만든다
    material.side = THREE.DoubleSide;
    material.roughness = 0.6;
    mesh.castShadow = !name.includes('eye');
    // 속눈썹은 싸우는 거리에서 보이지 않는다
    mesh.visible = !name.includes('eyelashes');
  } else if (name.includes('teeth') || name.includes('tongue')) {
    // 입을 벌리지 않으니 그리지 않는다
    mesh.visible = false;
  } else if (name.includes('high-poly')) {
    mesh.castShadow = false;
    // 눈알 바깥 껍질은 투명한 각막이다. 불투명으로 두면 눈을 덮는다
    material.alphaTest = 0.5;
    material.roughness = 0.08;
    material.metalness = 0;
  } else if (name === 'Human' || name.endsWith('body')) {
    material.roughness = 0.58;
    material.metalness = 0;
    material.color.setRGB(0.84, 0.82, 0.82); // 피부 그림이 밝게 칠해져 있어 해 아래에서 하얗게 뜬다
  }
}

/** 선 자세에서 손의 방향을 읽어 무기를 붙일 자리를 손뼈에 단다. */
function mount(rig: Rig, side: Side): THREE.Group {
  const hand = rig.bone(`hand_${side}`);
  const at = rig.pos(`hand_${side}`);
  const z = rig.pos(`middle_01_${side}`).sub(at).normalize();
  const palm = rig.palmNormal(side);
  const y = palm.clone().negate().addScaledVector(z, palm.dot(z)).normalize();
  const x = new THREE.Vector3().crossVectors(y, z);
  const world = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
  const holder = new THREE.Group();
  holder.quaternion.copy(hand.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(world));
  holder.position.copy(hand.worldToLocal(at.clone().addScaledVector(z, 0.07).addScaledVector(palm, 0.02)));
  holder.userData.base = holder.quaternion.clone();
  hand.add(holder);
  return holder;
}

export async function loadFighter(file: string): Promise<() => Fighter> {
  const { scene: source } = await loadGltf(`char/${file}`);
  return () => {
    const model = cloneSkinned(source) as THREE.Group;
    const group = new THREE.Group();
    group.add(model);
    const box = new THREE.Box3();
    let eyes: THREE.Box3 | null = null, skeleton: THREE.Skeleton | null = null;
    model.updateWorldMatrix(true, true);
    model.traverse((o) => {
      const mesh = o as THREE.SkinnedMesh;
      if (!mesh.isSkinnedMesh) return;
      mesh.material = (mesh.material as THREE.Material).clone();
      tune(mesh);
      // 복제하면 같은 뼈대가 메시마다 따로 생겨 매 프레임 여러 번 계산된다. 하나를 같이 쓴다
      skeleton ??= mesh.skeleton;
      if (mesh.skeleton.boneInverses === skeleton.boneInverses) mesh.skeleton = skeleton;
      mesh.geometry.computeBoundingBox();
      const b = mesh.geometry.boundingBox!.clone().applyMatrix4(mesh.matrixWorld);
      box.union(b);
      if (mesh.name.includes('high-poly')) eyes = b;
    });
    const eye = eyes ? (eyes as THREE.Box3).getCenter(new THREE.Vector3()) : new THREE.Vector3(0, box.max.y * 0.93, 0.08);
    const rig = new Rig(model);
    return { group, rig, eye, height: box.max.y, mounts: { l: mount(rig, 'l'), r: mount(rig, 'r') }, arsenal: new Map(), tools: new Map() };
  };
}

/** 1인칭 몸으로 만든다: 머리를 접어 카메라가 얼굴 안쪽을 보지 않게 하고, 몸 전체를 내 몸 레이어로 옮긴다. */
export function makeFirstPerson(fighter: Fighter): void {
  fighter.group.traverse((o) => {
    if (!(o as THREE.Mesh).isMesh) return;
    if (isHeadPart(o.name)) o.visible = false;
    o.layers.set(BODY_LAYER);
  });
  // 목부터 접는다. 머리만 접으면 목 끝이 화면 아래에 살색 덩어리로 남는다
  fighter.rig.bone('neck_01').scale.setScalar(0.001);
}
