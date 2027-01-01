// 플레이어 상태 머신 + 개인 물리. 서버와 클라(예측)가 같은 함수를 돈다.
import * as C from './constants.ts';
import { type Vec3, v3, yawFromDir, dirX, dirZ, clamp, wrapAngle } from './math.ts';
import { type Input, BTN_ATTACK, BTN_HEAVY, BTN_JUMP, BTN_GUARD, BTN_SPECIAL, BTN_DASH, BTN_PICKUP, pressed, held } from './input.ts';
import { RULES } from './rules.ts';
import { MOVES, type MoveId, totalTicks, chainTick, isActiveAt, PROJECTILE_MOVES, GRAB_MOVES, DIVES } from './moves.ts';
import { ACCESSORIES, type AccessoryId } from './accessories.ts';
import { STYLES, type StyleId, statsForStyle } from './styles.ts';
import { HASTE_MULT, toolOf, type ItemKind } from './items.ts';
import { POWER_MAX, SUPERS, isSuper } from './supers.ts';
import type { MapDef, Box, Pad } from './maps.ts';

export type PState =
  | 'idle' | 'walk' | 'run' | 'jump' | 'fall' | 'land'
  | 'attack' | 'dashAttack' | 'jumpAttack' | 'special'
  | 'guard' | 'stun' | 'grabTry' | 'grabbing' | 'held' | 'throw' | 'thrown'
  | 'hitstun' | 'launched' | 'down' | 'getup' | 'roll' | 'dead';

export const STATE_IDS: PState[] = [
  'idle', 'walk', 'run', 'jump', 'fall', 'land', 'attack', 'dashAttack', 'jumpAttack', 'special',
  'guard', 'stun', 'grabTry', 'grabbing', 'held', 'throw', 'thrown', 'hitstun', 'launched', 'down', 'getup', 'roll', 'dead',
];

export interface Stats { hp: number; atk: number; def: number; jmp: number; spd: number; tec: number }
export const defaultStats = (): Stats => ({ hp: C.STAT_DEFAULT, atk: C.STAT_DEFAULT, def: C.STAT_DEFAULT, jmp: C.STAT_DEFAULT, spd: C.STAT_DEFAULT, tec: C.STAT_DEFAULT });

/** 진행(레벨)으로 분배한 스탯 — 스탯당 최대 +5, 총합 29 (Lv30). 클라이언트가 보낸 값은 방장이 여기서 다시 검사한다 */
export const MAX_STAT_ALLOC = 5;
export const MAX_STAT_POINTS = 29;
const STAT_ORDER: (keyof Stats)[] = ['hp', 'atk', 'def', 'jmp', 'spd', 'tec'];
export function sanitizeStatDelta(raw: unknown): Partial<Stats> {
  const out: Partial<Stats> = {};
  if (!raw || typeof raw !== 'object') return out;
  const r = raw as Record<string, unknown>;
  let total = 0;
  for (const k of STAT_ORDER) {
    const v = r[k];
    if (typeof v !== 'number' || !Number.isFinite(v)) continue;
    let n = Math.max(0, Math.min(MAX_STAT_ALLOC, Math.round(v)));
    n = Math.min(n, MAX_STAT_POINTS - total); // 총합을 넘는 만큼은 뒤 스탯부터 깎인다
    if (n <= 0) continue;
    out[k] = n; total += n;
  }
  return out;
}
export function applyStatDelta(base: Stats, d: Partial<Stats>): Stats {
  const s = { ...base };
  for (const k of STAT_ORDER) s[k] = base[k] + (d[k] ?? 0);
  return s;
}

export interface Player {
  id: number;            // 슬롯 번호 0~7
  name: string;
  team: number;          // 0 레드/무팀, 1 블루
  acc: AccessoryId;
  style: StyleId;
  bot: boolean;
  stats: Stats;

  pos: Vec3;
  vel: Vec3;
  yaw: number;
  state: PState;
  t: number;             // 현재 상태에서 지난 틱
  move: MoveId | null;   // 공격·기술 중인 동작
  comboIdx: number;
  comboQueued: boolean;
  chain: number;         // 0 약공 사슬, 1 강공 사슬
  switchHeavy: boolean;  // 약공 사슬 중 강공 입력 — 후딜 끝에 강공 피니시로 넘어간다
  counterT: number;      // 가드로 막은 뒤 반격 창 남은 틱
  hitMask: number;       // 이번 동작으로 이미 때린 플레이어 비트
  juggled: boolean;      // 공중 추가타를 이미 맞았다
  shotFired: boolean;    // 투사체 동작에서 발사했다

  hp: number;
  maxHp: number;
  guard: number;
  grounded: boolean;
  airDashes: number;
  landTicks: number;
  invuln: number;
  /** 버티기: 요즘 받은 피해의 합과 마지막으로 맞은 틱 (rules.ts 의 poise). */
  poiseTaken: number;
  poiseAt: number;
  /** 이번에 뛰어서 낸 공중 공격 수 (rules.ts 의 air 를 쓰는 직업만 센다). */
  airAtks: number;
  /** 굳어 있는 동안 직업의 공중 공격에 맞은 수. */
  airTaken: number;
  hitstunLeft: number;

  grabbing: number;      // 잡고 있는 상대 id, 없으면 -1
  grabbedBy: number;
  grabTarget: number;    // 잡기 시도 대상
  mash: number;
  throwX: number;
  throwZ: number;
  wallBonus: boolean;    // 던져진 뒤 벽에 부딪히면 추가 데미지 1회
  holding: number;       // 들고 있는 아이템 id, 없으면 -1
  haste: number;         // 빨라져 있는 남은 틱 (에너지 음료)
  vest: number;          // 보호대가 더 막아 줄 피해
  // 악세서리의 특성에 걸린 상태 (traits.ts). 전부 남은 틱이고 heat 만 쌓인 칸 수다
  burn: number;          // 몸에 불이 붙어 있다
  burnBy: number;        // 불을 붙인 사람 id
  burnFrom: AccessoryId; // 불을 붙인 악세서리
  slow: number;          // 느려져 있다
  slowMult: number;
  bound: number;         // 발이 묶여 달리지도 뛰지도 못한다
  open: number;          // 빈틈이 벌어져 더 아프게 맞는다
  openMult: number;
  heat: number;          // 잇달아 맞혀 달아오른 정도
  heatLeft: number;
  charge: number;        // 이번 강공에 힘을 모은 틱 (rules.ts 의 charge)
  power: number;         // 필살기 게이지 0~100 (rules.ts 의 power)

  cooldown: number;
  ammo: number;
  reload: number;

  lives: number;
  alive: boolean;        // 탈락하지 않았다
  kos: number;
  deaths: number;
  dmgDealt: number;
  lastHitBy: number;
  lastHitTick: number;
  consecBy: number;
  consecCount: number;
  prevBtn: number;
  lastInput: Input;
}

export function createPlayer(id: number, name: string, team: number, acc: AccessoryId, bot: boolean, lives: number, style: StyleId = 'fighter', stats = statsForStyle(style)): Player {
  const maxHp = C.hpFromStat(stats.hp) * RULES.health;
  const a = ACCESSORIES[acc];
  return {
    id, name, team, acc, style, bot, stats,
    pos: v3(), vel: v3(), yaw: 0, state: 'idle', t: 0, move: null, comboIdx: 0, comboQueued: false, chain: 0, switchHeavy: false, counterT: 0, hitMask: 0, juggled: false, shotFired: false,
    hp: maxHp, maxHp, guard: C.GUARD_MAX, grounded: true, airDashes: 0, landTicks: C.LAND_TICKS, invuln: 0, poiseTaken: 0, poiseAt: 0, airAtks: 0, airTaken: 0, hitstunLeft: 0,
    grabbing: -1, grabbedBy: -1, grabTarget: -1, mash: 0, throwX: 0, throwZ: 1, wallBonus: false, holding: -1, haste: 0, vest: 0,
    burn: 0, burnBy: -1, burnFrom: 'none', slow: 0, slowMult: 1, bound: 0, open: 0, openMult: 1, heat: 0, heatLeft: 0, charge: 0, power: 0,
    cooldown: 0, ammo: a.ammo, reload: 0,
    lives, alive: true, kos: 0, deaths: 0, dmgDealt: 0, lastHitBy: -1, lastHitTick: -100000, consecBy: -1, consecCount: 0,
    prevBtn: 0, lastInput: { seq: 0, mx: 0, mz: 0, btn: 0 },
  };
}

/** 최소한의 월드 인터페이스 — player.ts 가 world.ts 를 import 하지 않도록 */
export interface SimContext {
  tick: number;
  phase: 'countdown' | 'play' | 'ended';
  map: MapDef;
  players: (Player | undefined)[];
  teams: boolean;
  onWallHit(p: Player): void;
  onFall(p: Player): void;
  /** volley 는 여러 번 나눠 쏘는 동작의 몇 번째인가. */
  onProjectile(p: Player, move: MoveId, volley?: number): void;
  tryPickup(p: Player): boolean;
  dropHeld(p: Player): void;
  throwHeld(p: Player): void;
  /** 들고 있는 물건의 종류. 없으면 null. */
  heldKind(p: Player): ItemKind | null;
  /** 든 물건을 한 번 쓴 만큼 닳게 한다. 다 쓰면 없어진다. */
  wearHeld(p: Player): void;
  /** 들고 있는 것을 놓거나 마시거나 입는다. */
  useHeld(p: Player): void;
  /** 바닥에 놓인 상자 — 옆면은 막히고 위에 올라설 수 있다 */
  solidCrates(): Box[];
  onPad(p: Player, pad: Pad): void;
}

const ACTIONABLE = new Set<PState>(['idle', 'walk', 'run', 'land']);
const GRABBABLE = new Set<PState>(['idle', 'walk', 'run', 'guard', 'hitstun', 'land', 'stun']);
const OFF_FEET: ReadonlySet<PState> = new Set<PState>(['launched', 'thrown', 'down', 'getup', 'held']);
const NO_HIT = new Set<PState>(['down', 'getup', 'roll', 'dead']);
/** 점프대가 튕겨 올리는 상태 — 서 있거나 뛰거나 착지 중일 때 */
const PAD_STATES = new Set<PState>(['idle', 'walk', 'run', 'land', 'jump', 'fall', 'guard']);

export const isActionable = (p: Player) => ACTIONABLE.has(p.state);
export const isGrabbable = (p: Player) => GRABBABLE.has(p.state) && p.grabbedBy < 0;
/** 쥔 물건으로 치는 중인 사람의 chain. 약공 0, 강공 1 과 나란한 번호다. */
export const TOOL_CHAIN = 2;
/** 멀리 가는 동작이 상대 쪽으로 돌려 줄 때 볼 거리(m). */
const THROW_AIM: Partial<Record<MoveId, number>> = { itemThrow: 4, pistolShot: 6 };
/** 필살기가 상대 쪽으로 돌려 줄 때 볼 거리(m). */
const SUPER_AIM = 5;
/** 반격 중인 사람의 comboIdx. 사슬 어디에도 없는 번호라 다음 타로 이어지지 않는다. */
const COUNTER_IDX = 98;
/** 반격이 나가기까지 가장 긴 준비 시간(틱). */
const COUNTER_STARTUP = 9;
/** 막은 뒤의 반격을 하고 있는가. */
export const isCounter = (p: Player) => p.state === 'attack' && p.comboIdx === COUNTER_IDX;
/** 반격이 끝나기 전, 맞지 않는 구간인가. */
const counterSafe = (p: Player) => RULES.counterMaster && isCounter(p) && p.t < MOVES[p.move ?? 'counter'].startup + MOVES[p.move ?? 'counter'].active;
/** 필살기를 준비하는 동안은 맞지 않는다. */
const superSafe = (p: Player) => p.state === 'special' && isSuper(p.move) && p.t < MOVES[p.move!].startup;
export const canBeHit = (p: Player) => p.alive && p.state !== 'dead' && !NO_HIT.has(p.state) && p.invuln <= 0 && !counterSafe(p) && !superSafe(p);
export const isSolid = (p: Player) => p.state !== 'dead' && p.state !== 'held' && p.alive;
export const facingX = (p: Player) => dirX(p.yaw);
export const facingZ = (p: Player) => dirZ(p.yaw);

export function setState(p: Player, s: PState): void {
  p.state = s;
  p.t = 0;
}

/** 시선을 따로 보내는 플레이어인가 (1인칭). 이들은 보는 쪽이 정면이라 걷는 쪽으로 돌아서지 않는다. */
const looks = (p: Player) => p.lastInput.look !== undefined;
/** 걷는 쪽을 본다. 시선을 따로 보내는 플레이어는 그대로 둔다. */
const faceMove = (p: Player, mx: number, mz: number) => { if (!looks(p)) p.yaw = yawFromDir(mx, mz); };
/** 시선이 있어도 몸을 가누지 못해 보는 쪽으로 돌 수 없는 상태. 구르기는 구르는 쪽을 본다. */
const NO_LOOK: ReadonlySet<PState> = new Set<PState>(['held', 'thrown', 'launched', 'down', 'dead', 'roll']);

/** aim 은 상대 쪽으로 돌려 줄 때 볼 거리. 적지 않으면 판정이 닿는 거리다. */
function startMove(ctx: SimContext, p: Player, move: MoveId, state: PState, mx: number, mz: number, moving: boolean, aim: number = MOVES[move].reach): void {
  p.move = move;
  p.hitMask = 0;
  p.comboQueued = false;
  p.switchHeavy = false;
  p.shotFired = false;
  p.charge = 0;
  setState(p, state);
  // 시선을 따로 보내는 플레이어는 스스로 겨눈다 — 걷는 쪽으로 돌리지도, 가까운 상대 쪽으로 돌려 주지도 않는다
  if (looks(p)) return;
  if (moving) p.yaw = yawFromDir(mx, mz);
  aimAssist(ctx, p, aim);
}

/**
 * 반격기: 막은 직후 창 안에 약공/강공 — 한 방이고 사슬은 이어지지 않는다. 방향키를 누르고 있으면 그쪽으로 반격한다.
 * finish 는 강공 키로 낼 마무리 기술이고, 약공이면 null 이다.
 */
function startCounter(ctx: SimContext, p: Player, finish: MoveId | null, mx: number, mz: number, moving: boolean): void {
  const move: MoveId = RULES.counterMaster && finish && !PROJECTILE_MOVES[finish] ? finish : 'counter';
  p.counterT = 0; p.chain = 0; p.comboIdx = COUNTER_IDX;
  startMove(ctx, p, move, 'attack', mx, mz, moving);
  // 느린 마무리 기술도 반격으로 쓸 때는 준비 동작을 줄여 바로 나간다
  p.t = Math.max(0, MOVES[move].startup - COUNTER_STARTUP);
  p.hp = Math.max(Math.min(1, p.hp), p.hp - RULES.counterCost);
}

/** 강공을 휘두르기 직전, 힘을 모으며 멈춰 있는 틱. 짧게 누르고 떼는 사이에 멈칫하지 않을 만큼은 지난 뒤다. */
const chargeTick = (move: MoveId): number => Math.max(MOVES[move].startup - 4, Math.min(MOVES[move].startup - 1, 6));
/** 강공 키를 누르고 있으면 힘이 모이는(또는 곧 모일) 때인가. */
export const canCharge = (p: Player) => RULES.charge !== null && p.state === 'attack' && p.chain === 1 && p.grounded && p.move !== null && p.t <= chargeTick(p.move);
/** 이번 강공에 힘을 다 모았는가. */
export const isCharged = (p: Player) => RULES.charge !== null && p.state === 'attack' && p.charge >= RULES.charge.ticks;
/** 게이지가 가득 차 기술 키가 필살기가 되는가. */
export const powerFull = (p: Player) => RULES.power !== null && p.power >= POWER_MAX;
/** 피해를 주고받은 만큼 게이지가 찬다. */
export function gainPower(a: Player | null, v: Player, dmg: number): void {
  if (!RULES.power) return;
  if (a && a !== v) a.power = Math.min(POWER_MAX, a.power + dmg * RULES.power.deal);
  v.power = Math.min(POWER_MAX, v.power + dmg * RULES.power.take);
}

/** 방금 시작한 공격을 거두고 가드·기술·점프로 넘어갈 수 있는가 (RULES.chordTicks). 힘을 모으는 동안에도 거둘 수 있다. */
export const canTakeBack = (p: Player) => RULES.chordTicks > 0 && ((p.charge > 0 && canCharge(p)) || (p.state === 'attack' && p.grounded && p.comboIdx === 0 && p.t <= RULES.chordTicks && p.hitMask === 0 && !p.shotFired));

/** 직업의 공중 공격이 맞았으면 끝나기를 기다리지 않고 한 번 더 친다. 튀어 오르던 몸이 멈출 때부터 받는다. */
export const canAirFollow = (p: Player) => p.state === 'jumpAttack' && !!RULES.air[p.style] && p.hitMask !== 0 && !p.grounded && p.airAtks < 2 && p.vel.y < 0.5;

/** 공중 공격을 시작한다. 직업이 따로 쓰는 것이 없으면 공통 공중 약공·급강하 킥이다. */
function startAir(ctx: SimContext, p: Player, heavy: boolean, mx: number, mz: number, moving: boolean): void {
  const own = RULES.air[p.style];
  const move = own ? (heavy ? own.heavy : own.light) : heavy ? 'divekick' : 'airAttack';
  const dive = DIVES[move];
  p.airAtks++;
  startMove(ctx, p, move, 'jumpAttack', mx, mz, moving, dive?.hang ? 2.4 : undefined);
  if (dive && !dive.hang) {
    p.vel.x = facingX(p) * dive.h; p.vel.z = facingZ(p) * dive.h;
    if (p.vel.y > -dive.v) p.vel.y = -dive.v;
  }
}

/** 가드를 올리는 순간 가까운 상대 쪽으로 돌아선다. 방향키를 누르고 있으면 그쪽에 있는 상대만 본다. */
function faceNearest(ctx: SimContext, p: Player, moving: boolean): void {
  let best: Player | null = null, bestD = RULES.guardFace;
  for (const q of ctx.players) {
    if (!q || q === p || !canBeHit(q) || (ctx.teams && q.team === p.team) || Math.abs(q.pos.y - p.pos.y) > 1.6) continue;
    const dx = q.pos.x - p.pos.x, dz = q.pos.z - p.pos.z, d = Math.hypot(dx, dz);
    if (d > bestD || d < 1e-6) continue;
    if (moving && (dx * facingX(p) + dz * facingZ(p)) / d < Math.cos((RULES.assistDeg * Math.PI) / 180)) continue;
    best = q; bestD = d;
  }
  if (best) p.yaw = yawFromDir(best.pos.x - p.pos.x, best.pos.z - p.pos.z);
}

/** 가까운 적이 정면 ±30°(RULES.assistDeg) 안에 있으면 그쪽으로 살짝 돌아선다 (3D 난전 보조). 창처럼 좁은 판정의 약점은 남긴다. */
function aimAssist(ctx: SimContext, p: Player, reach: number): void {
  const maxD = Math.max(reach, 1.0) * 1.6 + C.PLAYER_RADIUS;
  let best: Player | null = null, bestD = maxD;
  const fx = facingX(p), fz = facingZ(p);
  // 봇은 스스로 상대를 보고 친다. 넓힌 보정까지 주면 사람이 옆으로 비켜도 따라와 맞힌다
  const cone = p.bot ? 30 : RULES.assistDeg;
  for (const q of ctx.players) {
    if (!q || q === p || !canBeHit(q) || (ctx.teams && q.team === p.team)) continue;
    const dx = q.pos.x - p.pos.x, dz = q.pos.z - p.pos.z;
    const d = Math.hypot(dx, dz);
    if (d > bestD || d < 1e-6) continue;
    const cos = (dx * fx + dz * fz) / d;
    if (cos < Math.cos((cone * Math.PI) / 180)) continue;
    best = q; bestD = d;
  }
  if (best) p.yaw = yawFromDir(best.pos.x - p.pos.x, best.pos.z - p.pos.z);
}

function findGrabTarget(ctx: SimContext, p: Player): Player | null {
  const fx = facingX(p), fz = facingZ(p);
  // 중심 거리 1.0m(스타일별) 이내 = 몸이 거의 닿은 상태 (반지름 0.4 씩)
  let best: Player | null = null, bestD = STYLES[p.style].grabRange;
  for (const q of ctx.players) {
    if (!q || q === p || !q.alive || !isGrabbable(q) || q.invuln > 0) continue; // 팀전에서도 아군을 잡을 수 있다 (2차 소감: 팀끼리도 때려져야)
    if (Math.abs(q.pos.y - p.pos.y) > 0.6) continue;
    const dx = q.pos.x - p.pos.x, dz = q.pos.z - p.pos.z;
    const d = Math.hypot(dx, dz);
    if (d > bestD || d < 1e-6) continue;
    if ((dx * fx + dz * fz) / d < C.GRAB_CONE_COS) continue;
    best = q; bestD = d;
  }
  return best;
}

function groundMove(ctx: SimContext, p: Player, mx: number, mz: number, moving: boolean, speed: number): void {
  if (ctx.map.ice) {
    // 얼음: 목표 속도로 천천히 붙고, 손을 떼도 천천히 선다
    if (moving) {
      p.vel.x += (mx * speed - p.vel.x) * C.ICE_ACCEL;
      p.vel.z += (mz * speed - p.vel.z) * C.ICE_ACCEL;
      faceMove(p, mx, mz);
    } else {
      p.vel.x *= C.ICE_FRICTION;
      p.vel.z *= C.ICE_FRICTION;
      if (Math.abs(p.vel.x) < 0.02) p.vel.x = 0;
      if (Math.abs(p.vel.z) < 0.02) p.vel.z = 0;
    }
    return;
  }
  if (moving) {
    p.vel.x = mx * speed;
    p.vel.z = mz * speed;
    faceMove(p, mx, mz);
  } else {
    p.vel.x *= C.GROUND_FRICTION;
    p.vel.z *= C.GROUND_FRICTION;
    if (Math.abs(p.vel.x) < 0.02) p.vel.x = 0;
    if (Math.abs(p.vel.z) < 0.02) p.vel.z = 0;
  }
}

function stopXZ(p: Player): void {
  p.vel.x = 0;
  p.vel.z = 0;
}

/** 한 플레이어의 한 틱: 입력 → 상태 → 물리. */
export function stepPlayer(ctx: SimContext, p: Player, input: Input): void {
  p.lastInput = input;
  if (input.look !== undefined && !NO_LOOK.has(p.state)) p.yaw = input.look;
  const btn = ctx.phase === 'play' ? input.btn : 0;
  const prev = p.prevBtn;
  p.prevBtn = btn;
  const moving = ctx.phase === 'play' && Math.hypot(input.mx, input.mz) > 0.05;
  const mx = moving ? input.mx : 0, mz = moving ? input.mz : 0;
  const atk = pressed(btn, prev, BTN_ATTACK);
  const hvy = pressed(btn, prev, BTN_HEAVY);
  if (p.counterT > 0) p.counterT--;
  // 발이 묶이면 뛰지 못한다. 누워서 일어나는 키로는 쓸 수 있다
  const jump = pressed(btn, prev, BTN_JUMP) && (p.bound <= 0 || p.state === 'down');
  const special = pressed(btn, prev, BTN_SPECIAL);
  const pickup = pressed(btn, prev, BTN_PICKUP);
  const guardHeld = held(btn, BTN_GUARD);
  const dash = held(btn, BTN_DASH) && p.bound <= 0;
  const acc = ACCESSORIES[p.acc];
  const style = STYLES[p.style];
  const spd = C.speedMult(p.stats.spd) * acc.speedMult * style.speedMult * (p.haste > 0 ? HASTE_MULT : 1) * (p.slow > 0 ? p.slowMult : 1);
  // 맨손이면 스타일의 공격·기술, 악세서리를 들면 악세서리 것
  const bare = acc.id === 'none';
  const combo = bare ? style.combo : acc.combo;
  const heavyChain = bare ? style.heavy : acc.heavy;
  const specialMove = bare ? style.special : acc.special;
  const specialCd = bare ? style.specialCooldownSec : acc.specialCooldownSec;
  const airDashMax = Math.max(acc.airDashes, style.airDashes);

  // 타이머
  if (p.invuln > 0) p.invuln--;
  if (p.haste > 0) p.haste--;
  if (p.heatLeft > 0 && --p.heatLeft === 0) p.heat = 0;
  // 날아가고 누워 있는 동안은 세지 않는다. 세면 일어났을 때 이미 풀려 있다
  if (!OFF_FEET.has(p.state)) {
    if (p.slow > 0) p.slow--;
    if (p.bound > 0) p.bound--;
    if (p.open > 0) p.open--;
  }
  if (p.cooldown > 0) p.cooldown--;
  if (p.reload > 0) { p.reload--; if (p.reload === 0) p.ammo = acc.ammo; }
  if (p.state !== 'guard' && p.state !== 'stun' && p.guard < C.GUARD_MAX) p.guard = Math.min(C.GUARD_MAX, p.guard + C.GUARD_REGEN_PER_TICK);
  p.t++;

  if (p.state === 'dead') {
    integrate(ctx, p);
    return;
  }
  // 공격 후 무적 해제: 공격을 시작하면 리스폰 무적이 풀린다
  if ((atk || special) && p.invuln > 0 && p.invuln <= C.RESPAWN_INVULN_TICKS) p.invuln = 0;

  const full = powerFull(p);
  if (canTakeBack(p) && (guardHeld || jump || (special && (full || p.cooldown <= 0)))) { setState(p, 'idle'); p.move = null; }

  switch (p.state) {
    case 'idle': case 'walk': case 'run': case 'land': {
      if (p.state === 'land' && p.t < p.landTicks) { stopXZ(p); break; }
      if (pickup) { if (p.holding >= 0) ctx.dropHeld(p); else ctx.tryPickup(p); }
      const tool = RULES.itemKeys && p.holding >= 0 ? toolOf(ctx.heldKind(p)) : undefined;
      if (tool && (atk || hvy)) {
        if (atk && tool.chain.length > 0) { p.chain = TOOL_CHAIN; p.comboIdx = 0; startMove(ctx, p, tool.chain[0]!, 'attack', mx, mz, moving, THROW_AIM[tool.chain[0]!]); break; }
        p.chain = 0; p.comboIdx = 99;
        startMove(ctx, p, 'itemThrow', 'attack', mx, mz, moving, THROW_AIM.itemThrow);
        ctx.throwHeld(p);
        break;
      }
      if (p.holding >= 0 && !tool) {
        // 들고 있을 때: 공격 = 던지기. 가드·기술·잡기는 없고 이동·점프는 된다
        if (atk || (hvy && RULES.itemKeys)) {
          if (RULES.itemKeys) { startMove(ctx, p, 'itemThrow', 'attack', mx, mz, moving, THROW_AIM.itemThrow); ctx.throwHeld(p); }
          else { ctx.throwHeld(p); startMove(ctx, p, 'itemThrow', 'attack', mx, mz, moving); }
          p.comboIdx = 99;
          break;
        }
        if (jump && p.grounded) {
          p.vel.y = C.jumpSpeed(p.stats.jmp); p.grounded = false;
          if (moving) { p.vel.x = mx * C.WALK_SPEED * spd; p.vel.z = mz * C.WALK_SPEED * spd; faceMove(p, mx, mz); }
          setState(p, 'jump');
          break;
        }
        groundMove(ctx, p, mx, mz, moving, C.WALK_SPEED * spd);
        const nextH: PState = !moving ? 'idle' : 'walk';
        if (p.state !== nextH) setState(p, nextH);
        break;
      }
      // 막자마자 가드를 뗀 뒤에 누른 공격도 반격으로 받는다. 손가락을 옮기는 사이를 덮는 것이라 봇에게는 주지 않는다
      if (RULES.counterMaster && !p.bot && p.counterT > 0 && (atk || hvy)) { startCounter(ctx, p, atk ? null : heavyChain[heavyChain.length - 1]!, mx, mz, moving); break; }
      if (guardHeld && p.grounded) {
        setState(p, 'guard'); stopXZ(p);
        if (RULES.guardFace > 0 && !p.bot && !looks(p)) { if (moving) faceMove(p, mx, mz); faceNearest(ctx, p, moving); }
        break;
      }
      if (hvy) {
        // 강공 사슬 시작. **투사체 무브면 그 발수만큼 탄이 있어야 쏜다** — 「악세서리가 원거리인가」로 가르면
        // 더블탭처럼 약공만 근접인 무기를 못 담는다 (2026-09-13).
        const hShot = PROJECTILE_MOVES[heavyChain[0]];
        if (hShot && acc.ammo > 0 && p.ammo < hShot.fanCount) { if (p.reload === 0) p.reload = acc.reloadTicks; break; }
        p.chain = 1; p.comboIdx = 0;
        startMove(ctx, p, heavyChain[0], 'attack', mx, mz, moving);
        break;
      }
      if (atk) {
        const aShot = PROJECTILE_MOVES[acc.combo[0]];
        if (aShot) {
          if (acc.ammo === 0 || p.ammo >= aShot.fanCount) { p.chain = 0; startMove(ctx, p, acc.combo[0], 'attack', mx, mz, moving); p.comboIdx = 0; }
          else if (p.reload === 0) p.reload = acc.reloadTicks;
          break;
        }
        const g = acc.canGrab ? findGrabTarget(ctx, p) : null;
        if (g) { p.grabTarget = g.id; startMove(ctx, p, 'grab', 'grabTry', mx, mz, false); p.yaw = yawFromDir(g.pos.x - p.pos.x, g.pos.z - p.pos.z); break; }
        if (p.state === 'run' && p.acc !== 'pistols') { startMove(ctx, p, 'tackle', 'dashAttack', mx, mz, moving); break; } // 더블탭은 대시 공격 없음 — 총열 후려치기가 대시까지 갖지는 않는다
        p.chain = 0; p.comboIdx = 0;
        startMove(ctx, p, combo[0], 'attack', mx, mz, moving);
        break;
      }
      if (special && full) {
        // 쥔 물건은 내려놓고 쓴다
        if (tool) ctx.dropHeld(p);
        p.power = 0;
        startMove(ctx, p, SUPERS[p.acc], 'special', mx, mz, moving, SUPER_AIM);
        break;
      }
      if (special && p.cooldown <= 0 && !tool) {
        p.cooldown = Math.round(specialCd * C.TICK_RATE * C.cooldownMult(p.stats.tec));
        if (GRAB_MOVES[specialMove]) {
          // 대시 잡기: 돌진하며 닿는 상대를 잡는다
          p.grabTarget = -1;
          startMove(ctx, p, specialMove, 'grabTry', mx, mz, moving);
          break;
        }
        startMove(ctx, p, specialMove, 'special', mx, mz, moving);
        if (specialMove === 'gsSlam' || specialMove === 'quake') { p.vel.y = 6.5; p.grounded = false; }
        if (specialMove === 'flyingKick') { p.vel.y = 4.5; p.grounded = false; }
        break;
      }
      if (jump && p.grounded) {
        p.vel.y = C.jumpSpeed(p.stats.jmp);
        p.grounded = false;
        p.airDashes = airDashMax;
        if (moving) { p.vel.x = mx * (dash ? C.RUN_SPEED : C.WALK_SPEED) * spd; p.vel.z = mz * (dash ? C.RUN_SPEED : C.WALK_SPEED) * spd; faceMove(p, mx, mz); }
        setState(p, 'jump');
        break;
      }
      const speed = (dash && moving ? C.RUN_SPEED : C.WALK_SPEED) * spd;
      groundMove(ctx, p, mx, mz, moving, speed);
      const next: PState = !moving ? 'idle' : dash ? 'run' : 'walk';
      if (p.state !== next) setState(p, next);
      break;
    }
    case 'jump': case 'fall': {
      airControl(p, mx, mz, moving, spd);
      // 공중 약공은 속도를 건드리지 않아 점프 궤적이 그대로 이어진다. 공중 강공은 앞아래로 내리꽂고 착지까지 판정이 남는다
      if ((atk || hvy) && (!RULES.air[p.style] || p.airAtks < 2)) { startAir(ctx, p, !atk, mx, mz, moving); break; }
      if (special && p.airDashes > 0 && airDashMax > 0) {
        p.airDashes--;
        if (moving) faceMove(p, mx, mz);
        // 시선을 따로 보내는 플레이어는 보는 쪽이 아니라 걷는 쪽으로 대시한다 (옆·뒤로 빠질 수 있게)
        const dl = Math.hypot(mx, mz);
        const ax = looks(p) && moving ? mx / dl : facingX(p), az = looks(p) && moving ? mz / dl : facingZ(p);
        p.vel.x = ax * 11; p.vel.z = az * 11; p.vel.y = Math.max(p.vel.y, 1);
        break;
      }
      if (p.state === 'jump' && p.vel.y < 0) setState(p, 'fall');
      break;
    }
    case 'attack': case 'special': case 'dashAttack': case 'jumpAttack': {
      const m = MOVES[p.move ?? 'jab'];
      const charge = RULES.charge;
      if (charge && canCharge(p) && p.t === chargeTick(p.move!)) {
        if (held(btn, BTN_HEAVY) && p.charge < charge.ticks + charge.hold) {
          // 휘두르기 직전에 멈춰 힘을 모은다. 그동안 천천히 걷고 돌아설 수 있다
          p.charge++; p.t--;
          if (moving) { faceMove(p, mx, mz); p.vel.x = mx * C.WALK_SPEED * spd * RULES.attackMove; p.vel.z = mz * C.WALK_SPEED * spd * RULES.attackMove; } else stopXZ(p);
          break;
        }
        if (p.charge > 0 && !looks(p)) aimAssist(ctx, p, m.reach);
      }
      const ultimate = p.state === 'special' && isSuper(p.move);
      // 준비하는 사이에 상대가 움직였으면 나가기 직전에 한 번 더 그쪽을 본다
      if (ultimate && p.t === m.startup - 1 && !looks(p)) aimAssist(ctx, p, SUPER_AIM);
      const inMove = p.t <= m.startup + m.active && !(ultimate && p.t < m.startup);
      const dive = p.state === 'jumpAttack' && p.move ? DIVES[p.move] : undefined;
      if (dive?.hang && p.hitMask === 0) {
        if (p.t < m.startup) { stopXZ(p); p.vel.y = 0; }
        else if (p.t === m.startup) { p.vel.x = facingX(p) * dive.h; p.vel.z = facingZ(p) * dive.h; p.vel.y = -dive.v; }
      }
      if ((atk || hvy) && canAirFollow(p)) { startAir(ctx, p, !atk, mx, mz, moving); break; }
      if (m.moveSpeed !== 0 && inMove) {
        p.vel.x = facingX(p) * m.moveSpeed; p.vel.z = facingZ(p) * m.moveSpeed;
      } else if (p.grounded && p.state !== 'jumpAttack') {
        if (RULES.attackMove > 0 && moving) { p.vel.x = mx * C.WALK_SPEED * spd * RULES.attackMove; p.vel.z = mz * C.WALK_SPEED * spd * RULES.attackMove; }
        else stopXZ(p);
      }
      // 투사체 발사 시점
      const ps = PROJECTILE_MOVES[p.move ?? 'jab'];
      if (ps && ps.every > 0) {
        if (isActiveAt(m, p.t) && (p.t - m.startup) % ps.every === 0) ctx.onProjectile(p, p.move!, (p.t - m.startup) / ps.every);
      } else if (ps) {
        // **발수만큼 탄을 먹는다.** 전에는 fanCount 1 만 탄을 깎아 3발 연사·백롤 6발이 공짜였다 —
        // 더블탭이 세던 이유의 하나다 (2026-09-13).
        const fireAt = ps.fanCount === 1 ? m.startup : m.startup + 2;
        if (p.t === fireAt && !p.shotFired) {
          p.shotFired = true;
          if (p.state === 'attack' && p.chain === TOOL_CHAIN) { ctx.onProjectile(p, p.move!); ctx.wearHeld(p); break; }
          if (acc.ammo > 0 && !ultimate) { p.ammo = Math.max(0, p.ammo - ps.fanCount); if (p.ammo === 0) p.reload = acc.reloadTicks; }
          ctx.onProjectile(p, p.move!);
          if (RULES.traits[p.acc]?.refill && p.state === 'special') { p.ammo = acc.ammo; p.reload = 0; }
        }
      }
      if (p.state === 'attack' && p.chain === TOOL_CHAIN && !ps && p.t === m.startup && !p.shotFired) {
        p.shotFired = true;
        if (p.move === 'itemUse') ctx.useHeld(p);
        else if (toolOf(ctx.heldKind(p))?.wear === 'use') ctx.wearHeld(p);
      }
      if (p.state === 'attack' && !isCounter(p)) {
        // 같은 키 연타 = 같은 사슬의 다음 타. 약공 사슬 중 강공 = 강공 사슬의 마지막 타(피니시)로 넘어간다
        const same = p.chain === 1 ? hvy : atk;
        if (same && p.t >= m.startup) p.comboQueued = true;
        if (hvy && p.chain === 0 && p.t >= m.startup && !acc.ranged) p.switchHeavy = true;
        const chain = p.chain === TOOL_CHAIN ? toolOf(ctx.heldKind(p))?.chain ?? [] : p.chain === 1 ? heavyChain : combo;
        if (p.t >= chainTick(m) && p.grounded) {
          if (p.switchHeavy) {
            p.switchHeavy = false; p.chain = 1; p.comboIdx = heavyChain.length - 1;
            startMove(ctx, p, heavyChain[p.comboIdx], 'attack', mx, mz, moving);
            break;
          }
          if (p.comboQueued && p.comboIdx < chain.length - 1) {
            if (acc.ranged && p.ammo === 0 && p.chain !== TOOL_CHAIN) { setState(p, 'idle'); break; }
            p.comboIdx++;
            startMove(ctx, p, chain[p.comboIdx], 'attack', mx, mz, moving, THROW_AIM[chain[p.comboIdx]]);
            break;
          }
        }
      }
      if (m.activeUntilLand) {
        // 착지는 integrate() 가 처리한다
      } else if (p.t >= totalTicks(m)) {
        // 공중에서 끝났으면 낙하로 — idle 로 두면 공중에서 다시 점프할 수 있다
        setState(p, p.grounded ? 'idle' : 'fall');
        p.move = null;
      }
      break;
    }
    case 'guard': {
      stopXZ(p);
      if (moving) faceMove(p, mx, mz);
      if ((atk || hvy) && p.counterT > 0) { startCounter(ctx, p, atk ? null : heavyChain[heavyChain.length - 1]!, mx, mz, moving); break; }
      if (!guardHeld) setState(p, 'idle');
      break;
    }
    case 'stun': {
      stopXZ(p);
      if (p.t >= C.STUN_TICKS) setState(p, 'idle');
      break;
    }
    case 'grabTry': {
      const m = MOVES[p.move ?? 'grab'];
      // 대시 잡기는 지속 동안 전진한다
      if (m.moveSpeed !== 0 && p.t <= m.startup + m.active) { p.vel.x = facingX(p) * m.moveSpeed; p.vel.z = facingZ(p) * m.moveSpeed; }
      else stopXZ(p);
      if (isActiveAt(m, p.t)) {
        const pre = ctx.players[p.grabTarget];
        let q2 = pre && pre.alive && isGrabbable(pre) && pre.invuln <= 0 ? pre : null;
        if (!q2) q2 = findGrabTarget(ctx, p);
        if (q2 && Math.hypot(q2.pos.x - p.pos.x, q2.pos.z - p.pos.z) <= style.grabRange + 0.3) {
          p.grabbing = q2.id;
          stopXZ(p);
          setState(p, 'grabbing');
          p.move = null;
          q2.grabbedBy = p.id;
          q2.mash = 0;
          q2.vel.x = q2.vel.y = q2.vel.z = 0;
          if (q2.holding >= 0) ctx.dropHeld(q2);
          setState(q2, 'held');
          q2.yaw = wrapAngle(p.yaw + Math.PI);
          break;
        }
      }
      if (p.t >= totalTicks(m)) { setState(p, 'idle'); p.move = null; p.grabTarget = -1; }
      break;
    }
    case 'grabbing': {
      stopXZ(p);
      const q = ctx.players[p.grabbing];
      if (!q || q.state !== 'held' || q.grabbedBy !== p.id) { p.grabbing = -1; setState(p, 'idle'); break; }
      if (q.mash >= C.MASH_TO_ESCAPE) {
        // 탈출: 둘 다 짧은 경직
        p.grabbing = -1; q.grabbedBy = -1;
        p.hitstunLeft = 12; setState(p, 'hitstun');
        q.hitstunLeft = 12; setState(q, 'hitstun');
        q.vel.x = facingX(p) * 2; q.vel.z = facingZ(p) * 2;
        break;
      }
      if (atk || p.t >= C.HELD_MAX_TICKS) {
        if (moving && !looks(p)) { p.throwX = mx; p.throwZ = mz; p.yaw = yawFromDir(mx, mz); }
        else { p.throwX = facingX(p); p.throwZ = facingZ(p); }
        setState(p, 'throw');
      }
      break;
    }
    case 'throw': {
      stopXZ(p);
      const q = ctx.players[p.grabbing];
      if (p.t === C.THROW_RELEASE_TICK && q && q.state === 'held') {
        q.grabbedBy = -1; p.grabbing = -1;
        q.pos.x = p.pos.x + p.throwX * 0.9; q.pos.z = p.pos.z + p.throwZ * 0.9; q.pos.y = p.pos.y;
        q.vel.x = p.throwX * C.THROW_VEL_H; q.vel.z = p.throwZ * C.THROW_VEL_H; q.vel.y = C.THROW_VEL_V;
        q.grounded = false; q.wallBonus = true; q.juggled = true;
        gainPower(p, q, applyDamage(ctx, q, p, style.throwDamage));
        setState(q, 'thrown');
      }
      if (p.t >= C.THROW_RELEASE_TICK + C.THROW_RECOVERY) { setState(p, 'idle'); p.move = null; }
      break;
    }
    case 'held': {
      if (atk) p.mash++;
      const g = ctx.players[p.grabbedBy];
      if (!g || g.grabbing !== p.id || (g.state !== 'grabbing' && g.state !== 'throw' && g.state !== 'grabTry')) { p.grabbedBy = -1; setState(p, 'idle'); }
      stopXZ(p);
      break;
    }
    case 'hitstun': {
      p.vel.x *= 0.85; p.vel.z *= 0.85;
      if (p.t >= p.hitstunLeft) setState(p, 'idle');
      break;
    }
    case 'launched': case 'thrown': {
      break; // 물리만
    }
    case 'down': {
      stopXZ(p);
      if (p.t >= RULES.downTicks || (RULES.quickRiseAfter > 0 && p.t >= RULES.quickRiseAfter && (jump || atk || hvy))) setState(p, 'getup');
      break;
    }
    case 'getup': {
      stopXZ(p);
      if (moving && p.t <= 6) { p.yaw = yawFromDir(mx, mz); setState(p, 'roll'); break; }
      if (p.t >= RULES.getupTicks) { p.invuln = Math.max(p.invuln, RULES.getupInvuln); setState(p, 'idle'); }
      break;
    }
    case 'roll': {
      p.vel.x = facingX(p) * C.ROLL_SPEED; p.vel.z = facingZ(p) * C.ROLL_SPEED;
      if (p.t >= C.ROLL_TICKS) { stopXZ(p); p.invuln = Math.max(p.invuln, RULES.getupInvuln); setState(p, 'idle'); }
      break;
    }
  }
  integrate(ctx, p);
}

function airControl(p: Player, mx: number, mz: number, moving: boolean, spd: number): void {
  if (!moving) return;
  const k = C.AIR_CONTROL * 0.15;
  p.vel.x += (mx * C.WALK_SPEED * spd - p.vel.x) * k;
  p.vel.z += (mz * C.WALK_SPEED * spd - p.vel.z) * k;
}

/** 중력·이동·맵 충돌·착지 전이. 잡힌 상태는 잡은 쪽이 위치를 정하므로 건너뛴다. */
export function integrate(ctx: SimContext, p: Player): void {
  if (p.state === 'held') return;
  const map = ctx.map;
  const prevY = p.pos.y;
  if (!p.grounded) {
    p.vel.y -= C.GRAVITY * C.DT;
    if (p.vel.y < -C.MAX_FALL_SPEED) p.vel.y = -C.MAX_FALL_SPEED;
  }
  p.pos.x += p.vel.x * C.DT;
  p.pos.y += p.vel.y * C.DT;
  p.pos.z += p.vel.z * C.DT;

  const crates = ctx.solidCrates();
  if (p.vel.y > 0) resolveCeiling(map, p, prevY);
  const wallHit = resolveHorizontal(map, p, crates);
  const support = supportHeight(map, p, prevY, crates);
  const wasGrounded = p.grounded;
  if (p.vel.y <= 0 && p.pos.y <= support + 1e-4) {
    p.pos.y = support;
    p.vel.y = 0;
    p.grounded = true;
  } else {
    p.grounded = false;
  }
  // 점프대: 밟으면 위로 튕긴다 (누워 있거나 잡혀 있으면 안 튄다)
  if (p.grounded && PAD_STATES.has(p.state)) {
    for (const pad of map.pads) {
      if (Math.abs(p.pos.y - pad.y) > 0.25 || Math.hypot(p.pos.x - pad.x, p.pos.z - pad.z) > pad.r) continue;
      p.vel.y = pad.power;
      p.grounded = false;
      p.airDashes = Math.max(p.airDashes, 1);
      setState(p, 'jump');
      ctx.onPad(p, pad);
      break;
    }
  }
  if (p.grounded && !wasGrounded) onLand(p);
  if (p.grounded && (p.state === 'jump' || p.state === 'fall')) onLand(p);
  if (!p.grounded && (p.state === 'idle' || p.state === 'walk' || p.state === 'run' || p.state === 'land')) setState(p, 'fall');
  if (wallHit && p.state === 'thrown' && p.wallBonus) { p.wallBonus = false; ctx.onWallHit(p); }
  if (p.pos.y < map.fallY) ctx.onFall(p);
}

function onLand(p: Player): void {
  p.airAtks = 0;
  switch (p.state) {
    case 'jump': case 'fall':
      p.landTicks = C.LAND_TICKS; setState(p, 'land'); break;
    case 'jumpAttack':
      // 직업의 공중 공격을 맞히고 내려서면 바로 이어 칠 수 있다
      p.landTicks = RULES.air[p.style] && p.hitMask !== 0 ? C.LAND_TICKS : MOVES[p.move ?? 'divekick'].recovery; setState(p, 'land'); p.move = null; break;
    case 'launched': case 'thrown':
      p.vel.x = 0; p.vel.z = 0; p.wallBonus = false; setState(p, 'down'); break;
    case 'dead':
      p.vel.x = 0; p.vel.z = 0; break;
  }
}

/** 발밑에서 가장 높은 지지면. 지금 높이보다 STEP_UP 이상 높은 면은 무시한다. */
export function supportHeight(map: MapDef, p: Player, prevY: number, extra: Box[] = []): number {
  let best = -Infinity;
  const r = C.PLAYER_RADIUS * 0.5;
  const limit = prevY + C.STEP_UP;
  if (map.groundRadius > 0 && Math.hypot(p.pos.x, p.pos.z) <= map.groundRadius + r && 0 <= limit) best = 0;
  for (const b of extra.length ? [...map.boxes, ...extra] : map.boxes) {
    if (p.pos.x < b.minX - r || p.pos.x > b.maxX + r || p.pos.z < b.minZ - r || p.pos.z > b.maxZ + r) continue;
    if (b.maxY <= limit && b.maxY > best) best = b.maxY;
  }
  for (const c of map.cylinders) {
    if (Math.hypot(p.pos.x - c.x, p.pos.z - c.z) <= c.r + r && c.h <= limit && c.h > best) best = c.h;
  }
  return best;
}

/** 천장: 상자 밑면을 머리로 치면 그 아래에서 멈춘다 (방 지붕 아래에서 점프) */
export function resolveCeiling(map: MapDef, p: Player, prevY: number): void {
  const r = C.PLAYER_RADIUS * 0.6;
  const headPrev = prevY + C.PLAYER_HEIGHT, head = p.pos.y + C.PLAYER_HEIGHT;
  for (const b of map.boxes) {
    if (p.pos.x < b.minX - r || p.pos.x > b.maxX + r || p.pos.z < b.minZ - r || p.pos.z > b.maxZ + r) continue;
    if (headPrev <= b.minY + 1e-4 && head > b.minY) { p.pos.y = b.minY - C.PLAYER_HEIGHT; p.vel.y = 0; }
  }
}

/** 옆면 충돌: 원형 벽·기둥·발판 옆면. 밀어낸 뒤 true 를 돌려준다. */
export function resolveHorizontal(map: MapDef, p: Player, extra: Box[] = []): boolean {
  let hit = false;
  const R = C.PLAYER_RADIUS;
  if (map.wallRadius > 0 && p.pos.y < map.wallHeight) {
    const d = Math.hypot(p.pos.x, p.pos.z);
    const max = map.wallRadius - R;
    if (d > max) {
      const k = max / d;
      p.pos.x *= k; p.pos.z *= k;
      const nx = p.pos.x / max, nz = p.pos.z / max;
      const vn = p.vel.x * nx + p.vel.z * nz;
      if (vn > 0) { p.vel.x -= vn * nx; p.vel.z -= vn * nz; hit = true; }
    }
  }
  for (const c of map.cylinders) {
    if (p.pos.y >= c.h) continue;
    const dx = p.pos.x - c.x, dz = p.pos.z - c.z;
    const d = Math.hypot(dx, dz);
    const min = c.r + R;
    if (d < min) {
      const nx = d > 1e-6 ? dx / d : 1, nz = d > 1e-6 ? dz / d : 0;
      p.pos.x = c.x + nx * min; p.pos.z = c.z + nz * min;
      const vn = p.vel.x * nx + p.vel.z * nz;
      if (vn < 0) { p.vel.x -= vn * nx; p.vel.z -= vn * nz; hit = true; }
    }
  }
  for (const b of extra.length ? [...map.boxes, ...extra] : map.boxes) {
    // 발이 윗면보다 STEP_UP 이상 아래에 있고 머리가 아랫면보다 위일 때만 옆면이 막는다
    if (p.pos.y >= b.maxY - C.STEP_UP || p.pos.y + C.PLAYER_HEIGHT <= b.minY) continue;
    const px = clamp(p.pos.x, b.minX, b.maxX), pz = clamp(p.pos.z, b.minZ, b.maxZ);
    const dx = p.pos.x - px, dz = p.pos.z - pz;
    const d = Math.hypot(dx, dz);
    if (d >= R) continue;
    if (d > 1e-6) {
      const nx = dx / d, nz = dz / d;
      p.pos.x = px + nx * R; p.pos.z = pz + nz * R;
      const vn = p.vel.x * nx + p.vel.z * nz;
      if (vn < 0) { p.vel.x -= vn * nx; p.vel.z -= vn * nz; hit = true; }
    } else {
      // 중심이 상자 안: 가장 가까운 면으로 밀어낸다
      const l = p.pos.x - b.minX, rr = b.maxX - p.pos.x, f = p.pos.z - b.minZ, bk = b.maxZ - p.pos.z;
      const m = Math.min(l, rr, f, bk);
      if (m === l) { p.pos.x = b.minX - R; p.vel.x = Math.min(0, p.vel.x); }
      else if (m === rr) { p.pos.x = b.maxX + R; p.vel.x = Math.max(0, p.vel.x); }
      else if (m === f) { p.pos.z = b.minZ - R; p.vel.z = Math.min(0, p.vel.z); }
      else { p.pos.z = b.maxZ + R; p.vel.z = Math.max(0, p.vel.z); }
      hit = true;
    }
  }
  return hit;
}

/** 데미지 적용 (근력·방어 배율, 소수점 버림). 사망 처리는 호출자가 hp 를 보고 한다. */
export function applyDamage(ctx: SimContext, v: Player, a: Player | null, base: number): number {
  const mult = (a ? C.atkMult(a.stats.atk) : 1) * C.defMult(v.stats.def);
  // 1.0×1.0 이 0.9999… 가 되어 내림이 한 칸 틀리는 것을 막는다
  let dmg = Math.max(1, Math.floor(base * mult + 1e-6));
  if (v.vest > 0) { const cut = Math.min(v.vest, Math.floor(dmg / 2)); v.vest -= cut; dmg -= cut; }
  v.hp = Math.max(0, v.hp - dmg);
  if (a) {
    v.lastHitBy = a.id;
    v.lastHitTick = ctx.tick;
    a.dmgDealt += dmg;
  }
  return dmg;
}

/** 리스폰: 위치·체력·상태 초기화 */
export function respawn(p: Player, x: number, y: number, z: number, yaw: number): void {
  p.pos.x = x; p.pos.y = y; p.pos.z = z;
  p.vel.x = p.vel.y = p.vel.z = 0;
  p.yaw = yaw;
  p.hp = p.maxHp;
  p.guard = C.GUARD_MAX;
  p.grounded = true;
  p.invuln = C.RESPAWN_INVULN_TICKS;
  p.move = null; p.comboIdx = 0; p.comboQueued = false; p.hitMask = 0; p.juggled = false;
  p.grabbing = -1; p.grabbedBy = -1; p.grabTarget = -1; p.mash = 0; p.holding = -1; p.haste = 0; p.vest = 0;
  p.burn = 0; p.slow = 0; p.bound = 0; p.open = 0; p.heat = 0; p.heatLeft = 0;
  p.cooldown = 0; p.ammo = ACCESSORIES[p.acc].ammo; p.reload = 0;
  p.consecBy = -1; p.consecCount = 0; p.airAtks = 0;
  setState(p, 'idle');
}
