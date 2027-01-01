// 여러 조각을 재질마다 한 덩어리로 합친다.
// 그리는 물체마다 GPU 로 명령을 보내며 기다리므로, 화면이 느려지는 정도는 삼각형보다 물체의 개수가 정한다.
import * as THREE from 'three/webgpu';
import { SHADOW_LAYER } from '../render/pipeline.ts';

interface Piece { mesh: THREE.Mesh; geometry: THREE.BufferGeometry; matrix: THREE.Matrix4; start: number; count: number }

const at = new THREE.Vector3(), normals = new THREE.Matrix3();

/** 조각들을 matrix 자리로 옮겨 하나로 잇는다. bare 면 자리만 담는다(그림자용). */
function join(pieces: Piece[], bare = false): THREE.BufferGeometry {
  const position: number[] = [], normal: number[] = [], uv: number[] = [], index: number[] = [];
  for (const { geometry, matrix, start, count } of pieces) {
    const { position: p, normal: n, uv: t } = geometry.attributes as Record<string, THREE.BufferAttribute | undefined>, moved = new Map<number, number>();
    normals.getNormalMatrix(matrix);
    // 거울처럼 뒤집힌 조각은 면의 앞뒤도 뒤집는다
    const mirrored = matrix.determinant() < 0;
    for (let i = 0; i < count; i++) {
      const k = start + (mirrored ? i - (i % 3) + 2 - (i % 3) : i), from = geometry.index ? geometry.index.getX(k) : k;
      let to = moved.get(from);
      if (to === undefined) {
        moved.set(from, to = position.length / 3);
        at.fromBufferAttribute(p!, from).applyMatrix4(matrix); position.push(at.x, at.y, at.z);
        if (!bare) {
          if (n) at.fromBufferAttribute(n, from).applyMatrix3(normals).normalize(); else at.set(0, 1, 0);
          normal.push(at.x, at.y, at.z);
          uv.push(t ? t.getX(from) : 0, t ? t.getY(from) : 0);
        }
      }
      index.push(to);
    }
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(position, 3));
  if (!bare) { out.setAttribute('normal', new THREE.Float32BufferAttribute(normal, 3)); out.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); }
  out.setIndex(index);
  return out;
}

const plain = (o: THREE.Object3D): o is THREE.Mesh => (o as THREE.Mesh).isMesh && !(o as THREE.InstancedMesh).isInstancedMesh && !(o as THREE.SkinnedMesh).isSkinnedMesh;
const sizeOf = (g: THREE.BufferGeometry): number => g.index ? g.index.count : g.attributes.position!.count;

/** root 아래의 조각을 재질마다 하나로 합친다. 같은 재질이 하나뿐인 조각은 그대로 둔다. keep 이 참인 것과 그 아래는 그대로 둔다. 비치는 재질은 그리는 순서가 있어 합치지 않는다. */
export function fuse(root: THREE.Object3D, keep: (o: THREE.Object3D) => boolean = () => false): void {
  root.updateWorldMatrix(true, true);
  const back = root.matrixWorld.clone().invert();
  const bins = new Map<string, { material: THREE.Material; pieces: Piece[] }>(), split = new Set<THREE.Mesh>();
  const visit = (o: THREE.Object3D): void => {
    if (!o.visible || (o !== root && keep(o))) return;
    for (const child of o.children) visit(child);
    if (o === root || !plain(o)) return;
    const { geometry } = o, materials = Array.isArray(o.material) ? o.material : [o.material];
    if (materials.some((m) => m.transparent || m.vertexColors)) return;
    const matrix = back.clone().multiply(o.matrixWorld);
    if (Array.isArray(o.material)) split.add(o);
    const spans = Array.isArray(o.material) ? geometry.groups : [{ start: 0, count: sizeOf(geometry), materialIndex: 0 }];
    for (const { start, count, materialIndex } of spans) {
      const material = materials[materialIndex ?? 0]!, key = `${material.uuid}:${o.castShadow}:${o.receiveShadow}:${o.layers.mask}`;
      let bin = bins.get(key);
      if (!bin) bins.set(key, bin = { material, pieces: [] });
      bin.pieces.push({ mesh: o, geometry, matrix, start, count });
    }
  };
  visit(root);
  for (const { material, pieces } of bins.values()) {
    const like = pieces[0]!.mesh;
    if (pieces.length === 1 && !split.has(like)) continue;
    const mesh = new THREE.Mesh(join(pieces), material);
    mesh.castShadow = like.castShadow; mesh.receiveShadow = like.receiveShadow; mesh.layers.mask = like.layers.mask;
    root.add(mesh);
    for (const { mesh: old } of pieces) {
      // 합쳐지지 않고 남은 자식은 제자리에 둔다
      for (const child of [...old.children]) root.attach(child);
      old.removeFromParent();
    }
  }
}

/**
 * 움직이지 않는 맵을 합친다. 그림자는 재질이 필요 없으므로 전부 한 덩어리로 만들어 그림자 카메라에만 보이게 한다.
 * 비치게 할 벽과 벽에 붙은 소품, 도는 날개는 따로 움직이므로 그대로 둔다. 비친 벽도 그림자는 계속 드리운다.
 */
export function bakeStage(stage: THREE.Object3D): void {
  stage.updateWorldMatrix(true, true);
  const back = stage.matrixWorld.clone().invert(), casters: Piece[] = [];
  stage.traverse((o) => {
    if (!plain(o) || !o.castShadow) return;
    casters.push({ mesh: o, geometry: o.geometry, matrix: back.clone().multiply(o.matrixWorld), start: 0, count: sizeOf(o.geometry) });
    o.castShadow = false;
  });
  fuse(stage, (o) => o.userData.cover !== undefined || o.userData.onWall !== undefined || o.name === 'fan');
  const shade = new THREE.Mesh(join(casters, true), new THREE.MeshBasicMaterial());
  shade.castShadow = true;
  shade.frustumCulled = false;
  shade.layers.set(SHADOW_LAYER);
  stage.add(shade);
}
