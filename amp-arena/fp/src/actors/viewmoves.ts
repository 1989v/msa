// 1인칭에서 동작이 어떻게 보이는가.
// 자세 표(옆에서 본 관절 각)는 남이 보는 몸에 맞춘 것이라, 내 눈에는 어떤 동작이든 주먹 하나가 화면 가운데로
// 나가는 것으로만 보이고 발차기는 아예 화면에 들어오지 않는다. 그래서 동작마다 두 손과 차는 발이 화면 어디를
// 지나는지, 고개가 어떻게 움직이는지를 여기에 따로 적는다.
import { MOVES } from '@amp/shared';
import type { MoveId, PState } from '@amp/shared';
import { MOVE_POSES, STRIKE_HOLD } from '../../../client/src/game/poses.ts';
import type { PoseId } from '../../../client/src/game/poses.ts';

/** 눈에서 [오른쪽, 위, 앞] m. */
type Spot = readonly [number, number, number];

interface Key {
  /** 오른손·왼손. 적지 않으면 쉬는 자리. 앞이 팔 길이보다 멀면 그쪽으로 끝까지 뻗는다. */
  r?: Spot;
  l?: Spot;
  /** 차는 발(오른발). 적지 않으면 다리는 자세 표를 따른다. */
  foot?: Spot;
  /** 고개 [끄덕임(+가 위), 돌림(+가 왼쪽), 기울임] 도. */
  head?: Spot;
  /** 몸을 앞으로 내미는 거리 m. */
  push?: number;
}

const LONG = 1.25; // 다리보다 먼 자리. 다리는 그쪽으로 끝까지 뻗는다
const REST_R: Spot = [0.2, -0.23, 0.27];
const REST_L: Spot = [-0.17, -0.23, 0.34];
/** 긴 무기를 들었을 때 쉬는 오른손. 더 낮고 바깥에 둬서 자루가 화면 가운데가 아니라 오른쪽 가장자리로 올라가게 한다. */
const REST_LONG: Spot = [0.36, -0.34, 0.3];
const GUARD: Key = { r: [0.12, -0.1, 0.24], l: [-0.1, -0.1, 0.28] };
/** 물건을 머리 위로 들었을 때. */
const CARRY: Key = { r: [0.27, 0.2, 0.42], l: [-0.27, 0.2, 0.42] };
/** 맞거나 넘어졌을 때. 손이 화면에서 사라지면 몸이 어떻게 됐는지 알 수 없다. */
const FLINCH: Key = { r: [0.27, -0.13, 0.3], l: [-0.25, -0.13, 0.34], push: -0.05 };
const FLUNG: Key = { r: [0.42, -0.06, 0.46], l: [-0.42, -0.06, 0.46] };
const PROPPED: Key = { r: [0.38, -0.3, 0.36], l: [-0.36, -0.3, 0.4] };
const RISING: Key = { r: [0.26, -0.33, 0.42], l: [-0.24, -0.3, 0.42], head: [-4, 0, 0] };
/** 뛰어오른 동안. */
const AIR: Key = { r: [0.3, -0.17, 0.32], l: [-0.28, -0.17, 0.36] };
const LIMP: Partial<Record<PState, Key>> = { hitstun: FLINCH, stun: FLINCH, launched: FLUNG, thrown: FLUNG, held: FLUNG, down: PROPPED, dead: PROPPED, getup: RISING, roll: RISING, jump: AIR, fall: AIR };
/** 발을 쓰는 동안 두 손은 균형을 잡느라 조금 벌어진다. */
const BALANCE_R: Spot = [0.3, -0.25, 0.3], BALANCE_L: Spot = [-0.26, -0.25, 0.34];

/** 왼손으로 치는 동작은 오른손 동작을 좌우로 뒤집어 만든다. */
function flip(key: Key): Key {
  const side = (s?: Spot): Spot | undefined => (s ? [-s[0], s[1], s[2]] : undefined);
  return { r: side(key.l) ?? [-REST_L[0], REST_L[1], REST_L[2]], l: side(key.r) ?? [-REST_R[0], REST_R[1], REST_R[2]], head: key.head ? [key.head[0], -key.head[1], -key.head[2]] : undefined, push: key.push };
}

// 주먹은 화면 가운데(조준점) 바로 아래로 나간다. 어깨가 눈보다 낮아서 손을 눈높이 가까이 올려 뻗어야 그렇게 보인다
const jabWind: Key = { r: [0.25, -0.2, 0.15], head: [0, -1, 0], push: -0.02 };
const jab: Key = { r: [0.02, 0.02, 0.7], head: [0, 2, -1], push: 0.06 };
const hookWind: Key = { r: [0.48, -0.12, 0.2], head: [0, -5, 2] };
const hook: Key = { r: [-0.17, -0.06, 0.46], head: [0, 7, -3], push: 0.05 };

const KEYS: Partial<Record<PoseId, Key>> = {
  // 주먹
  jabWind, jab,
  straightWind: { ...flip(jabWind), head: [0, 2, 0], push: -0.03 },
  straight: { l: [-0.02, 0.03, 0.72], head: [-1, -3.5, 1.5], push: 0.11 },
  hookWind, hook,
  hook2Wind: flip(hookWind), hook2: flip(hook),
  elbowWind: { r: [0.24, -0.16, 0.26], head: [4, -4, 2] },
  elbow: { r: [-0.03, 0.02, 0.4], l: [-0.3, -0.3, 0.3], head: [-9, 6, -3], push: 0.12 },
  uppercutWind: { r: [0.2, -0.52, 0.3], head: [-6, 0, 0] },
  uppercut: { r: [0.05, 0.19, 0.5], head: [9, 0, -2], push: 0.06 },
  headbuttWind: { r: [0.34, -0.38, 0.2], l: [-0.34, -0.38, 0.2], head: [10, 0, 0], push: -0.08 },
  headbutt: { r: [0.34, -0.38, 0.2], l: [-0.34, -0.38, 0.2], head: [-13, 0, 0], push: 0.34 },
  // 휘두르기 · 찌르기 · 내려치기 (무기)
  swingWind: { r: [0.37, 0.28, 0.25], l: [-0.16, -0.24, 0.3], head: [4, -4, 3] },
  swing: { r: [-0.21, -0.3, 0.62], head: [-7, 5, -4], push: 0.08 },
  swing2Wind: { r: [-0.35, -0.14, 0.3], head: [0, 6, -2] },
  swing2: { r: [0.41, -0.04, 0.6], head: [-1, -7, 3], push: 0.08 },
  thrustWind: { r: [0.25, -0.26, 0.08], l: [-0.1, -0.2, 0.34], head: [0, -2, 0], push: -0.04 },
  thrust: { r: [0.05, -0.01, 0.72], l: [-0.08, -0.14, 0.5], head: [-1, 2, 0], push: 0.14 },
  slamWind: { r: [0.16, 0.37, 0.3], l: [-0.16, 0.37, 0.3], head: [9, 0, 0], push: -0.03 },
  slam: { r: [0.12, -0.28, 0.6], l: [-0.12, -0.28, 0.6], head: [-16, 0, 0], push: 0.1 },
  bashWind: { l: [-0.2, -0.2, 0.15], head: [0, 3, 0] },
  bash: { l: [-0.03, -0.01, 0.66], head: [-1, -3, 0], push: 0.12 },
  shoot: { r: [0.07, -0.02, 0.66], head: [1, 0, 0] },
  throw: { r: [0.22, 0.12, 0.6], l: [-0.22, 0.12, 0.6], head: [-4, 0, 0], push: 0.08 },
  // 주운 것을 마시고, 입고, 바닥에 놓는다
  drink: { r: [0.04, -0.09, 0.22], head: [11, 0, 0] },
  wear: { r: [0.14, -0.24, 0.22], l: [-0.14, -0.24, 0.22], head: [-9, 0, 0] },
  place: { r: [0.1, -0.5, 0.46], head: [-24, 0, 0], push: 0.1 },
  // 몸으로 미는 것
  tackle: { r: [0.2, -0.2, 0.5], l: [-0.2, -0.2, 0.5], head: [-8, 0, 0], push: 0.16 },
  grab: { r: [0.17, -0.1, 0.6], l: [-0.17, -0.1, 0.6], push: 0.08 },
  roll: { r: [0.2, -0.36, 0.2], l: [-0.2, -0.36, 0.2], head: [-10, 0, 0] },
  // 발차기: 고개를 숙여 다리가 화면에 들어오게 한다
  roundWind: { r: BALANCE_R, l: BALANCE_L, foot: [0.44, -0.5, 0.3], head: [-10, -6, 3] },
  roundhouse: { r: BALANCE_R, l: BALANCE_L, foot: [-0.12, 0, LONG], head: [-18, 8, -5], push: 0.04 },
  kickHigh: { r: BALANCE_R, l: BALANCE_L, foot: [-0.03, 0.3, LONG], head: [-11, 6, -6], push: -0.04 },
  knee: { r: [0.16, -0.16, 0.5], l: [-0.16, -0.16, 0.5], foot: [0.06, -0.5, 0.5], head: [-22, 0, 0], push: 0.08 },
  axeWind: { r: BALANCE_R, l: BALANCE_L, foot: [0.08, 0.5, LONG], head: [-4, 0, -2] },
  axeKick: { r: BALANCE_R, l: BALANCE_L, foot: [0.06, -0.35, LONG], head: [-24, 0, 0], push: 0.06 },
  airAttack: { r: BALANCE_R, l: BALANCE_L, foot: [0, 0.05, LONG], head: [-16, 4, -4], push: 0.04 },
  flyKick: { r: [0.42, -0.24, 0.45], l: [-0.42, -0.24, 0.45], foot: [0.02, 0.05, LONG], head: [-15, 0, 0], push: 0.1 },
  // 급강하 킥: 아래를 내려다보며 발을 앞아래로 내지른다
  divekick: { r: [0.5, -0.25, 0.5], l: [-0.5, -0.25, 0.5], foot: [0.05, -0.05, LONG], head: [-32, 0, 0], push: 0.06 },
};

export interface ViewPose {
  r: [number, number, number];
  l: [number, number, number];
  foot: [number, number, number];
  /** 차는 발을 화면 기준 자리로 옮기는 정도 0~1. */
  kick: number;
  /** 고개(도)와 내미는 거리(m). */
  pitch: number;
  yaw: number;
  roll: number;
  push: number;
}

export const newViewPose = (): ViewPose => ({ r: [...REST_R], l: [...REST_L], foot: [0, -0.6, 0.4], kick: 0, pitch: 0, yaw: 0, roll: 0, push: 0 });

const ATTACKS: ReadonlySet<PState> = new Set<PState>(['attack', 'special', 'dashAttack', 'jumpAttack']);

function add(out: ViewPose, key: Key | undefined, w: number, feet: number[], rest: Spot): void {
  if (w <= 0) return;
  const r = key?.r ?? rest, l = key?.l ?? REST_L, head = key?.head;
  for (let i = 0; i < 3; i++) { out.r[i]! += r[i]! * w; out.l[i]! += l[i]! * w; }
  if (head) { out.pitch += head[0] * w; out.yaw += head[1] * w; out.roll += head[2] * w; }
  out.push += (key?.push ?? 0) * w;
  if (key?.foot) { feet[0]! += key.foot[0] * w; feet[1]! += key.foot[1] * w; feet[2]! += key.foot[2] * w; feet[3]! += w; }
}

/**
 * 지금 상태에서 두 손·차는 발·고개가 있어야 할 자리. 공격은 자세 표와 같은 박자로 나눈다:
 * 발동의 앞 절반에 준비 자세로 가고, 나머지에 뻗고, 판정이 끝난 뒤 잠깐 붙잡았다가 돌아온다.
 */
export function viewPose(state: PState, t: number, move: MoveId | null, holding: boolean, long: boolean, out: ViewPose, poses: readonly [PoseId, PoseId] = MOVE_POSES[move ?? 'jab']): ViewPose {
  const rest = long ? REST_LONG : REST_R;
  out.r.fill(0); out.l.fill(0); out.pitch = out.yaw = out.roll = out.push = 0;
  const feet = [0, 0, 0, 0];
  let wind = 0, strike = 0;
  let windKey: Key | undefined, strikeKey: Key | undefined;
  if (ATTACKS.has(state)) {
    const m = MOVES[move ?? 'jab'];
    windKey = KEYS[poses[0]]; strikeKey = KEYS[poses[1]];
    if (m.activeUntilLand) strike = Math.min(1, t / 4);
    else if (t < m.startup) {
      const half = Math.max(1, m.startup * 0.55);
      if (t < half) { const x = t / half; wind = 1 - (1 - x) * (1 - x); }
      // 뻗는 구간은 갈수록 빨라진다. 끝에서 가장 빠른 채로 닿아야 치는 것처럼 보인다
      else { const u = (t - half) / Math.max(1e-6, m.startup - half); strike = u * u; wind = 1 - strike; }
    } else {
      const holdEnd = m.startup + m.active + Math.round(m.recovery * STRIKE_HOLD);
      if (t < holdEnd) strike = 1;
      else { const back = Math.min(1, (t - holdEnd) / Math.max(1, m.startup + m.active + m.recovery - holdEnd)); strike = 1 - back * back; }
    }
  } else if (state === 'guard') { strike = 1; strikeKey = GUARD; }
  else if (state === 'grabTry' || state === 'grabbing') { strike = 1; strikeKey = KEYS.grab; }
  else if (state === 'throw') { strike = t < 10 ? t / 10 : Math.max(0, 1 - (t - 10) / 20); strikeKey = KEYS.throw; }
  else if (holding) { strike = 1; strikeKey = CARRY; }
  else if (LIMP[state]) { strike = 1; strikeKey = LIMP[state]; }
  add(out, undefined, 1 - wind - strike, feet, rest);
  add(out, windKey, wind, feet, rest);
  add(out, strikeKey, strike, feet, rest);
  out.kick = Math.min(1, feet[3]!);
  if (feet[3]! > 1e-4) { out.foot[0] = feet[0]! / feet[3]!; out.foot[1] = feet[1]! / feet[3]!; out.foot[2] = feet[2]! / feet[3]!; }
  return out;
}
