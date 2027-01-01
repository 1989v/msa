// 악세서리의 모습. 실물 모델이 있는 것(해머·대검·단검·권총·방패)은 Poly Haven 의 CC0 모델을 쓰고,
// 나머지는 여기서 짓는다. 모든 무기는 쥔 자리가 원점이고 손목에서 손가락 쪽(+Z)으로 뻗는다 —
// 자세가 무기를 팔의 연장으로 보고 짜여 있어서다. +Y 는 손등 쪽이다.
// 손에 끼는 것(부스터·너클·클로)은 1인칭에서 눈 바로 앞에 놓이므로 주먹보다 크게 만들지 않는다.
import * as THREE from 'three/webgpu';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { AccessoryId, ToolKind } from '@amp/shared';
import { loadProp, loadSurface } from '../world/assets.ts';
import { fuse } from '../world/fuse.ts';
import type { Fighter } from './fighter.ts';

type Mat = THREE.MeshStandardMaterial;
const steel = new THREE.MeshStandardMaterial({ color: 0xc9ccd1, metalness: 1, roughness: 0.26 });
const dark = new THREE.MeshStandardMaterial({ color: 0x23262b, metalness: 0.85, roughness: 0.46 });
const brass = new THREE.MeshStandardMaterial({ color: 0xd2a94e, metalness: 1, roughness: 0.3 });
const red = new THREE.MeshStandardMaterial({ color: 0xa82a22, metalness: 0.55, roughness: 0.38 });
const olive = new THREE.MeshStandardMaterial({ color: 0x4b5340, metalness: 0.4, roughness: 0.62 });
const rubber = new THREE.MeshStandardMaterial({ color: 0x141414, metalness: 0, roughness: 0.9 });
const glow = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xff9a3c, emissiveIntensity: 5 });
let redLeather: Mat = red;

/** 불러온 것: 텍스처가 있는 재질과 실물 모델. loadArmory 가 채운다. */
let rust: Mat = dark, oak: Mat = dark, oakPole: Mat = dark, leather: Mat = rubber, leatherWrap: Mat = rubber;
const sources: Partial<Record<'sledge' | 'dagger' | 'pistol' | 'shield' | 'bat' | 'vest' | 'extinguisher', THREE.Object3D>> = {};

const MAPS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap'] as const;
/** 같은 재질을 다른 간격으로 반복해 쓴다. 가는 막대에 그대로 입히면 무늬가 길게 늘어난다. */
function skin(base: Mat, repeatU: number, repeatV: number): Mat {
  const material = base.clone();
  for (const key of MAPS) {
    const map = base[key];
    if (!map) continue;
    const copy = map.clone();
    copy.repeat.set(repeatU, repeatV);
    copy.needsUpdate = true;
    material[key] = copy;
  }
  return material;
}

/** 방패 앞면의 벗겨진 붉은 칠은 핏자국처럼 보인다. 그 칠만 파랗게 바꾼다. 그림의 왼쪽 42% 가 앞면이다. */
function repaint(shield: THREE.Object3D): void {
  shield.traverse((o) => {
    const material = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined, map = material?.map;
    if (!map || material.name !== 'kite_shield_body') return;
    const image = map.image as ImageBitmap, canvas = document.createElement('canvas');
    canvas.width = image.width; canvas.height = image.height;
    const g = canvas.getContext('2d')!;
    g.drawImage(image, 0, 0);
    const front = g.getImageData(0, 0, Math.round(image.width * 0.42), image.height), { data } = front;
    for (let i = 0; i < data.length; i += 4) {
      const r = data[i]!, gray = (data[i + 1]! + data[i + 2]!) / 2, paint = Math.min(1, Math.max(0, (r / (gray + 1) - 1.45) / 0.5));
      data[i] = r + (r * 0.3 - r) * paint; data[i + 1] = data[i + 1]! + (r * 0.72 - data[i + 1]!) * paint; data[i + 2] = data[i + 2]! + (r * 1.35 - data[i + 2]!) * paint;
    }
    g.putImageData(front, 0, 0);
    map.image = canvas;
    map.needsUpdate = true;
  });
}

/** 판을 열기 전에 한 번 부른다. */
export async function loadArmory(): Promise<void> {
  const [rusty, wood, hide, sledge, dagger, pistol, shield, bat, vest, extinguisher] = await Promise.all([
    loadSurface('rusty_metal_02'), loadSurface('oak_veneer_01'), loadSurface('brown_leather'),
    loadProp('sledgehammer_01'), loadProp('ornate_medieval_dagger'), loadProp('service_pistol'), loadProp('kite_shield'),
    loadProp('baseball_bat'), loadProp('life_jacket'), loadProp('korean_fire_extinguisher_01'),
  ]);
  rust = skin(rusty, 1.2, 1.2);
  rust.color.setRGB(0.5, 0.44, 0.4); // 받은 그림은 칠이 남은 밝은 쇠다. 오래된 무쇠로 보이게 어둡게 누른다
  oak = skin(wood, 1, 1);
  oakPole = skin(wood, 0.25, 5);
  leather = skin(hide, 1, 1);
  leatherWrap = skin(hide, 0.6, 1.5);
  redLeather = skin(hide, 1, 1);
  redLeather.color.setRGB(0.75, 0.13, 0.1);
  repaint(shield);
  Object.assign(sources, { sledge, dagger, pistol, shield, bat, vest, extinguisher: cutBelow(extinguisher, 0.27) });
}

// ── 도형 ──

type Part = THREE.Mesh;
const cast = <T extends THREE.Object3D>(o: T): T => { o.traverse((c) => { c.castShadow = true; }); return o; };
const at = <T extends THREE.Object3D>(o: T, x: number, y: number, z = o.position.z): T => { o.position.set(x, y, z); return o; };
const box = (w: number, h: number, d: number, mat: THREE.Material, x = 0, y = 0, z = 0): Part => at(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat), x, y, z);
/** z 축을 따라 눕힌 원기둥. from~to 구간. tip 은 to 쪽 반지름. */
const rod = (radius: number, from: number, to: number, mat: THREE.Material, tip = radius, sides = 18): Part => {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(tip, radius, to - from, sides), mat);
  mesh.rotation.x = Math.PI / 2;
  mesh.position.z = (from + to) / 2;
  return mesh;
};
/** 고리. around 가 'z' 면 무기 축을 감싸고, 'y' 면 눕는다. */
const ring = (radius: number, tube: number, mat: THREE.Material, z: number, around: 'z' | 'y' | 'x' = 'z'): Part => {
  const mesh = new THREE.Mesh(new THREE.TorusGeometry(radius, tube, 10, 28), mat);
  if (around === 'y') mesh.rotation.x = Math.PI / 2;
  if (around === 'x') mesh.rotation.y = Math.PI / 2;
  mesh.position.z = z;
  return mesh;
};
const ball = (radius: number, mat: THREE.Material, z: number): Part => at(new THREE.Mesh(new THREE.SphereGeometry(radius, 20, 14), mat), 0, 0, z);
const group = (...parts: THREE.Object3D[]): THREE.Group => { const g = new THREE.Group(); g.add(...parts); return cast(g); };

/**
 * 평면 도형을 두께만큼 밀어 올린 판. 가장자리를 둥글린다.
 * plane 'xz' 는 도형이 무기의 X·Z 평면에 눕고 두께가 Y 쪽, 'zy' 는 Z·Y 평면에 서고 두께가 X 쪽이다.
 */
function slab(shape: THREE.Shape, depth: number, bevel: number, mat: THREE.Material, plane: 'xz' | 'zy'): Part {
  const geometry = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 2, curveSegments: 20 });
  geometry.translate(0, 0, -depth / 2);
  if (plane === 'xz') geometry.rotateX(Math.PI / 2); else geometry.rotateY(-Math.PI / 2);
  return new THREE.Mesh(geometry, mat);
}
const outline = (points: [number, number][]): THREE.Shape => new THREE.Shape(points.map(([x, y]) => new THREE.Vector2(x, y)));

/** 사슬. 고리를 번갈아 세워 잇는다. */
function links(from: number, to: number, mat: THREE.Material = dark, size = 0.021): THREE.Object3D[] {
  const out: THREE.Object3D[] = [];
  for (let z = from, i = 0; z < to; z += size * 2.4, i++) {
    const link = ring(size, size * 0.3, mat, z, i % 2 === 0 ? 'y' : 'x');
    link.scale.z = 1; link.scale.x = i % 2 === 0 ? 0.72 : 1; link.scale.y = i % 2 === 0 ? 1 : 0.72;
    out.push(link);
  }
  return out;
}

/**
 * 실물 모델을 손에 쥐는 방향으로 놓는다.
 * forward 'long' 은 가장 긴 쪽을 +Z 로(자루·칼날), 'thin' 은 가장 얇은 쪽을 +Z 로(방패).
 * length 는 +Z 로 둔 길이(long) 또는 가장 긴 변의 길이(thin), grip 은 쥐는 자리가 길이의 어디인가(0~1).
 */
function held(source: THREE.Object3D, o: { keep?: (name: string) => boolean; forward: 'long' | 'thin'; length: number; grip: number; flip?: boolean; roll?: number; lift?: number; side?: number; /** 긴 변을 세운다 (방패). */ tall?: boolean }): THREE.Group {
  const model = source.clone(true);
  if (o.keep) {
    const drop: THREE.Object3D[] = [];
    model.traverse((c) => { if ((c as THREE.Mesh).isMesh && !o.keep!(c.name)) drop.push(c); });
    for (const c of drop) c.removeFromParent();
  }
  model.updateWorldMatrix(true, true);
  const size = new THREE.Box3().setFromObject(model).getSize(new THREE.Vector3());
  const dims = [size.x, size.y, size.z];
  const pick = dims.indexOf(o.forward === 'long' ? Math.max(...dims) : Math.min(...dims));
  const turned = new THREE.Group();
  turned.add(model);
  turned.quaternion.setFromUnitVectors(new THREE.Vector3(pick === 0 ? 1 : 0, pick === 1 ? 1 : 0, pick === 2 ? 1 : 0), new THREE.Vector3(0, 0, o.flip ? -1 : 1));
  const rolled = new THREE.Group();
  rolled.add(turned);
  rolled.rotation.z = o.roll ?? 0;
  rolled.updateWorldMatrix(true, true);
  if (o.tall) {
    const flat = new THREE.Box3().setFromObject(rolled).getSize(new THREE.Vector3());
    if (flat.x > flat.y) { rolled.rotation.z += Math.PI / 2; rolled.updateWorldMatrix(true, true); }
  }
  const bounds = new THREE.Box3().setFromObject(rolled), extent = bounds.getSize(new THREE.Vector3()), center = bounds.getCenter(new THREE.Vector3());
  const scale = o.length / (o.forward === 'long' ? extent.z : Math.max(extent.x, extent.y));
  rolled.scale.setScalar(scale);
  rolled.position.set(-center.x * scale + (o.side ?? 0), -center.y * scale + (o.lift ?? 0), -(bounds.min.z + extent.z * o.grip) * scale);
  return group(rolled);
}

// ── 지어 만드는 것 ──

/** 부스터: 붉은 가죽 글러브에 강철 너클판, 팔뚝 덮개 위에 추진기 둘. */
function booster(): THREE.Group {
  const thruster = (x: number) => [
    at(rod(0.016, -0.27, -0.12, steel), x, 0.062),
    at(rod(0.016, -0.305, -0.27, dark, 0.024), x, 0.062),
    at(rod(0.019, -0.3055, -0.305, glow), x, 0.062),
    at(ring(0.017, 0.0035, dark, -0.19), x, 0.062),
  ];
  // 주먹은 쥔 자리에서 손바닥 쪽으로 말려 있다. 글러브는 그 주먹을 감싼다
  const glove = at(ball(0.058, redLeather, 0.022), 0, -0.014);
  glove.scale.set(1.02, 0.86, 0.92);
  const thumb = at(ball(0.024, redLeather, 0.03), 0.05, -0.012);
  return group(
    rod(0.047, -0.25, -0.07, red), ring(0.049, 0.006, dark, -0.25), ring(0.049, 0.006, dark, -0.07), ring(0.0485, 0.0035, steel, -0.16),
    rod(0.05, -0.07, -0.035, leatherWrap),
    ...thruster(-0.024), ...thruster(0.024),
    glove, thumb,
    box(0.092, 0.036, 0.012, steel, 0, -0.012, 0.074), ...[-0.03, -0.01, 0.01, 0.03].map((x) => at(ball(0.0085, steel, 0.082), x, -0.012)),
  );
}

/** 너클: 쥔 주먹의 손가락 넷에 끼는 황동 고리와 그 앞의 타격판. */
function knuckles(): THREE.Group {
  const xs = [-0.033, -0.011, 0.011, 0.033];
  return group(
    ...xs.map((x) => at(ring(0.0125, 0.0055, brass, 0.036, 'y'), x, -0.016)),
    box(0.092, 0.03, 0.011, brass, 0, -0.016, 0.052),
    ...xs.map((x) => at(ball(0.0085, brass, 0.059), x, -0.016)),
    box(0.092, 0.008, 0.03, brass, 0, 0.002, 0.04), box(0.092, 0.008, 0.03, brass, 0, -0.034, 0.04),
  );
}

/** 클로: 손등의 판에서 뻗은 굽은 날 셋. */
function claw(): THREE.Group {
  const blade = () => {
    const s = new THREE.Shape();
    s.moveTo(0, 0.011); s.quadraticCurveTo(0.2, 0.02, 0.33, -0.05); s.quadraticCurveTo(0.18, -0.012, 0, -0.011); s.closePath();
    return slab(s, 0.005, 0.0015, steel, 'zy');
  };
  return group(
    box(0.092, 0.012, 0.1, dark, 0, 0.034, 0.0), box(0.098, 0.016, 0.022, steel, 0, 0.036, 0.045),
    ring(0.05, 0.007, leather, -0.07),
    ...[-0.03, 0, 0.03].map((x) => at(blade(), x, 0.04, 0.05)),
  );
}

/**
 * 늘어지는 부분(사슬과 그 끝에 달린 것). 끝은 손을 바로 따라오지 않고 뒤따라오며 아래로 처진다.
 * from 은 늘어지기 시작하는 자리(z), length 는 거기서 끝까지, bend 는 손잡이 방향으로 뻗어 나가다 휘는 정도(0 이면 곧게).
 */
interface Rope {
  from: number; length: number; bend: number;
  links: { part: THREE.Object3D; at: number }[];
  /** 고리를 한 번에 그리는 것. 없으면 고리마다 따로 그린다. */
  drawn?: THREE.InstancedMesh;
  /** 끝에 달린 것과 그것이 달리는 자리(0~1). 늘어진 방향을 따라 돈다. */
  end: THREE.Object3D; endAt: number;
  tip: THREE.Vector3; speed: THREE.Vector3; started: boolean;
}
function rope(from: number, length: number, bend: number, chain: THREE.Object3D[], end: THREE.Object3D, endAt = 1): Rope {
  return { from, length, bend, links: chain.map((part) => ({ part, at: (part.position.z - from) / length })), end, endAt, tip: new THREE.Vector3(), speed: new THREE.Vector3(), started: false };
}

/** 체인: 가죽 감은 손잡이, 사슬, 가시 박힌 쇠구슬. */
function chainFlail(): THREE.Group {
  const head = new THREE.Group();
  head.add(ball(0.115, rust, 0));
  const dirs: [number, number, number][] = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0.7, 0.7, 0], [-0.7, 0.7, 0], [0.7, -0.7, 0], [-0.7, -0.7, 0], [0, 0.7, 0.7], [0, -0.7, 0.7], [0.7, 0, 0.7], [-0.7, 0, 0.7]];
  for (const [x, y, z] of dirs) {
    const spike = new THREE.Mesh(new THREE.ConeGeometry(0.028, 0.085, 8), steel);
    const dir = new THREE.Vector3(x, y, z).normalize();
    spike.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
    spike.position.copy(dir).multiplyScalar(0.135);
    head.add(spike);
  }
  head.position.z = 1.5;
  const chain = links(0.12, 1.4);
  const flail = group(rod(0.019, -0.08, 0.09, leatherWrap), ring(0.021, 0.005, steel, -0.08), ring(0.021, 0.005, steel, 0.09), ...chain, head);
  flail.userData.rope = rope(0.1, 1.4, 0.45, chain, head);
  return flail;
}

/** 앵커: 자루 끝에 굽은 팔 둘과 갈고리 날. 녹슨 쇠. */
function anchor(): THREE.Group {
  const arms = new THREE.Shape();
  const c = 0.6, outer = 0.31, inner = 0.245, a0 = THREE.MathUtils.degToRad(-28), a1 = THREE.MathUtils.degToRad(208);
  arms.absarc(0, c, outer, a0, a1, false);
  arms.absarc(0, c, inner, a1, a0, true);
  arms.closePath();
  const fluke = (side: number) => at(slab(outline([[0, 0], [0.12 * side, 0.02], [0.02 * side, 0.17]]), 0.05, 0.006, rust, 'xz'), 0.255 * side, 0, 0.4);
  return group(
    rod(0.03, -0.12, 0.9, rust), slab(arms, 0.055, 0.008, rust, 'xz'), fluke(1), fluke(-1),
    at(rod(0.02, -0.19, 0.19, rust), 0, 0, 0.08).rotateY(Math.PI / 2), ball(0.03, rust, 0.08),
    ring(0.055, 0.013, rust, -0.17, 'x'),
  );
}

/** 차크람: 납작한 강철 고리. 쥐는 쪽에 가죽을 감았다. */
function chakram(): THREE.Group {
  const radius = 0.135, center = radius + 0.012;
  const disc = new THREE.Shape();
  disc.absarc(0, center, radius, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, center, radius - 0.04, 0, Math.PI * 2, true);
  disc.holes.push(hole);
  return group(
    slab(disc, 0.006, 0.003, steel, 'xz'), at(rod(0.014, -0.02, 0.03, leatherWrap), 0, 0).rotateY(Math.PI / 2),
    ...[0.9, 1.9, 2.9, 3.9, 4.9, 5.9].map((a) => at(ball(0.006, brass, center - Math.cos(a) * (radius - 0.02)), Math.sin(a) * (radius - 0.02), 0.005)),
  );
}

/** 캐논: 팔뚝에 끼우는 포. 주먹 앞으로 포구가 나온다. */
function launcher(): THREE.Group {
  return group(
    rod(0.063, -0.32, 0.12, olive), rod(0.07, 0.12, 0.21, dark), rod(0.05, 0.21, 0.212, rubber),
    ...[-0.31, -0.11, 0.1].map((z) => ring(0.065, 0.006, dark, z)),
    box(0.026, 0.034, 0.15, dark, 0, 0.076, -0.05), box(0.009, 0.02, 0.009, steel, 0, 0.1, 0.02),
    box(0.04, 0.075, 0.1, dark, 0.072, 0, -0.16), rod(0.063, -0.37, -0.32, dark, 0.052),
  );
}

/** 스태프: 떡갈나무 봉. 양 끝에 쇠 마구리, 쥐는 자리에 가죽. */
const staff = (): THREE.Group => group(
  rod(0.019, -0.6, 1.3, oakPole), rod(0.022, 1.24, 1.32, steel), rod(0.022, -0.62, -0.54, steel),
  rod(0.021, -0.1, 0.1, leatherWrap), rod(0.021, 0.42, 0.56, leatherWrap),
);

/** 넌척: 팔각 나무 자루 둘을 사슬로 이었다. 바깥 자루는 사슬 끝에서 늘어진다. */
function nunchaku(): THREE.Group {
  const chain = links(0.24, 0.35, steel, 0.014);
  const outer = group(rod(0.027, 0, 0.03, steel), rod(0.022, 0.015, 0.295, oakPole, 0.026, 8));
  outer.position.z = 0.355;
  const sticks = group(rod(0.024, -0.07, 0.21, oakPole, 0.021, 8), rod(0.026, 0.2, 0.225, steel), ...chain, outer);
  sticks.userData.rope = rope(0.225, 0.425, 0, chain, outer, 0.13 / 0.425);
  return sticks;
}

/** 스파이크: 긴 나무 자루 끝에 잎 모양 창날. */
function spear(): THREE.Group {
  const head = slab(outline([[0, 0], [0.043, 0.085], [0.012, 0.26], [0, 0.33], [-0.012, 0.26], [-0.043, 0.085]]), 0.008, 0.005, steel, 'xz');
  return group(rod(0.017, -0.5, 1.42, oakPole), rod(0.022, 1.36, 1.47, steel, 0.014), at(head, 0, 0, 1.45), ring(0.02, 0.006, brass, 1.35), rod(0.019, -0.05, 0.12, leatherWrap), rod(0.02, -0.52, -0.46, steel, 0.012));
}

/** 브레이커: 날이 넓은 두 손 검. 가운데에 홈을 파고 손잡이에 가죽을 감았다. */
function greatsword(): THREE.Group {
  const blade = slab(outline([[-0.058, 0.1], [0.058, 0.1], [0.05, 0.92], [0, 1.16], [-0.05, 0.92]]), 0.008, 0.007, steel, 'xz');
  const grips = [-0.17, -0.09].map((z) => ring(0.0185, 0.003, dark, z));
  const sword = group(
    blade, box(0.015, 0.0235, 0.62, dark, 0, 0, 0.44), box(0.086, 0.026, 0.05, dark, 0, 0, 0.105),
    box(0.3, 0.03, 0.036, dark, 0, 0, 0.07), ...[-0.15, 0.15].map((x) => at(ball(0.023, brass, 0.07), x, 0)),
    rod(0.018, -0.24, 0.055, leatherWrap), ...grips, ball(0.032, brass, -0.265),
  );
  // 날을 비스듬히 돌려 쥔다. 곧게 쥐면 뒤에서도 눈앞에서도 날 끝만 보여 실처럼 얇다
  sword.rotation.z = 0.95;
  return group(sword);
}

/**
 * 쥔 자리를 두고 굵기와 길이를 키운다. 실물 비율 그대로면 뒤에서 보는 화면에서 무엇을 들었는지 알아볼 수 없다.
 * 닿는 거리(tuning.ts)와 어긋나지 않게 길이는 조금만, 굵기는 넉넉히 키운다. 늘어지는 부분이 있는 것에는 쓰지 않는다.
 * 1인칭의 눈앞에서는 상대를 가리므로 equip 이 실물 크기로 되돌린다.
 */
function sized(weapon: THREE.Object3D, thick: number, long = thick): THREE.Group {
  const g = new THREE.Group();
  g.scale.set(thick, thick, long);
  g.userData.sized = true;
  g.add(weapon);
  g.userData.upright = weapon.userData.upright;
  return g;
}

/** [오른손에 드는 것, 왼손에 드는 것]. 없으면 null. */
const BUILD: Record<AccessoryId, () => [THREE.Object3D | null, THREE.Object3D | null]> = {
  none: () => [null, null],
  greatsword: () => [sized(greatsword(), 1.45, 1.05), null],
  spear: () => [sized(spear(), 1.5, 1), null],
  pistols: () => {
    const gun = () => held(sources.pistol!, { keep: (name) => /(pistol|slide|hammer|trigger)_a$/.test(name), forward: 'long', length: 0.21, grip: 0.28, lift: 0.045 });
    return [sized(gun(), 1.3), sized(gun(), 1.3)];
  },
  shield: () => {
    const shield = held(sources.shield!, { forward: 'thin', length: 0.64, grip: 0.5, tall: true, lift: -0.14 });
    shield.userData.upright = true;
    return [null, sized(shield, 1.25)];
  },
  rocket: () => [booster(), booster()],
  knuckle: () => [sized(knuckles(), 1.25), sized(knuckles(), 1.25)],
  chain: () => [chainFlail(), null],
  claw: () => [sized(claw(), 1.25), sized(claw(), 1.25)],
  anchor: () => [sized(anchor(), 1.15, 1), null],
  dagger: () => {
    const blade = () => held(sources.dagger!, { keep: (name) => !name.includes('scabbard'), forward: 'long', length: 0.36, grip: 0.17 });
    return [sized(blade(), 1.5, 1.3), sized(blade(), 1.5, 1.3)];
  },
  chakram: () => [sized(chakram(), 1.4), null],
  hammer: () => [sized(held(sources.sledge!, { forward: 'long', length: 0.98, grip: 0.14 }), 1.85, 1.15), null],
  cannon: () => [sized(launcher(), 1.3, 1.25), null],
  staff: () => [sized(staff(), 1.45, 1), null],
  nunchaku: () => [nunchaku(), null],
};

// ── 주워서 쥐는 물건 ──

/** 아랫부분(키의 below 비율까지)을 잘라 낸 사본. 소화기는 받침대와 한 덩어리로 되어 있다. */
function cutBelow(source: THREE.Object3D, below: number): THREE.Object3D {
  const model = source.clone(true);
  model.updateWorldMatrix(true, true);
  const bounds = new THREE.Box3().setFromObject(model), limit = bounds.min.y + (bounds.max.y - bounds.min.y) * below;
  const v = new THREE.Vector3();
  model.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const geometry = mesh.geometry.clone(), index = geometry.index!, at = geometry.attributes.position!, keep: number[] = [];
    for (let i = 0; i < index.count; i += 3) {
      const corners = [index.getX(i), index.getX(i + 1), index.getX(i + 2)];
      if (corners.some((c) => v.fromBufferAttribute(at, c).applyMatrix4(mesh.matrixWorld).y > limit)) keep.push(...corners);
    }
    geometry.setIndex(keep);
    mesh.geometry = geometry;
  });
  return model;
}
/** 서 있는 실물 모델을 윗부분을 쥐고 들게 놓는다. height 는 키(m), grip 은 쥐는 자리가 키의 어디인가(0 바닥 ~ 1 꼭대기). */
function hung(source: THREE.Object3D, height: number, grip: number, turn = 0): THREE.Group {
  const model = source.clone(true);
  model.rotation.y += turn;
  model.updateWorldMatrix(true, true);
  const bounds = new THREE.Box3().setFromObject(model), size = bounds.getSize(new THREE.Vector3()), center = bounds.getCenter(new THREE.Vector3());
  const holder = new THREE.Group();
  holder.add(model);
  const scale = height / size.y;
  holder.scale.setScalar(scale);
  holder.position.set(-center.x * scale, -(bounds.min.y + size.y * grip) * scale, -center.z * scale);
  return group(holder);
}
/** 옆모습(반지름, 길이)을 z 축 둘레로 돌려 만든 것. 병과 캔에 쓴다. */
function turned(profile: [number, number][], mat: THREE.Material): Part {
  const mesh = new THREE.Mesh(new THREE.LatheGeometry(profile.map(([r, y]) => new THREE.Vector2(r, y)), 24), mat);
  mesh.rotation.x = Math.PI / 2;
  return mesh;
}
const glass = new THREE.MeshStandardMaterial({ color: 0x1d4a2a, metalness: 0.1, roughness: 0.12 });
const cloth = new THREE.MeshStandardMaterial({ color: 0xd8cfb8, metalness: 0, roughness: 0.95 });
const canBlue = new THREE.MeshStandardMaterial({ color: 0x1857c8, metalness: 0.75, roughness: 0.3 });
const canYellow = new THREE.MeshStandardMaterial({ color: 0xffc21a, metalness: 0.6, roughness: 0.34 });
const alarm = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xff2414, emissiveIntensity: 5 });

/** 전부 +Z 로 뻗고 쥐는 자리가 원점이다. 소화기와 조끼는 원점 아래로 늘어진다. */
const TOOL_BUILD: Record<ToolKind, () => THREE.Object3D> = {
  bat: () => held(sources.bat!, { forward: 'long', length: 0.86, grip: 0.1 }),
  sledge: () => held(sources.sledge!, { forward: 'long', length: 0.98, grip: 0.14 }),
  pistol: () => held(sources.pistol!, { keep: (name) => /(pistol|slide|hammer|trigger)_a$/.test(name), forward: 'long', length: 0.21, grip: 0.28, lift: 0.045 }),
  spray: () => hung(sources.extinguisher!, 0.5, 0.92),
  vest: () => hung(sources.vest!, 0.6, 0.9),
  mine: () => {
    const flat = (radius: number, height: number, y: number, mat: THREE.Material, top = radius) => at(new THREE.Mesh(new THREE.CylinderGeometry(top, radius, height, 28), mat), 0, y, 0.2);
    const lamp = flat(0.022, 0.02, 0.075, alarm);
    lamp.name = 'lamp';
    return group(flat(0.17, 0.05, 0.02, olive, 0.155), flat(0.1, 0.025, 0.055, dark, 0.09), lamp);
  },
  flash: () => group(rod(0.032, -0.07, 0.06, dark), ring(0.033, 0.004, steel, -0.03), ring(0.033, 0.004, steel, 0.02), rod(0.018, 0.06, 0.095, steel, 0.014), box(0.012, 0.012, 0.1, steel, 0, 0.034, 0.045), at(ring(0.014, 0.003, brass, 0.085, 'x'), 0.02, 0, 0.085)),
  molotov: () => group(turned([[0, -0.12], [0.026, -0.12], [0.028, -0.1], [0.028, 0.04], [0.023, 0.08], [0.015, 0.11], [0.014, 0.17], [0.018, 0.175], [0, 0.176]], glass), rod(0.013, 0.165, 0.215, cloth, 0.017), rod(0.02, 0.21, 0.29, glow, 0.002)),
  drink: () => group(turned([[0, -0.062], [0.026, -0.062], [0.033, -0.052], [0.033, 0.05], [0.027, 0.062], [0, 0.06]], canBlue), rod(0.0336, -0.018, 0.016, canYellow), ring(0.026, 0.002, steel, 0.062)),
};
/** 바닥에 세워 두는 것. 나머지는 눕는다. */
const STANDS: ReadonlySet<ToolKind> = new Set<ToolKind>(['flash', 'molotov', 'drink']);
/** 손에 쥐는 크기 그대로면 바닥에서 안 보이는 작은 것의 배율. */
const LARGER: Partial<Record<ToolKind, number>> = { pistol: 1.5, flash: 1.7, molotov: 1.9, drink: 1.8, mine: 1.15 };

/** 악세서리의 모양만 한 덩어리로 뽑는다. 쥔 자리가 원점이고 +Z 로 뻗는다. 맨손은 없다. */
export function weaponShape(acc: AccessoryId): THREE.BufferGeometry | null {
  const [right, left] = BUILD[acc](), weapon = right ?? left;
  if (!weapon) return null;
  weapon.updateWorldMatrix(true, true);
  const parts: THREE.BufferGeometry[] = [];
  weapon.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const { index, attributes } = mesh.geometry, count = index ? index.count : attributes.position!.count;
    const part = new THREE.BufferGeometry();
    for (const name of ['position', 'normal'] as const) {
      const from = attributes[name]!, out = new Float32Array(count * 3);
      for (let i = 0; i < count; i++) { const at = index ? index.getX(i) : i; out[i * 3] = from.getX(at); out[i * 3 + 1] = from.getY(at); out[i * 3 + 2] = from.getZ(at); }
      part.setAttribute(name, new THREE.BufferAttribute(out, 3));
    }
    parts.push(part.applyMatrix4(mesh.matrixWorld));
  });
  return mergeGeometries(parts);
}

/** 바닥에 놓인 모습. 원점이 바닥이다. */
export function toolOnGround(kind: ToolKind): THREE.Object3D {
  const tool = TOOL_BUILD[kind]();
  fuse(tool, (o) => o.name === 'lamp');
  if (STANDS.has(kind)) tool.rotation.x = -Math.PI / 2;
  if (kind === 'pistol') tool.rotation.z = Math.PI / 2;
  if (kind === 'vest') tool.rotation.x = -Math.PI / 2;
  tool.scale.multiplyScalar(LARGER[kind] ?? 1);
  tool.updateWorldMatrix(true, true);
  const bounds = new THREE.Box3().setFromObject(tool), center = bounds.getCenter(new THREE.Vector3());
  tool.position.sub(new THREE.Vector3(center.x, bounds.min.y, center.z));
  const holder = new THREE.Group();
  holder.add(tool);
  return holder;
}

/**
 * 쥘 수 있는 물건을 전부 만들어 한 번 그려지게 한다. on 으로 부른 다음 프레임에 false 로 부른다.
 * 판 도중에 처음 쥐는 순간 셰이더를 만들면 그 프레임이 0.5초까지 멈춘다.
 */
export function stockTools(fighter: Fighter, layer: number, on: boolean): void {
  for (const kind of Object.keys(TOOL_BUILD) as ToolKind[]) {
    const tool = toolFor(fighter, kind, layer);
    // 화면에 안 보이게 아득히 아래에 두되, 화면 밖이라고 건너뛰지는 않게 한다
    tool.traverse((o) => { o.frustumCulled = !on; });
    if (on) { const holder = new THREE.Group(); holder.position.y = -600; holder.name = 'stock'; holder.add(tool); fighter.group.add(holder); }
  }
  if (!on) for (const holder of fighter.group.children.filter((o) => o.name === 'stock')) { holder.clear(); holder.removeFromParent(); }
}
function toolFor(fighter: Fighter, kind: ToolKind, layer: number): THREE.Object3D {
  let tool = fighter.tools.get(kind);
  if (!tool) {
    tool = TOOL_BUILD[kind]();
    fuse(tool);
    tool.traverse((o) => o.layers.set(layer));
    fighter.tools.set(kind, tool);
  }
  return tool;
}

/** 주운 물건을 오른손에 쥐인다. 든 악세서리는 그동안 보이지 않는다. */
export function wield(fighter: Fighter, kind: ToolKind, layer: number): void {
  const tool = toolFor(fighter, kind, layer);
  for (const mount of [fighter.mounts.l, fighter.mounts.r]) {
    mount.clear();
    mount.quaternion.copy(mount.userData.base as THREE.Quaternion);
    // 늘어뜨려 드는 것은 손목이 돌아도 똑바로 서 있어야 한다
    mount.userData.upright = mount === fighter.mounts.r && (kind === 'spray' || kind === 'vest' || kind === 'mine');
  }
  fighter.mounts.r.add(tool);
}

/** 손에 든 것의 조각을 합쳐 적은 횟수로 그리게 한다. 늘어지는 사슬은 고리 하나를 여러 번 찍는 것으로 바꾼다. */
function lighten(weapon: THREE.Object3D): void {
  const r = weapon.userData.rope as Rope | undefined;
  if (!r) { fuse(weapon); return; }
  const first = r.links[0]!.part as THREE.Mesh;
  const chain = new THREE.InstancedMesh(first.geometry, first.material, r.links.length);
  chain.castShadow = true; chain.receiveShadow = true;
  chain.frustumCulled = false; // 고리가 움직여도 경계는 처음 자리로 계산된다
  for (const { part } of r.links) part.removeFromParent();
  fuse(r.end);
  fuse(weapon, (o) => o === r.end);
  weapon.add(chain);
  r.drawn = chain;
}

/** 인물이 든 악세서리를 바꾼다. layer 는 그 인물의 메시가 쓰는 레이어(1인칭 몸은 따로 그린다). eyes 는 그 인물의 눈으로 보는 몸인가. */
export function equip(fighter: Fighter, acc: AccessoryId, layer: number, eyes = false): void {
  // 한 번 만든 무기는 인물마다 두고 다시 든다. 판 도중에 새로 만들면 그 프레임이 끊긴다
  let pair = fighter.arsenal.get(acc);
  if (!pair) {
    pair = BUILD[acc]();
    for (const weapon of pair) {
      if (weapon) lighten(weapon);
      weapon?.traverse((o) => o.layers.set(layer));
      if (eyes && weapon?.userData.sized) weapon.scale.setScalar(1);
    }
    fighter.arsenal.set(acc, pair);
  }
  for (const [mount, weapon] of [[fighter.mounts.r, pair[0]], [fighter.mounts.l, pair[1]]] as const) {
    mount.clear();
    mount.quaternion.copy(mount.userData.base as THREE.Quaternion);
    mount.userData.upright = weapon?.userData.upright === true;
    if (weapon) mount.add(weapon);
  }
}

const parentTurn = new THREE.Quaternion(), wanted = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);
const origin = new THREE.Vector3(), straight = new THREE.Vector3(), pull = new THREE.Vector3(), spot = new THREE.Vector3(), ahead = new THREE.Vector3(), AXIS = new THREE.Vector3(0, 0, 1);

/** 늘어지는 부분을 한 프레임 움직인다. 끝점 하나만 물리로 움직이고 사슬은 손잡이에서 끝점까지의 곡선 위에 놓는다. */
function sway(weapon: THREE.Object3D, r: Rope, dt: number): void {
  weapon.updateWorldMatrix(true, false);
  origin.set(0, 0, r.from).applyMatrix4(weapon.matrixWorld);
  straight.set(0, 0, r.from + r.length).applyMatrix4(weapon.matrixWorld);
  if (!r.started || r.tip.distanceTo(straight) > r.length * 3) { r.tip.copy(straight); r.speed.set(0, 0, 0); r.started = true; }
  const step = Math.min(dt, 1 / 30);
  // 손잡이가 가리키는 쪽으로 당기는 힘 + 아래로 처지는 무게 + 감쇠
  pull.copy(straight).sub(r.tip).multiplyScalar(70).addScaledVector(r.speed, -7);
  pull.y -= 14;
  r.speed.addScaledVector(pull, step);
  r.tip.addScaledVector(r.speed, step);
  // 사슬은 늘어나지 않는다
  spot.copy(r.tip).sub(origin);
  const reach = spot.length();
  if (reach > r.length) { r.tip.copy(origin).addScaledVector(spot, r.length / reach); r.speed.addScaledVector(spot, -Math.max(0, r.speed.dot(spot)) / (reach * reach)); }
  // 손잡이 방향으로 뻗어 나가다 끝점 쪽으로 휘는 곡선
  ahead.copy(straight).sub(origin).multiplyScalar(r.bend).add(origin);
  const at = (f: number, out: THREE.Vector3) => {
    const a = (1 - f) * (1 - f), b = 2 * f * (1 - f), c = f * f;
    if (r.bend === 0) return out.copy(origin).lerp(r.tip, f);
    return out.set(a * origin.x + b * ahead.x + c * r.tip.x, a * origin.y + b * ahead.y + c * r.tip.y, a * origin.z + b * ahead.z + c * r.tip.z);
  };
  r.links.forEach(({ part, at: f }, i) => {
    weapon.worldToLocal(at(f, part.position));
    if (r.drawn) { part.updateMatrix(); r.drawn.setMatrixAt(i, part.matrix); }
  });
  if (r.drawn) r.drawn.instanceMatrix.needsUpdate = true;
  weapon.worldToLocal(at(r.endAt, r.end.position));
  // 끝에 달린 것은 늘어진 방향을 본다
  weapon.worldToLocal(at(Math.min(1, r.endAt + 0.05), spot));
  weapon.worldToLocal(at(Math.max(0, r.endAt - 0.05), pull));
  r.end.quaternion.setFromUnitVectors(AXIS, spot.sub(pull).normalize());
}

/**
 * 자세를 잡은 뒤 매 프레임 부른다.
 * 방패처럼 손목이 어떻게 돌든 몸 앞을 보고 서 있어야 하는 것을 바로 세우고(손에 그대로 붙여 두면 가드 자세에서는
 * 옆을 보고 내지를 때는 눕는다), 사슬처럼 늘어지는 것을 움직인다.
 */
export function settle(fighter: Fighter, yaw: number, dt: number): void {
  for (const mount of [fighter.mounts.l, fighter.mounts.r]) {
    if (!mount.parent) continue;
    if (mount.userData.upright) {
      mount.parent.getWorldQuaternion(parentTurn).invert();
      mount.quaternion.copy(parentTurn.multiply(wanted.setFromAxisAngle(UP, yaw)));
    }
    const weapon = mount.children[0];
    const r = weapon?.userData.rope as Rope | undefined;
    if (weapon && r) sway(weapon, r, dt);
  }
}

/** 악세서리를 전부 한 줄씩 늘어놓은 견본 (모양을 확인할 때). 무기는 +X 를 보게 눕힌다. */
export function weaponSheet(ids: AccessoryId[]): THREE.Group {
  const sheet = new THREE.Group();
  ids.forEach((id, i) => {
    const [right, left] = BUILD[id]();
    const item = right ?? left;
    if (!item) return;
    const holder = new THREE.Group();
    holder.add(item);
    holder.rotation.y = Math.PI / 2;
    // 길이가 제각각이라 가운데를 맞춰 세 줄로 놓는다
    const middle = new THREE.Box3().setFromObject(holder).getCenter(new THREE.Vector3());
    holder.position.set((i % 3) * 2.3 - 2.3 - middle.x, 1.1, Math.floor(i / 3) * 0.5 - 1.0 - middle.z);
    sheet.add(holder);
  });
  return sheet;
}
