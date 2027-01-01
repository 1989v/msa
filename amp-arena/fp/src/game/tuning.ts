// 1인칭판의 수치 조정. 규칙의 표(shared/moves.ts)는 위에서 내려다보는 판에 맞춘 값이라 그대로 쓰면
// 1인칭에서는 맞은 상대가 한참 날아가 화면에서 사라지고, 좁은 옥상에서는 강공 한 번이 곧 낙사가 된다.
// 여기서는 그 표 위에 덮어쓸 값만 적는다. 기존 아레나는 이 파일을 쓰지 않는다.
import type { MoveDef, MoveId, ProjectileSpec, Rules } from '@amp/shared';

type Patch = Partial<Record<MoveId, Partial<MoveDef>>>;

/** 중력. 날아가는 거리 = 수평 속도 × 체공 시간(2 × 상승 속도 ÷ 중력). */
const GRAVITY = 18;
/** 띄우는 동작의 상승 속도에 곱한다. 낮고 빠르게 날려 공중에서 아무것도 못 하는 시간을 줄인다. */
const LIFT = 0.8;
const lift = (move: MoveDef): number => Math.round(move.launchV * LIFT * 10) / 10;
/** 띄우는 동작을 이 거리(m)만큼 날아가게 한다. */
const fly = (move: MoveDef, meters: number): Partial<MoveDef> => ({ launchV: lift(move), launchH: Math.round((meters / ((2 * lift(move)) / GRAVITY)) * 10) / 10 });

/**
 * 넘어지는 일을 줄이는 규칙. 위에서 내려다보면 누워 있어도 판이 보이지만, 1인칭에서는 그동안 아무것도 못 한다.
 * 누워 있는 시간을 줄이고, 키를 누르면 바로 일어나고, 일어난 직후에는 다시 맞지 않는다.
 */
export const FP_RULES: Partial<Rules> = {
  // 한 사람을 쓰러뜨리는 데 걸리는 시간을 정하는 값들. 공격마다 피해를 깎지 않고 체력을 키워, 무기 사이의 균형을 그대로 둔다.
  // 떨어지면 바로 탈락하는 규칙으로는 체력을 키워도 틈 옆에서 한 대 맞은 사람이 먼저 나간다
  health: 2, fallCost: 0.3,
  // 날아가는 거리(FLY)를 표에 적은 그대로 둔다. 오래 싸울수록 더 멀리 날아가면 안 된다
  consecKnock: 1,
  downTicks: 32, getupTicks: 14, quickRiseAfter: 6, getupInvuln: 60, airFlinch: true, poise: 30, attackMove: 0.55, assistDeg: 80, botCrowd: 8, botRest: 60,
  // 반격기: 막은 뒤 0.4초 안에 누르면 나가고, 반격하는 동안 맞지 않고, 맞히면 반드시 넘어뜨린다.
  // 봇까지 자주 쓰면 사람이 치다가 계속 넘어지므로 봇은 막은 뒤 다섯 번에 한 번쯤만 쓴다
  counterWindow: 30, counterMaster: true, counterCost: 2, guardFace: 2.6, botCounter: 0.008,
  // 막기는 X 와 C 를 같이 누른다. 먼저 닿은 키의 공격을 0.1초까지 거둔다
  chordTicks: 7,
  itemKeys: true,
  // 상자마다 대개 무언가 나온다. 바로 쓰는 무기가 가장 흔하고, 판을 뒤집는 것은 드물다
  crateDrops: [['bat', 0.14], ['heart', 0.13], ['spray', 0.1], ['pistol', 0.09], ['bomb', 0.09], ['mine', 0.09], ['flash', 0.08], ['molotov', 0.08], ['drink', 0.08], ['sledge', 0.06], ['vest', 0.05]],
  // 파이터의 공중 공격: 약공은 팔꿈치, 강공은 대각선 아래로 꽂히는 날아차기
  air: { fighter: { light: 'airElbow', heavy: 'jumpKick' } },
  // 악세서리마다 하나씩. 피해를 크게 늘리기보다 그 무기로 싸우는 방식이 달라지게 한다
  traits: {
    // 파이터: 부스터는 불을 붙여 두고 떨어지고, 너클은 쉬지 않고 몰아칠수록 아프고, 체인은 발을 늦춘다
    rocket: { burn: { ticks: 150, every: 30, damage: 1 } },
    knuckle: { heat: { step: 0.08, max: 4, ticks: 96 } },
    chain: { slow: { ticks: 100, mult: 0.68 } },
    // 그래플러: 월은 막으면 때린 쪽이 튕기고, 클로는 끌어온 상대의 빈틈을 벌리고, 앵커는 발을 묶는다
    shield: { repel: 20 },
    claw: { open: { ticks: 120, mult: 1.25 } },
    anchor: { bind: 75 },
    // 스피드스타: 더블탭은 기술로 탄을 채우고, 대거는 등 뒤를 노리고, 차크람은 되돌아온다
    pistols: { refill: true },
    dagger: { back: 1.5 },
    chakram: { comeback: 0.5 },
    // 헤비: 브레이커는 막아도 아프고, 해머는 가드를 무너뜨리고, 캐논은 둘레까지 터뜨린다
    greatsword: { chip: 0.3 },
    hammer: { guardDrain: 2 },
    cannon: { splash: { radius: 1.5, mult: 0.6 } },
    // 마셜: 스파이크는 창끝이 가장 아프고, 스태프는 탄을 되돌려 보내고, 넌척은 맞힐수록 기술이 빨리 찬다
    spear: { tip: { from: 1.7, mult: 1.3 } },
    staff: { reflect: true },
    nunchaku: { refund: 24 },
  },
  // 강공 키를 반 초 남짓 누르고 있으면 다 모인다. 맞히면 막고 있던 상대도 3.2m 날아간다
  charge: { ticks: 34, hold: 45, mult: 1.6, extra: 2, fanMult: 1.7, launchH: 5.1, launchV: 5.6 },
  volleyOnce: true,
  // 상대 하나를 쓰러뜨릴 만큼 주고받으면 필살기가 찬다
  power: { deal: 0.5, take: 0.35 },
};

/**
 * 강공 사슬의 첫 타. 규칙에서는 전부 넘어뜨리지만 1인칭판에서는 크게 휘청이게만 한다.
 * 넘어뜨리는 것은 사슬의 마지막 타, 기술, 반격기, 급강하 킥, 폭발의 몫이다.
 */
const STAGGER: ReadonlySet<MoveId> = new Set<MoveId>(['roundhouse', 'bodySlam', 'quick4', 'kick3', 'rk3', 'gs2', 'hmDrop', 'anCrush']);

/**
 * 긴 무기(창·봉·사슬)의 마무리. 멀리서 치는 대신 넘어뜨리지도 멀리 밀지도 못한다.
 * 이 무기들이 상대를 날려 보내는 것은 힘을 다 모은 강공과 기술, 필살기뿐이다.
 */
const LIGHT_TOUCH: ReadonlySet<MoveId> = new Set<MoveId>(['sp3', 'spSweep', 'stSweep', 'chSpin']);

/**
 * 닿는 거리 [몸에서 판정 중심까지, 판정 반지름](m). 상대의 중심이 둘을 더하고 0.4 를 더한 거리 안에 있으면 맞는다.
 * 세 단으로 나누고, 길수록 대가를 치른다 (tools/reach.mjs 가 잰다):
 *   짧은 무기 2.0~2.4 — 대거·클로·너클·월·넌척. 가장 빠르고 시간당 피해가 가장 크다
 *   중간     2.4~2.9 — 맨손·부스터·대검·해머·앵커. 무거운 것은 느린 대신 날려 보낸다
 *   긴 무기  2.7~3.0 — 스파이크·스태프·체인. 피해가 작고 강공으로 넘어뜨리지 못한다
 */
const REACH: Partial<Record<MoveId, [number, number]>> = {
  rk1: [1.4, 0.55], rk2: [1.5, 0.55], rk3: [1.55, 0.7], rkHeavy: [1.6, 0.7],
  gs1: [1.6, 0.75], gsSweep: [1.6, 0.75], gs2: [1.65, 0.75], gsOverhead: [1.65, 0.8], gsSlam: [0.6, 2.2],
  hm1: [1.4, 0.75], hm2: [1.45, 0.75], hmDrop: [1.5, 0.8], hmQuake: [1.5, 1.0], hmShock: [0.9, 2.0],
  an1: [1.45, 0.75], an2: [1.5, 0.8], anCrush: [1.55, 0.85], anQuake: [0.7, 1.8], anDrop: [1.4, 1.0],
  // 찌르는 자리를 몸 쪽으로 당기고 둥글게 키웠다. 코앞의 상대를 그냥 지나치지 않는다
  sp1: [1.8, 0.7], sp2: [1.8, 0.7], sp3: [1.85, 0.75], spSweep: [1.75, 0.8],
  st1: [1.7, 0.6], st2: [1.75, 0.6], st3: [1.8, 0.6], stSweep: [1.75, 0.75], stVault: [1.6, 0.8],
  ch1: [1.7, 0.7], ch2: [1.75, 0.7], ch3: [1.8, 0.75], chSpin: [1.85, 0.75], chWhirl: [1.85, 0.75],
  // 갈고리는 멀리 뻗지만, 붙어 있는 상대도 걸린다
  clHook: [2.3, 1.1],
};

/** 몸째 나아가는 기술이 나아가는 틱. 창 찌르기 6m, 방패 밀기 6m. */
const DASH: Partial<Record<MoveId, number>> = { spCharge: 12, shieldCharge: 23 };

/** 탄이 날아가는 거리(m). 옥상 한 채를 가로지르지 못하게 한다. 쏘는 무기도 상대가 두세 걸음이면 붙을 수 있어야 한다. */
export const SHOTS: Partial<Record<MoveId, Partial<ProjectileSpec>>> = {
  gunBurst: { range: 4.2 }, gunRoll: { range: 5.5 },
  rocketPunch: { range: 5 },
  ckThrow: { range: 6 }, ckHeavy: { range: 6 }, ckSpin: { range: 4.5 },
  cn1: { range: 8 }, cnHeavy: { range: 8 }, cnBarrage: { range: 6.5 },
  pistolShot: { range: 8 },
  ultRocket: { range: 8 }, ultShield: { range: 6 }, ultChakram: { range: 7 }, ultSpear: { range: 8 }, ultPistols: { range: 5 }, ultCannon: { range: 8 },
};

/**
 * 날아가는 거리(m). 세 단으로 나눈다:
 *   넘어뜨리기 2.2~2.6 — 가벼운 무기의 마무리. 쓰러뜨리되 따라가 이어 칠 수 있는 거리
 *   마무리     3.0~3.8 — 사슬의 마지막 타와 기술
 *   날려 보내기 3.6~4.4 — 무거운 무기(해머·앵커·대검·캐논)와 헤비의 마무리. 이 무기들의 몫이다.
 *                         더 멀리 보내면 좁은 옥상에서는 이 무기들만 낙사를 만든다(봇 대전에서 KO 가 30% 넘게 쏠렸다)
 */
const FLY: Partial<Record<MoveId, number>> = {
  counter: 2.6,
  // 맨손
  haymaker: 3.6, lariat: 3.6,
  heavy2: 3.8, quake: 3.6,
  flyingKick: 3.4,
  // 파이터: 부스터는 멀리 닿고, 너클은 붙어서 놓아주지 않는다
  rkHeavy: 3.4, rocketPunch: 3.2,
  knSmash: 2.3,
  // 그래플러: 월은 밀어내고, 클로는 끌어와 붙들고, 앵커는 날려 보낸다
  shieldSlam: 3.0,
  clRend: 2.2,
  anQuake: 4.2,
  // 스피드스타
  dgFinish: 2.2,
  // 헤비: 대검
  gsOverhead: 3.8, gsSlam: 3.8,
  // 헤비: 해머 · 캐논
  hmQuake: 4.4, hmShock: 3.8,
  cnHeavy: 4.0,
  // 마셜
  spCharge: 3.6,
  stVault: 3.4,
  ncFinish: 2.8,
  // 주운 무기
  batSmash: 3.6, sledgeSwing: 4.2,
  // 필살기: 몰아치는 것은 마지막 타가, 큰 것 하나는 그 한 번이 날려 보낸다
  ultBare: 3.8, ultRocket: 4.4, ultKnuckle: 3.6, ultChain: 3.8, ultShield: 4.4, ultClaw: 3.4, ultAnchor: 4.4, ultDagger: 3.4, ultChakram: 3.8,
  ultGreatsword: 4.4, ultHammer: 4.2, ultCannon: 4.0, ultSpear: 4.2, ultStaff: 4.4, ultNunchaku: 3.6,
};

/** 피해. 닿기 어렵거나 탄이 적은 무기가 한 번 맞혔을 때의 값어치를 올린다. */
const DAMAGE: Partial<Record<MoveId, number>> = {
  rk1: 7, rk2: 7,       // 넉백을 줄인 만큼 주먹 자체를 올린다
  kn1: 7, kn2: 8, knSmash: 15, // 붙어서 몰아치는 무기. 날려 보내지 못하는 대신 가장 아프다
  // 긴 무기는 한 대가 가볍다. 창은 끝으로 맞혀야 제값을 한다
  ch1: 6, ch2: 7, ch3: 9, chSpin: 12, chWhirl: 4,
  sp1: 5, sp2: 5, sp3: 9, spSweep: 10, spCharge: 12,
  st1: 5, st2: 6, st3: 7, stSweep: 11, stVault: 13,
  gunBurst: 8, gunRoll: 10,
  clRip: 11, clHook: 10,
  nc3: 9, ncStorm: 4,
  // 앵커는 슈퍼아머와 가드 부수기를 다 가진 채 한 방도 가장 셌다. 봇 대전에서 KO 가 35% 쏠려 한 단 내린다
  an1: 9, an2: 11, anCrush: 14, anQuake: 14, anDrop: 15,
  // 쏘는 무기는 밀어서 떨어뜨리는 것으로 KO 를 냈다. 난간이 생긴 뒤 KO 가 30% 넘게 줄어 한 발의 값어치를 올린다
  ckThrow: 5, ckHeavy: 8, ckSpin: 10, // 탄 10발짜리 투척. 되돌아오며 한 번 더 친다
  cn1: 12, cnHeavy: 18, cnBarrage: 16, // 탄 5발짜리 포
  hm1: 10, hmDrop: 15, hmQuake: 18,   // 가드를 부수는 강공은 언제나 넘어뜨리므로 한 방을 조금 내린다
};

/**
 * 띄우지 않는 동작이 공중의 상대를 맞혔을 때. 규칙은 이때도 띄우는데, 기본값(4.7m)이면 공중에서 한 대 더
 * 맞히는 순간 다시 멀리 날아가 이어 칠 수 없다. 살짝만 튀게 해서 공중에서 이어 치는 맛을 살린다.
 */
const JUGGLE = { launchH: 2.4, launchV: 5.6 };

/**
 * 터지는 것에 맞았을 때. 규칙의 값은 드럼통 7m, 폭탄 5.3m 라 옥상에서는 맞는 순간 곧 낙사다.
 * 크게 날아가되 가운데에서 맞았으면 옥상에 남는 거리로 줄인다.
 */
export const BLAST = { barrel: { launchH: 4.2 }, bomb: { launchH: 4.1 }, crate: { launchH: 3.6 } };

/** 가드를 부수고 언제나 넘어뜨리는 것. 캐논의 강공 포탄이 여기 든다 — 버티기가 생긴 뒤 포가 아무도 넘어뜨리지 못했다. */
const BREAKER: ReadonlySet<MoveId> = new Set<MoveId>(['cnHeavy']);

/** 규칙의 표를 받아 그 위에 덮어쓸 값을 만든다. */
export function movePatch(moves: Record<MoveId, MoveDef>): Patch {
  const patch: Patch = {};
  for (const id of Object.keys(moves) as MoveId[]) {
    const move = moves[id];
    if (LIGHT_TOUCH.has(id)) patch[id] = { ...JUGGLE, effect: 'hitstun', hitstun: 22, push: 2.5 };
    else if (STAGGER.has(id)) patch[id] = { ...JUGGLE, effect: 'hitstun', hitstun: 24, push: 4.5 };
    else if (move.effect === 'hitstun') patch[id] = { ...JUGGLE };
    else patch[id] = { launchV: lift(move) };
    const meters = FLY[id];
    if (meters !== undefined) patch[id] = { ...patch[id], ...fly(move, meters) };
    if (BREAKER.has(id)) patch[id] = { ...patch[id], guardBreak: true };
    // 반격은 막은 상대에게 한 걸음 파고들며 친다. 제자리에서 치면 긴 무기를 막았을 때 닿지 않는다
    if (id === 'counter') patch[id] = { ...patch[id], moveSpeed: 5 };
    const reach = REACH[id], active = DASH[id];
    if (reach) patch[id] = { ...patch[id], reach: reach[0], radius: reach[1] };
    if (active !== undefined) patch[id] = { ...patch[id], active };
    const damage = DAMAGE[id];
    if (damage !== undefined) patch[id] = { ...patch[id], damage };
  }
  return patch;
}
