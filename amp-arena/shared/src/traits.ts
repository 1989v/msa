// 악세서리의 특성. 맞히거나 막았을 때 그 악세서리만 하는 일이다.
// 어느 악세서리가 무엇을 얼마나 하는지는 규칙(rules.ts 의 traits)이 정한다. 비어 있으면 아무 일도 없다.
import { ACCESSORIES, ACCESSORY_IDS, type AccessoryId } from './accessories.ts';
import type { MoveId } from './moves.ts';
import { SUPERS } from './supers.ts';

export interface Trait {
  /** 강공과 기술에 맞으면 불이 붙는다: 붙어 있는 틱, 체력이 주는 간격(틱), 한 번에 주는 피해. 이것만으로 쓰러지지는 않는다. */
  burn?: { ticks: number; every: number; damage: number };
  /** 탄이 터진 자리에서 이 거리(m) 안의 다른 상대도 이 비율의 피해로 함께 맞는다. */
  splash?: { radius: number; mult: number };
  /** 강공과 기술에 맞으면 이만큼(틱) 이 비율로 느려진다. */
  slow?: { ticks: number; mult: number };
  /** 강공과 기술에 맞으면 이만큼(틱) 달리지도 뛰지도 못한다. */
  bind?: number;
  /** 가드를 깎는 정도에 곱한다. */
  guardDrain?: number;
  /** 막아도 이 비율의 피해가 들어간다. 이것만으로 쓰러지지는 않는다. */
  chip?: number;
  /** 기술에 맞은 상대는 이만큼(틱) 누구에게 맞든 이 비율로 더 아프다. */
  open?: { ticks: number; mult: number };
  /** 등 뒤에서 치면 곱하는 피해. */
  back?: number;
  /** 맞힐 때마다 한 칸씩 쌓여 피해가 step 만큼 는다. max 칸까지이고, ticks 동안 못 맞히면 사라진다. */
  heat?: { step: number; max: number; ticks: number };
  /** 약공과 강공을 맞힐 때마다 기술 대기 시간이 이만큼(틱) 준다. */
  refund?: number;
  /** 이 거리(m)보다 떨어져 맞히면 곱하는 피해. */
  tip?: { from: number; mult: number };
  /** 막으면 때린 쪽이 이만큼(틱) 굳는다. 날아온 탄은 아니다. */
  repel?: number;
  /** 막은 탄이 쏜 사람에게 되돌아간다. */
  reflect?: boolean;
  /** 던진 것이 되돌아오며 이 비율의 피해로 한 번 더 친다. */
  comeback?: number;
  /** 기술을 쓰면 탄이 다시 찬다. */
  refill?: boolean;
}

/** 그 동작이 어느 악세서리의 것인가. 던져 놓고 악세서리를 바꿔 들어도 탄은 던질 때의 것으로 친다. */
export const MOVE_OWNER: Partial<Record<string, { acc: AccessoryId; kind: 'light' | 'heavy' | 'special' }>> = {};
for (const acc of ACCESSORY_IDS) {
  if (acc === 'none') continue;
  const { combo, heavy, special } = ACCESSORIES[acc];
  for (const id of combo) MOVE_OWNER[id] = { acc, kind: 'light' };
  for (const id of heavy) MOVE_OWNER[id] = { acc, kind: 'heavy' };
  MOVE_OWNER[special] = { acc, kind: 'special' };
  MOVE_OWNER[SUPERS[acc]] = { acc, kind: 'special' };
}

export type TraitMap = Partial<Record<AccessoryId, Trait>>;
export const ownerOf = (move: MoveId | string): { acc: AccessoryId; kind: 'light' | 'heavy' | 'special' } | undefined => MOVE_OWNER[move];
