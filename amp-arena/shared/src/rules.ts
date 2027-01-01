// 게임마다 달리 쓸 수 있는 규칙. 기본값은 기존 아레나의 동작 그대로다.
// 바꾸려면 시작할 때 한 번 tuneRules 를 부른다. 같은 판에 들어온 사람은 모두 같은 값을 써야 한다.
import * as C from './constants.ts';
import { DROP_BOMB, DROP_HEART } from './items.ts';
import type { ItemKind } from './items.ts';
import type { MoveId } from './moves.ts';
import type { StyleId } from './styles.ts';
import type { TraitMap } from './traits.ts';

export interface Rules {
  /** 체력에 곱한다. 체력약이 채우는 양도 같이 는다. 크면 오래 싸운다. */
  health: number;
  /** 떨어졌을 때 잃는 체력(최대 체력의 비율). 남은 체력이 더 많으면 탈락하지 않고 다른 자리로 돌아온다. 0 이면 떨어지는 즉시 탈락이다. */
  fallCost: number;
  /** 같은 사람에게 잇달아 맞으면 네 번째부터 밀리고 날아가는 빠르기에 곱한다. 다른 사람에게 맞기 전까지 풀리지 않는다. */
  consecKnock: number;
  /** 넘어져 누워 있는 틱과 일어나는 틱. */
  downTicks: number;
  getupTicks: number;
  /** 누운 지 이만큼(틱) 지나면 점프나 공격 키로 바로 일어난다. 0 이면 못 한다. */
  quickRiseAfter: number;
  /** 일어난 뒤 맞지 않는 틱. 스스로 공격하면 풀린다. */
  getupInvuln: number;
  /** 뛰는 중에 띄우지 않는 공격을 맞으면 넘어지지 않고 움찔하기만 한다. */
  airFlinch: boolean;
  /**
   * 버티기. 짧은 사이에 받은 피해가 이만큼 쌓여야 띄우는 공격에 넘어진다. 모자라면 크게 휘청이기만 한다. 0 이면 언제나 넘어진다.
   * 기술·공중 공격·가드를 부수는 공격·폭발은 이것과 상관없이 넘어뜨린다.
   */
  poise: number;
  /** 공격하는 동안 걷는 빠르기의 비율. 0 이면 발이 멈춘다. */
  attackMove: number;
  /** 시선을 따로 보내지 않는 사람이 칠 때, 정면에서 이 각(도) 안의 가까운 상대 쪽으로 돌려 준다. 봇은 언제나 30도다. */
  assistDeg: number;
  /** 봇이 상대를 고를 때, 그 상대 곁에 이미 붙어 있는 사람 하나를 이만큼(m) 더 먼 것으로 친다. 0 이면 가장 가까운 사람에게 몰린다. */
  botCrowd: number;
  /** 봇이 한 번 몰아친 뒤 다시 칠 때까지 쉬는 틱. 그동안 상대 옆을 돈다. 0 이면 쉬지 않는다. */
  botRest: number;
  /** 막은 뒤 반격 키를 받는 틱. */
  counterWindow: number;
  /**
   * 반격기를 본격적으로 쓴다: 반격하는 동안 맞지 않고, 맞히면 반드시 넘어뜨리고,
   * 약공 키는 빠른 반격, 강공 키는 직업·악세서리의 마무리 기술로 반격한다. 끄면 두 키 모두 같은 반격이다.
   */
  counterMaster: boolean;
  /** 반격할 때마다 쓰는 체력. 1 밑으로는 내려가지 않는다. */
  counterCost: number;
  /** 가드를 올리는 순간 이 거리(m) 안에서 가장 가까운 상대 쪽으로 돌아선다. 시선을 따로 보내는 사람과 봇은 아니다. 0 이면 돌아서지 않는다. */
  guardFace: number;
  /** 봇이 막은 뒤 한 틱마다 반격할 확률. */
  botCounter: number;
  /**
   * 두 키를 같이 눌러 막거나 기술을 쓰는 조작을 위한 값. 먼저 닿은 키의 공격이 시작된 지 이만큼(틱) 안이고 아직 아무도 맞지 않았으면
   * 가드·기술·점프 입력에 그 공격을 거두고 바로 넘어간다. 0 이면 시작한 공격은 끝까지 나간다.
   */
  chordTicks: number;
  /**
   * 물건을 쥐고 쓴다: 약공 키는 쓰기, 강공 키는 던지기로 나뉘고, 쥐고 쓰는 물건은 든 채로 달리고 막고 뛸 수 있고, 봇도 주워 쓴다.
   * 끄면 약공 키가 던지기이고 강공 키는 아무 일도 하지 않는다.
   */
  itemKeys: boolean;
  /** 상자를 부쉈을 때 나오는 물건과 그 확률. 남는 확률만큼은 아무것도 나오지 않는다. */
  crateDrops: [ItemKind, number][];
  /** 직업이 따로 쓰는 공중 약공·강공. 한 번 뛰어 두 번까지 치고, 맞히면 동작이 끝나기 전에 다음 공격으로 넘어간다. 없는 직업은 공통 공중 공격을 쓴다. */
  air: Partial<Record<StyleId, { light: MoveId; heavy: MoveId }>>;
  /** 악세서리마다 맞히거나 막았을 때 더 하는 일 (traits.ts). 적지 않은 악세서리는 아무 일도 하지 않는다. */
  traits: TraitMap;
  /**
   * 모아 치기: 강공 키를 누르고 있으면 휘두르기 직전에 멈춰 힘을 모으고, 떼면 나간다. ticks 를 다 채우면 막을 수 없고 반드시 넘어뜨린다.
   * hold 는 다 모은 뒤 더 버틸 수 있는 틱, mult 는 곱하는 피해다. 여러 발을 쏘는 강공은 extra 만큼 더 쏘고,
   * 한 사람은 그 가운데 한 발에만 맞는 대신 fanMult 를 곱한다. launchH·launchV 는 원래 띄우지 않는 강공이 띄우는 속도다. null 이면 모으지 못한다.
   */
  charge: { ticks: number; hold: number; mult: number; extra: number; fanMult: number; launchH: number; launchV: number } | null;
  /** 한 번에 여러 발을 쏘는 동작에서, 같이 나간 탄 가운데 한 사람은 한 발에만 맞는다. 끄면 붙어서 쏠 때 여러 발이 한꺼번에 박힌다. */
  volleyOnce: boolean;
  /** 필살기 게이지(supers.ts). 준 피해와 받은 피해 1 마다 차는 양이고, 100 이 되면 기술 키로 필살기를 쓴다. null 이면 차지 않는다. */
  power: { deal: number; take: number } | null;
}

export const RULES: Rules = { health: 1, fallCost: 0, consecKnock: 1.5, downTicks: C.DOWN_TICKS, getupTicks: C.GETUP_TICKS, quickRiseAfter: 0, getupInvuln: 0, airFlinch: false, poise: 0, attackMove: 0, assistDeg: 30, botCrowd: 0, botRest: 0, counterWindow: C.COUNTER_WINDOW_TICKS, counterMaster: false, counterCost: 0, guardFace: 0, botCounter: 0.5, chordTicks: 0, itemKeys: false, crateDrops: [['heart', DROP_HEART], ['bomb', DROP_BOMB]], air: {}, traits: {}, charge: null, volleyOnce: false, power: null };

/** 버티기에 쌓인 피해는 이만큼(틱) 맞지 않으면 사라진다. */
export const POISE_MEMORY = 120;
/** 버텨 낸 띄우기의 경직(틱)과 밀림(m/s). */
export const POISE_STAGGER = { hitstun: 24, push: 4.5 };

export function tuneRules(patch: Partial<Rules>): void { Object.assign(RULES, patch); }
