// 도심 옥상의 보이는 형상. 충돌 상자는 shared 의 맵 정의가 원본이다.
// 상자 순서: 가운데 옥상, 무대, 서쪽 절반 스무 개, 동쪽 절반 스무 개, 방 둘의 벽과 지붕, 앞뒤의 넓은 건물 둘(annex.ts).
// 절반의 순서: 건물, 널빤지, 난간 다섯(바깥 둘·끝 둘·지붕), 가운데 옥상의 난간, 설비함, 옥탑, 계단 열 단.
import * as THREE from 'three/webgpu';
import { MAPS } from '@amp/shared';
import type { Box } from '@amp/shared';
import { loadProp, loadSurface } from './assets.ts';
import { WIDE, buildAnnex } from './annex.ts';
import { boxMesh, coverMesh, fixAirconGrille, onWall, pick, placed } from './build.ts';

const HALF = 20;
/** 간판을 세우는 자리. 난간 곁에 선 사람의 뒤로 물러난 카메라(4.9m)보다 밖이라야 기둥이 화면을 가리지 않는다. */
const SIGN_X = 24.5, SIGN_Z = 31.5;

/** 노랑·검정 빗금. 무대 가장자리와 환풍구 테두리에 두른다. */
function hazard(): THREE.MeshStandardMaterial {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 64;
  const g = canvas.getContext('2d')!;
  g.fillStyle = '#c99a17'; g.fillRect(0, 0, 64, 64);
  g.fillStyle = '#191817';
  for (const x of [-64, 0, 64]) { g.beginPath(); g.moveTo(x, 64); g.lineTo(x + 32, 64); g.lineTo(x + 96, 0); g.lineTo(x + 64, 0); g.fill(); }
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  return new THREE.MeshStandardMaterial({ map, roughness: 0.7 });
}

/** 옥상 아래 외벽의 창. 불 켜진 창이 드문드문 섞인다. 한 번에 그리도록 두 무리로 묶는다. */
function windows(buildings: Box[]): THREE.Group {
  const dark = new THREE.MeshStandardMaterial({ color: 0x0c1116, metalness: 0.2, roughness: 0.12 });
  const lit = new THREE.MeshStandardMaterial({ color: 0x201a10, roughness: 0.3, emissive: 0xffc27a, emissiveIntensity: 1.6 });
  const spots: [number, number, number, number][] = [];
  for (const b of buildings) {
    const w = b.maxX - b.minX, d = b.maxZ - b.minZ, cx = (b.minX + b.maxX) / 2, cz = (b.minZ + b.maxZ) / 2;
    for (const y of [-1.9, -4.5]) {
      for (let i = 1; i < d / 2; i++) for (const s of [-1, 1]) spots.push([cx + s * (w / 2 + 0.01), y, b.minZ + i * 2, Math.PI / 2]);
      for (let i = 1; i < w / 2; i++) for (const s of [-1, 1]) spots.push([b.minX + i * 2, y, cz + s * (d / 2 + 0.01), 0]);
    }
  }
  const group = new THREE.Group(), pane = new THREE.BoxGeometry(1.1, 1.4, 0.06), at = new THREE.Object3D();
  for (const [material, mine] of [[dark, spots.filter((_, i) => i % 5 !== 2)], [lit, spots.filter((_, i) => i % 5 === 2)]] as const) {
    const mesh = new THREE.InstancedMesh(pane, material, mine.length);
    mine.forEach(([x, y, z, turn], i) => { at.position.set(x, y, z); at.rotation.y = turn; at.updateMatrix(); mesh.setMatrixAt(i, at.matrix); });
    group.add(mesh);
  }
  return group;
}

/** 건물 바깥에 선 네온 간판. 어느 쪽을 보고 있는지 멀리서도 알게 양쪽의 글자와 색이 다르다. */
function sign(text: string, color: string): THREE.Group {
  const width = 9, height = 2.6;
  const canvas = document.createElement('canvas');
  canvas.width = 1152; canvas.height = 333;
  const g = canvas.getContext('2d')!;
  g.fillStyle = '#000'; g.fillRect(0, 0, 1152, 333);
  g.font = '900 250px "Arial Black", "Helvetica Neue", Arial, sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.strokeStyle = color; g.lineWidth = 15;
  g.strokeText(text, 576, 178, 1080);
  g.strokeStyle = '#fff'; g.lineWidth = 4;
  g.strokeText(text, 576, 178, 1080);
  g.strokeStyle = color; g.lineWidth = 8;
  g.strokeRect(14, 14, 1124, 305);
  const glow = new THREE.CanvasTexture(canvas);
  glow.colorSpace = THREE.SRGBColorSpace;
  const frame = new THREE.MeshStandardMaterial({ color: 0x23262b, metalness: 0.7, roughness: 0.5 });
  const group = new THREE.Group();
  const board = new THREE.Mesh(new THREE.BoxGeometry(width, height, 0.18), [frame, frame, frame, frame, new THREE.MeshStandardMaterial({ color: 0x101216, roughness: 0.6, emissive: 0xffffff, emissiveMap: glow, emissiveIntensity: 3 }), frame]);
  group.add(board);
  for (const x of [-3.2, 0, 3.2]) {
    const post = new THREE.Mesh(new THREE.BoxGeometry(0.16, 12, 0.16), frame);
    post.position.set(x, -4.7, -0.17);
    group.add(post);
  }
  return group;
}

/** 밟으면 튀어 오르는 환풍구. 날개는 이름이 fan 이고 main 이 매 프레임 돌린다. */
function vent(radius: number, stripes: THREE.Material): THREE.Group {
  const metal = new THREE.MeshStandardMaterial({ color: 0x3a3f45, metalness: 0.85, roughness: 0.45 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x050506, roughness: 1 });
  const group = new THREE.Group();
  const flat = (geometry: THREE.BufferGeometry, material: THREE.Material, y: number): THREE.Mesh => {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.rotation.x = -Math.PI / 2; mesh.position.y = y; mesh.receiveShadow = true;
    group.add(mesh);
    return mesh;
  };
  flat(new THREE.CircleGeometry(radius, 40), dark, 0.012);
  flat(new THREE.RingGeometry(radius, radius + 0.2, 40), stripes, 0.014);
  const fan = new THREE.Group();
  fan.name = 'fan';
  for (let i = 0; i < 5; i++) {
    const blade = new THREE.Mesh(new THREE.BoxGeometry(radius * 0.86, 0.012, 0.24), metal);
    blade.position.x = radius * 0.47;
    const arm = new THREE.Group();
    arm.rotation.y = (i / 5) * Math.PI * 2;
    arm.add(blade);
    fan.add(arm);
  }
  fan.position.y = 0.025;
  group.add(fan);
  for (const r of [0.35, 0.68, 1]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(radius * r, 0.014, 6, 40), metal);
    ring.rotation.x = Math.PI / 2; ring.position.y = 0.05;
    group.add(ring);
  }
  for (const turn of [0, 45, 90, 135]) {
    const bar = new THREE.Mesh(new THREE.BoxGeometry(radius * 2, 0.02, 0.02), metal);
    bar.rotation.y = THREE.MathUtils.degToRad(turn); bar.position.y = 0.05;
    group.add(bar);
  }
  return group;
}

export async function buildDowntown(): Promise<THREE.Group> {
  const map = MAPS.downtown;
  const group = new THREE.Group();
  const [roof, concrete, brick, plate, shutter, planks, rust, ribs, aircon, pipes, extinguisher, gate, car, bag] = await Promise.all([
    loadSurface('concrete_floor_worn_001'), loadSurface('concrete_wall_008'), loadSurface('red_brick_03'),
    loadSurface('metal_plate'), loadSurface('painted_metal_shutter'), loadSurface('weathered_brown_planks'), loadSurface('rusty_metal_02'), loadSurface('container_side'),
    loadProp('exterior_aircon_unit'), loadProp('modular_industrial_pipes_01'), loadProp('korean_fire_extinguisher_01'), loadProp('rollershutter_door'),
    loadProp('covered_car'), loadProp('cement_bag'),
  ]);
  const stripes = hazard();
  /** 건물: 윗면은 4m 마다 반복하는 바닥 재질, 옆·아랫면은 외벽. */
  const building = (b: Box, wall: THREE.Material, tile: number): void => {
    const mesh = boxMesh(b, [wall, wall, roof, wall, wall, wall], tile);
    const uv = mesh.geometry.attributes.uv!;
    for (let k = 8; k < 12; k++) uv.setXY(k, (uv.getX(k) * tile) / 4, (uv.getY(k) * tile) / 4);
    group.add(mesh);
  };

  const [center, stage] = map.boxes as [Box, Box, ...Box[]];
  building(center, concrete, 2.5);
  group.add(boxMesh(stage, [stripes, stripes, plate, plate, stripes, stripes], 1.2));

  const unit = pick(aircon, 'exterior_aircon_unit_rusted');
  await fixAirconGrille(unit);
  for (const [index, side] of [[0, 1], [1, -1]] as const) {
    // side 1 이 서쪽. 서쪽은 붉은 벽돌, 동쪽은 콘크리트라 어느 건물인지 벽만 보고 안다
    const wall = side > 0 ? brick : concrete, wallTile = side > 0 ? 1 : 2.5, trim = side > 0 ? concrete : rust;
    const [house, plank, ...parts] = map.boxes.slice(2 + index * HALF, 2 + (index + 1) * HALF) as [Box, Box, ...Box[]];
    building(house, wall, wallTile);
    group.add(boxMesh(plank, planks, 1.2));
    parts.forEach((b, i) => {
      if (i === 6) group.add(boxMesh(b, [shutter, shutter, plate, plate, shutter, shutter], 2));                       // 설비함
      else if (i === 7) group.add(coverMesh(b, trim, side > 0 ? 2.5 : 2));                                              // 옥탑
      else if (i > 7) group.add(b.maxY > 1.2 ? coverMesh(b, plate, 1.5) : boxMesh(b, plate, 1.5));                      // 계단
      else group.add(b.minY > 0 ? coverMesh(b, concrete, 2.5) : boxMesh(b, concrete, 2.5));                             // 난간
    });

    const room = map.rooms[index]!;
    for (const b of map.boxes.slice(2 + HALF * 2).filter((q) => q.room === index)) group.add(coverMesh(b, b.part === 'roof' ? roof : wall, b.part === 'roof' ? 3 : wallTile));

    // 방의 문 쪽 벽에 붙는 것들
    const face = side > 0 ? room.maxX : room.minX, turn = side > 0 ? 90 : -90, door = room.door.center;
    group.add(onWall(placed(unit.clone(), face + side * 0.19, 1.45, door + side * 4.4, turn), index));
    group.add(onWall(placed(pipes.clone(), face + side * 0.16, 0, door - side * 1.75, turn), index));
    group.add(placed(extinguisher.clone(), face + side * 0.2, 0, door + side * 1.2, side > 0 ? 60 : -120));

    // 옥탑의 가운데 쪽 면에 셔터 문
    const tower = parts[7]!, leaf = pick(gate, side > 0 ? 'rollershutter_door' : 'rollershutter_door_graffiti');
    group.add(placed(leaf, (tower.minX + tower.maxX) / 2, 0, side > 0 ? tower.maxZ + 0.12 : tower.minZ - 0.12, side > 0 ? 0 : 180, 0.85));

    const board = side > 0 ? sign('AMP', '#19e0c8') : sign('ARENA', '#ff7a2a');
    board.position.set(-side * SIGN_X, 6.4, side * 0.5);
    board.rotation.y = (side * Math.PI) / 2;
    group.add(board);
  }
  const wide = map.boxes.slice(2 + HALF * 2).filter((b) => b.room === undefined);
  for (const [index, side] of [[0, 1], [1, -1]] as const) {
    group.add(buildAnnex(side, wide.slice(index * WIDE, (index + 1) * WIDE), { roof, concrete, plate, planks, rust, ribs, stripes, car, bag, building }));
  }
  for (const pad of map.pads) {
    const fan = vent(pad.r, stripes);
    fan.position.set(pad.x, pad.y, pad.z);
    group.add(fan);
  }
  const parking = sign('PARKING', '#58a8ff');
  parking.position.set(-3, 6.8, SIGN_Z);
  parking.rotation.y = Math.PI;
  group.add(parking);
  group.add(windows([center, map.boxes[2]!, map.boxes[2 + HALF]!, wide[0]!]));
  return group;
}
