// 옥상 맵의 보이는 형상. 충돌 상자는 shared 의 맵 정의가 원본이고, 여기는 그 상자에 재질과 소품을 입힌다.
// 충돌이 없는 소품은 벽에 붙은 것만 둔다 — 길 한가운데 놓으면 몸이 그대로 통과한다.
import * as THREE from 'three/webgpu';
import { MAPS } from '@amp/shared';
import type { Box } from '@amp/shared';
import { loadProp, loadSurface } from './assets.ts';
import { boxMesh, buildCrate, coverMesh, fixAirconGrille, pick, placed, solid } from './build.ts';

export interface Rooftop { group: THREE.Group }

/** withItems 를 끄면 상자·드럼통을 놓지 않는다 — 게임에서는 규칙이 가진 물건을 따로 그린다. */
export async function buildRooftop(withItems = true): Promise<Rooftop> {
  const map = MAPS.rooftop;
  const group = new THREE.Group();
  const [roof, concrete, brick, plate, shutter, planks] = await Promise.all([
    loadSurface('concrete_floor_worn_001'), loadSurface('concrete_wall_008'), loadSurface('red_brick_03'),
    loadSurface('metal_plate'), loadSurface('painted_metal_shutter'), loadSurface('weathered_brown_planks'),
  ]);

  const [slab, ledge, unitA, unitB, block, ...roomBoxes] = map.boxes as [Box, Box, Box, Box, Box, ...Box[]];
  // 지붕 판: 윗면은 4m 마다 반복하는 바닥 재질, 옆·아랫면은 건물 외벽 콘크리트
  const slabMesh = boxMesh(slab, [concrete, concrete, roof, concrete, concrete, concrete], 2.5);
  const slabUv = slabMesh.geometry.attributes.uv!;
  for (let k = 8; k < 12; k++) slabUv.setXY(k, (slabUv.getX(k) * 2.5) / 4, (slabUv.getY(k) * 2.5) / 4);
  group.add(slabMesh);

  group.add(boxMesh(ledge, concrete, 2.5), boxMesh(block, concrete, 2.5));
  // 설비함: 옆은 루버, 위는 철판
  const housing = [shutter, shutter, plate, plate, shutter, shutter];
  group.add(boxMesh(unitA, housing, 2), boxMesh(unitB, housing, 2));
  for (const b of roomBoxes) group.add(coverMesh(b, b.part === 'roof' ? concrete : brick, b.part === 'roof' ? 2.5 : 1.0));

  if (withItems) {
    const crate = buildCrate(planks);
    for (const spot of map.crates) {
      const prop = crate.clone();
      prop.position.set(spot.x, spot.y, spot.z);
      prop.rotation.y = spot.x * 1.7;
      group.add(prop);
    }
  }
  const [barrel, aircon, pipes, powerBox, utilityBox, extinguisher] = await Promise.all([
    loadProp('Barrel_01'), loadProp('exterior_aircon_unit'), loadProp('modular_industrial_pipes_01'),
    loadProp('power_box_01'), loadProp('utility_box_02'), loadProp('korean_fire_extinguisher_01'),
  ]);
  if (withItems) for (const spot of map.barrels) group.add(placed(barrel.clone(), spot.x, spot.y, spot.z, spot.z * 130, 1.25));

  // 기계실 동쪽 벽(x = -6, 문은 z 4.1~5.9)에 붙는 것들
  const wallX = map.rooms[0]!.maxX;
  const unit = pick(aircon, 'exterior_aircon_unit_rusted');
  await fixAirconGrille(unit);
  group.add(placed(unit, wallX + 0.19, 1.35, 7.05, 90));
  group.add(placed(pipes.clone(), wallX + 0.16, 0, 3.05, 90));
  group.add(placed(powerBox.clone(), wallX + 0.2, 1.15, 6.25, 90));
  group.add(placed(extinguisher.clone(), wallX + 0.2, 0, 3.92, 60));
  // 턱 앞면(x = -6)에 기대 선 배전함
  group.add(placed(utilityBox.clone(), ledge.maxX + 0.22, 0, 0.9, 90));
  return { group };
}

export const PROP_IDS = [
  'exterior_aircon_unit', 'utility_box_01', 'utility_box_02', 'power_box_01', 'modular_industrial_pipes_01', 'Barrel_01',
  'wooden_crate_01', 'concrete_road_barrier', 'korean_fire_extinguisher_01', 'cardboard_box_01', 'old_tyre', 'plastic_monobloc_chair_01',
];

/** 받은 소품을 한 줄로 세워 크기와 생김새를 확인하는 견본. 각 소품의 크기를 콘솔에 남긴다. */
export async function buildPropSheet(withProps = true): Promise<THREE.Group> {
  const group = new THREE.Group();
  const floor = await loadSurface('concrete_floor_worn_001');
  const ground = solid(40, 0.2, 14, floor, 4);
  ground.position.set(0, -0.1, 0);
  group.add(ground);
  if (!withProps) return group;
  let x = -8;
  for (const id of PROP_IDS) {
    const prop = await loadProp(id);
    const size = new THREE.Box3().setFromObject(prop).getSize(new THREE.Vector3());
    console.log(`prop ${id} size=${size.x.toFixed(2)}x${size.y.toFixed(2)}x${size.z.toFixed(2)}`);
    group.add(placed(prop, x + size.x / 2, 0, 0));
    x += size.x + 0.5;
  }
  return group;
}
