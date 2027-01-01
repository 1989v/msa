// 도심 옥상의 앞뒤에 있는 넓은 건물 둘: 주차 옥상(side 1)과 공사 중인 건물(side -1). 충돌 상자는 shared 의 wide() 가 원본이다.
// 상자 순서: 건물, 널빤지, 가운데 옥상의 난간, 난간 다섯, 2층 바닥, 공중 통로, 위층의 바깥 난간, 기둥 넷, 컨테이너 둘, 낮은 엄폐물, 디딤, 계단 열 단.
import * as THREE from 'three/webgpu';
import type { Box } from '@amp/shared';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { boxMesh, coverMesh, placed, solid } from './build.ts';

export const WIDE = 29;

export interface Kit {
  roof: THREE.MeshStandardMaterial; concrete: THREE.MeshStandardMaterial; plate: THREE.MeshStandardMaterial; planks: THREE.MeshStandardMaterial;
  rust: THREE.MeshStandardMaterial; ribs: THREE.MeshStandardMaterial; stripes: THREE.Material;
  car: THREE.Object3D; bag: THREE.Object3D;
  building: (b: Box, wall: THREE.Material, tile: number) => void;
}

const mid = (b: Box): [x: number, z: number] => [(b.minX + b.maxX) / 2, (b.minZ + b.maxZ) / 2];

/** 두 점을 잇는 각진 막대. 비계와 크레인의 살을 만든다. */
function strut(from: THREE.Vector3, to: THREE.Vector3, thick: number, material: THREE.Material): THREE.Mesh {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(thick, thick, from.distanceTo(to)), material);
  mesh.position.copy(from).add(to).multiplyScalar(0.5);
  mesh.lookAt(to);
  return mesh;
}
const at = (x: number, y: number, z: number): THREE.Vector3 => new THREE.Vector3(x, y, z);

/** 조각들을 하나로 합쳐, 카메라와 내 몸 사이에 끼면 통째로 비치게 한다. */
function veil(parts: THREE.Mesh[], material: THREE.Material, cover: Box): THREE.Mesh {
  const own = material.clone();
  own.alphaHash = true;
  const mesh = new THREE.Mesh(mergeGeometries(parts.map((m) => { m.updateMatrix(); return m.geometry.applyMatrix4(m.matrix); })), own);
  mesh.receiveShadow = true;
  mesh.userData.cover = cover;
  return mesh;
}

/** 컨테이너: 골이 진 철판 몸통에 모서리 틀과 문의 잠금 봉. */
function container(b: Box, ribs: THREE.Material, frame: THREE.Material): THREE.Group {
  const group = new THREE.Group(), [cx, cz] = mid(b), w = b.maxX - b.minX, d = b.maxZ - b.minZ, h = b.maxY, t = 0.13;
  group.add(coverMesh(b, ribs, 1.94));
  const bars: THREE.Mesh[] = [];
  const bar = (x: number, y: number, z: number, bw: number, bh: number, bd: number): void => { const m = solid(bw, bh, bd, frame, 1); m.position.set(x, y, z); bars.push(m); };
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) bar(cx + sx * (w / 2 - t / 2 + 0.02), h / 2, cz + sz * (d / 2 - t / 2 + 0.02), t, h, t);
  for (const y of [t / 2, h - t / 2 + 0.005]) {
    for (const sz of [-1, 1]) bar(cx, y, cz + sz * (d / 2 - t / 2 + 0.02), w, t, t);
    for (const sx of [-1, 1]) bar(cx + sx * (w / 2 - t / 2 + 0.02), y, cz, t, t, d);
  }
  const long = w > d;
  for (const k of [-0.75, -0.3, 0.3, 0.75]) {
    if (long) bar(b.maxX + 0.03, h / 2, cz + k * (d / 2 - 0.2), 0.04, h - 0.3, 0.04);
    else bar(cx + k * (w / 2 - 0.2), h / 2, b.maxZ + 0.03, 0.04, h - 0.3, 0.04);
  }
  group.add(veil(bars, frame, b));
  return group;
}

/** 바닥에 칠한 주차선과 글자. */
function bays(): THREE.Group {
  const group = new THREE.Group();
  const paint = new THREE.MeshStandardMaterial({ color: 0xd9d4c4, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const line = (x: number, z: number, w: number, d: number): void => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), paint); m.rotation.x = -Math.PI / 2; m.position.set(x, 0.006, z); m.receiveShadow = true; group.add(m); };
  for (const x of [-7.6, -4.8, -2, 0.8, 3.6]) line(x, 18.2, 0.12, 4.8);
  line(-2, 15.8, 11.3, 0.12);
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const g = canvas.getContext('2d')!;
  g.fillStyle = '#fff'; g.font = '900 120px Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('P', 64, 70);
  const mark = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.9), new THREE.MeshStandardMaterial({ color: 0xd9d4c4, roughness: 0.8, alphaMap: new THREE.CanvasTexture(canvas), alphaTest: 0.5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  mark.rotation.x = -Math.PI / 2; mark.rotation.z = Math.PI; mark.position.set(-0.6, 0.006, 18.6); mark.receiveShadow = true;
  group.add(mark);
  return group;
}

/** 공사 중인 건물의 뒤쪽을 덮는 비계와 안전망. 난간 바깥이라 싸움에는 닿지 않지만, 난간 곁에 서면 카메라가 그 뒤로 나간다. */
function scaffold(b: Box): THREE.Group {
  const group = new THREE.Group(), tubes: THREE.Mesh[] = [], sheets: THREE.Mesh[] = [];
  const tube = new THREE.MeshStandardMaterial({ color: 0x8b8f94, metalness: 0.7, roughness: 0.45 });
  const net = new THREE.MeshStandardMaterial({ color: 0x1f6a4a, roughness: 0.95, side: THREE.DoubleSide });
  const z = b.minZ - 0.35, back = z - 0.9, top = 5.2, levels = [-4, -2, 0.1, 2.1, 4.1];
  const count = 10, step = (b.maxX - b.minX) / count;
  for (let i = 0; i <= count; i++) {
    const x = b.minX + i * step;
    for (const k of [z, back]) tubes.push(strut(at(x, -6, k), at(x, top, k), 0.05, tube));
    for (const y of levels) tubes.push(strut(at(x, y, z), at(x, y, back), 0.04, tube));
    if (i < count && i % 2 === 0) tubes.push(strut(at(x, 0.1, z), at(x + step, 2.1, z), 0.035, tube), strut(at(x + step, 2.1, z), at(x, 4.1, z), 0.035, tube));
  }
  for (const y of levels) for (const k of [z, back]) tubes.push(strut(at(b.minX, y + 0.9, k), at(b.maxX, y + 0.9, k), 0.04, tube), strut(at(b.minX, y, k), at(b.maxX, y, k), 0.04, tube));
  // 그물은 칸마다 조금씩 늘어져 있다
  for (let i = 0; i < count; i++) {
    if (i === 3 || i === 7) continue;
    const sheet = new THREE.PlaneGeometry(step, top + 6, 6, 6), p = sheet.attributes.position!;
    for (let k = 0; k < p.count; k++) p.setZ(k, -0.16 * Math.sin(((p.getX(k) / step) + 0.5) * Math.PI) * (1 + 0.4 * Math.sin(k * 1.7)));
    sheet.computeVertexNormals();
    const mesh = new THREE.Mesh(sheet, net);
    mesh.position.set(b.minX + (i + 0.5) * step, (top - 6) / 2, back - 0.04);
    sheets.push(mesh);
  }
  const reach: Box = { minX: b.minX, maxX: b.maxX, minY: -6, maxY: top, minZ: back - 0.25, maxZ: z };
  group.add(veil(tubes, tube, reach), veil(sheets, net, reach));
  return group;
}

/** 건물 모퉁이 밖에 선 타워 크레인. 어느 쪽이 공사장인지 멀리서도 보인다. */
function crane(x: number, z: number): THREE.Group {
  const group = new THREE.Group(), paint = new THREE.MeshStandardMaterial({ color: 0xc8921a, metalness: 0.3, roughness: 0.6 });
  const half = 0.8, step = 1.9, bottom = -20, high = 17;
  const corner = (k: number, y: number): THREE.Vector3 => at(x + half * [-1, 1, 1, -1][k % 4]!, y, z + half * [-1, -1, 1, 1][k % 4]!);
  for (let k = 0; k < 4; k++) group.add(strut(corner(k, bottom), corner(k, high), 0.16, paint));
  for (let y = bottom, n = 0; y < high - 0.1; y += step, n++) for (let k = 0; k < 4; k++) group.add(strut(corner(k, y), corner(k + 1, y), 0.07, paint), strut(corner(k + (n % 2), y), corner(k + 1 - (n % 2), y + step), 0.07, paint));
  // 팔은 싸우는 곳 위를 비스듬히 지난다
  const out = at(-0.86, 0, 0.5).normalize(), side = at(out.z, 0, -out.x).multiplyScalar(0.6), base = at(x, high, z);
  const on = (d: number, s: number, up: number): THREE.Vector3 => base.clone().addScaledVector(out, d).addScaledVector(side, s).setY(high + up);
  for (const s of [-1, 1]) group.add(strut(on(-9, s, 0), on(34, s, 0), 0.13, paint));
  group.add(strut(on(-9, 0, 1.2), on(34, 0, 0.9), 0.13, paint), strut(on(0, 0, 5), on(24, 0, 1), 0.06, paint), strut(on(0, 0, 5), on(-8, 0, 1.2), 0.06, paint));
  for (const s of [-1, 1]) group.add(strut(on(0, s, 0), on(0, 0, 5), 0.13, paint));
  for (let d = -9, n = 0; d < 34; d += 1.7, n++) for (const s of [-1, 1]) group.add(strut(on(d, s, 0), on(d + 0.85, 0, 1.1), 0.05, paint), strut(on(d + 0.85, 0, 1.1), on(d + 1.7, s, 0), 0.05, paint));
  const block = new THREE.Mesh(new THREE.BoxGeometry(2, 1.6, 1.4), new THREE.MeshStandardMaterial({ color: 0x6d6f70, roughness: 0.9 }));
  block.position.copy(on(-8, 0, -0.4)); block.lookAt(on(-20, 0, -0.4));
  const line = new THREE.MeshStandardMaterial({ color: 0x1b1c1e, roughness: 0.6 });
  group.add(block, strut(on(22, 0, 0), on(22, 0, -5), 0.04, line), strut(on(22, 0, -5), on(22, 0, -5.5), 0.3, paint));
  return group;
}

/** 아직 창을 달지 않은 층의 뚫린 자리. */
function openings(b: Box): THREE.InstancedMesh {
  const spots: [number, number, number, number][] = [], [cx, cz] = mid(b), w = b.maxX - b.minX, d = b.maxZ - b.minZ;
  for (const y of [-1.75, -4.6]) {
    for (let x = b.minX + 1.6; x < b.maxX - 1; x += 2.6) for (const s of [-1, 1]) spots.push([x, y, cz + s * (d / 2 + 0.01), 0]);
    for (let z = b.minZ + 1.6; z < b.maxZ - 1; z += 2.6) for (const s of [-1, 1]) spots.push([cx + s * (w / 2 + 0.01), y, z, Math.PI / 2]);
  }
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(2, 2.1, 0.04), new THREE.MeshStandardMaterial({ color: 0x0a0b0c, roughness: 1 }), spots.length), o = new THREE.Object3D();
  spots.forEach(([x, y, z, turn], i) => { o.position.set(x, y, z); o.rotation.y = turn; o.updateMatrix(); mesh.setMatrixAt(i, o.matrix); });
  return mesh;
}

export function buildAnnex(side: 1 | -1, boxes: Box[], kit: Kit): THREE.Group {
  const group = new THREE.Group(), parking = side > 0;
  const { concrete, plate, planks, rust, roof, stripes } = kit;
  const [house, plank, ...parts] = boxes as [Box, Box, ...Box[]];
  kit.building(house, concrete, 2.5);
  group.add(boxMesh(plank, planks, 1.2));
  for (const b of parts.slice(0, 6)) group.add(boxMesh(b, concrete, 2.5));
  const [deck, bridge, rail] = parts.slice(6, 9) as [Box, Box, Box];
  group.add(coverMesh(deck, parking ? roof : concrete, 3), coverMesh(bridge, plate, 1.5), coverMesh(rail, parking ? concrete : rust, 2.5));
  // 난간이 없는 가장자리는 빗금으로 알린다
  const edge = (x: number, z: number, w: number, d: number): void => { const m = solid(w, 0.02, d, stripes, 0.6); m.position.set(x * side, deck.maxY + 0.004, z * side); m.castShadow = false; group.add(m); };
  edge(-16.5, 11.2, 0.2, 10.4); edge(-10.5, 19.2, 0.2, 5.6); edge(-13.4, 16.5, 5.9, 0.2);
  for (const b of parts.slice(9, 13)) {
    group.add(boxMesh(b, concrete, 2));
    const [x, z] = mid(b), band = solid(0.54, 0.9, 0.54, stripes, 0.8);
    band.position.set(x, 0.5, z); band.castShadow = false;
    group.add(band);
  }

  const paint = (color: number): THREE.MeshStandardMaterial => { const m = kit.ribs.clone(); m.map = null; m.color.setHex(color); return m; };
  const frame = new THREE.MeshStandardMaterial({ color: parking ? 0x23303d : 0x3a2418, metalness: 0.4, roughness: 0.6 });
  const [first, second, low, block] = parts.slice(13, 17) as [Box, Box, Box, Box];
  group.add(container(first, paint(parking ? 0x1f4f86 : 0xa63a1e), frame), container(second, parking ? paint(0xb4642a) : kit.ribs, frame));

  const [lx, lz] = mid(low), [sx, sz] = mid(block);
  if (parking) {
    const car = placed(kit.car, lx, 0, lz, 0);
    car.scale.y = 0.92;
    group.add(car, boxMesh(block, planks, 1.2), bays());
  } else {
    // 받침목 위에 쌓은 목재와 시멘트 포대
    for (const k of [-1.6, 0, 1.6]) { const m = solid(1.8, 0.12, 0.14, planks, 1); m.position.set(lx, 0.06, lz + k); group.add(m); }
    for (let row = 0; row < 9; row++) for (let i = 0; i < 6; i++) {
      const long = 4.1 + ((row * 7 + i * 3) % 5) * 0.08, m = solid(0.29, 0.105, long, planks, 1.1);
      m.position.set(lx + (i - 2.5) * 0.305, 0.18 + row * 0.12, lz + ((row * 3 + i * 5) % 4 - 1.5) * 0.05);
      group.add(m);
    }
    const base = { ...block, maxY: 1.03 };
    group.add(boxMesh(base, planks, 1.2));
    for (let i = 0; i < 3; i++) for (let k = 0; k < 3; k++) group.add(placed(kit.bag.clone(), sx + (i - 1) * 0.66, 1.02, sz + (k - 1) * 0.5, 90 + ((i * 5 + k * 3) % 5 - 2) * 4));
    for (const [x, z, turn] of [[-1.2, 12.6, 20], [-0.5, 12.4, 75], [-16.9, 17.6, 10], [-16.4, 17.9, 60]] as const) group.add(placed(kit.bag.clone(), x * side, 0, z * side, turn));
    // 바깥 기둥 위로 솟은 철근
    for (const z of [16.75, 24.05]) for (let i = 0; i < 6; i++) group.add(strut(at((-18.3 + (i % 3) * 0.09) * side, 3.8, (z + Math.floor(i / 3) * 0.16) * side), at((-18.3 + (i % 3) * 0.1) * side, 5.1 + (i % 2) * 0.2, (z + Math.floor(i / 3) * 0.17) * side), 0.025, rust));
    group.add(scaffold(house), crane(house.maxX + 7, house.minZ - 3), openings(house));
  }
  for (const b of parts.slice(17)) group.add(b.maxY > 1.2 ? coverMesh(b, plate, 1.5) : boxMesh(b, plate, 1.5));
  return group;
}
