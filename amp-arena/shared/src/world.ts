// 월드: 플레이어 전부 + 판정 + 투사체 + 아이템 + 매치 흐름. 서버가 권위로 돌리고, 클라는 자기 캐릭터만 예측한다.
import * as C from './constants.ts';
import { makeRng, yawFromDir, dirX, dirZ } from './math.ts';
import { type Input, EMPTY_INPUT } from './input.ts';
import { POISE_MEMORY, POISE_STAGGER, RULES } from './rules.ts';
import { MOVES, type MoveId, type MoveDef, isActiveAt, PROJECTILE_MOVES, DIVES, AIR_LOOP_HITSTUN, CRATE_HIT, BOMB_HIT, BARREL_HIT, TOOL_HIT, FIRE_HIT } from './moves.ts';
import { MAPS, type MapDef, type MapId, type Spawn, type Box, type Pad, type CrateSpot } from './maps.ts';
import { MODES, type ModeDef, type ModeId } from './modes.ts';
import { type Player, type SimContext, type Stats, stepPlayer, createPlayer, canBeHit, isCounter, isSolid, applyDamage, setState, respawn, facingX, facingZ, supportHeight, sanitizeStatDelta, applyStatDelta, TOOL_CHAIN, isCharged, gainPower } from './player.ts';
import { ACCESSORIES, type AccessoryId } from './accessories.ts';
import type { StyleId } from './styles.ts';
import { allowedAccessory, statsForStyle } from './styles.ts';
import { ownerOf } from './traits.ts';
import { isSuper } from './supers.ts';
import {
  type Item, type ItemKind, createItem, CRATE_RESPAWN_TICKS, CRATE_BREAK_RADIUS, BOMB_FUSE_TICKS, BOMB_RADIUS, HEART_HEAL, BARREL_RADIUS, BARREL_RESPAWN_TICKS,
  BARREL_PUSH_SPEED, BARREL_FRICTION, ACC_DESPAWN_TICKS,
  PICKUP_RANGE, THROW_ITEM_VEL_H, THROW_ITEM_VEL_V,
  toolOf, canTake, BURSTS, MINE_ARM_TICKS, MINE_LIFE_TICKS, MINE_RADIUS, FLASH_RADIUS, FLASH_STUN_TICKS, FIRE_RADIUS, FIRE_TICKS, FIRE_EVERY, HASTE_TICKS, VEST_POINTS,
} from './items.ts';

export interface Projectile {
  id: number; owner: number; move: MoveId;
  x: number; y: number; z: number; vx: number; vz: number;
  life: number; radius: number; hitMask: number; pierce: boolean;
  /** 던진 사람에게 되돌아가는 중이다 (traits.ts 의 comeback). */
  back?: boolean;
  /** 힘을 다 모아 쏜 것이다 (rules.ts 의 charge). */
  boost?: boolean;
  /** 같이 나간 탄끼리 같은 번호 (rules.ts 의 volleyOnce). */
  volley?: number;
  /** 같이 나간 탄이 되돌아오며 이미 친 상대 (비트). 나보다 먼저 돌아선 탄이 친 사람을 또 치지 않는다. */
  spent?: number;
}

export type HitKind = 'hit' | 'guard' | 'guardBreak' | 'throw' | 'wall';
export type WorldEvent =
  /** big 은 힘을 다 모은 강공이나 필살기에 맞았다는 뜻이다. */
  | { t: 'hit'; a: number; v: number; dmg: number; x: number; y: number; z: number; kind: HitKind; launch: boolean; big?: true }
  | { t: 'ko'; a: number; v: number; cause: 'hit' | 'fall' | 'throw' }
  | { t: 'grab'; a: number; v: number }
  | { t: 'respawn'; id: number; /** 떨어졌다가 체력을 잃고 돌아온 것이다. 잃은 체력과, 떨어뜨린 사람(없으면 -1). */ fell?: { lost: number; by: number } }
  | { t: 'wave'; n: number; of: number }
  | { t: 'phase'; phase: 'countdown' | 'play' | 'ended' }
  | { t: 'shot'; id: number; x: number; y: number; z: number; move: MoveId }
  | { t: 'pickup'; id: number; item: number; kind: ItemKind }
  | { t: 'explode'; x: number; y: number; z: number }
  | { t: 'crateBreak'; x: number; y: number; z: number; drop: ItemKind | null }
  | { t: 'use'; id: number; kind: ItemKind }                                       // 놓거나 마시거나 입었다
  | { t: 'toolBreak'; id: number; kind: ItemKind; x: number; y: number; z: number } // 쥔 물건을 다 썼다
  | { t: 'flash'; x: number; y: number; z: number; mask: number }                 // 섬광탄이 터졌다. mask 는 굳은 사람들
  | { t: 'ignite'; x: number; y: number; z: number }                              // 화염병이 깨져 불이 붙었다
  | { t: 'heal'; id: number; amount: number }
  | { t: 'pad'; id: number; x: number; y: number; z: number }
  | { t: 'accDrop'; id: number; acc: AccessoryId; x: number; y: number; z: number } // KO 로 악세서리가 떨어졌다
  | { t: 'equip'; id: number; acc: AccessoryId }                                  // 떨어진 악세서리를 주워 들었다
  | { t: 'end'; ranking: RankEntry[] };

export interface RankEntry { id: number; name: string; team: number; kos: number; deaths: number; dmg: number; alive: boolean; hp: number; rank: number; win: boolean }

export interface WorldConfig { mapId: MapId; modeId: ModeId; seconds: number; seed: number; items?: boolean /* 기본 true. false 면 노템전 */ }

/** 힘을 다 모은 강공: 막을 수 없고, 원래 띄우지 않는 것도 띄운다. */
const charged = (m: MoveDef): MoveDef => {
  const c = RULES.charge;
  if (!c) return m;
  const fan = (PROJECTILE_MOVES[m.id as MoveId]?.fanCount ?? 1) > 1;
  return { ...m, damage: m.damage * (fan ? c.fanMult : c.mult), guardBreak: true, effect: 'launch', ...(m.effect === 'launch' ? {} : { launchH: c.launchH, launchV: c.launchV }) };
};

/** 되돌아오는 탄이 상대를 꿰뚫고 더 나아가는 틱. 그래야 돌아오는 길에 그 상대를 뒤에서 한 번 더 친다. */
const PASS_TICKS = 7;

export class World implements SimContext {
  tick = 0;
  phase: 'countdown' | 'play' | 'ended' = 'countdown';
  phaseT = 0;
  timeLeft: number;
  /** 협동 시나리오의 지금 물결 (1부터). 다른 모드에서는 늘 1 */
  wave = 1;
  map: MapDef;
  mode: ModeDef;
  teams: boolean;
  players: (Player | undefined)[] = new Array(C.MAX_PLAYERS).fill(undefined);
  projectiles: Projectile[] = [];
  items: Item[] = [];
  nextProjId = 1;
  nextItemId = 1;
  crateTimers: number[] = [];
  barrelTimers: number[] = [];
  /** 맵의 pickups 자리마다: 다음에 놓기까지 남은 틱, 지금 놓여 있는 물건의 id(-1 이면 없음). */
  pickupTimers: number[] = [];
  pickupItems: number[] = [];
  /** 지연 보상(틱) — 플레이어별. 방장이 왕복 지연으로 정한다. 0 이면(연습·게스트 예측) 현재 위치로 판정한다 */
  latency: number[] = [];
  /** 최근 HISTORY_TICKS 틱의 위치 고리 — [id][tick % HISTORY_TICKS] = {tick, x, y, z} */
  private hist: ({ tick: number; x: number; y: number; z: number } | undefined)[][] = [];
  events: WorldEvent[] = [];
  rng: () => number;
  score: [number, number] = [0, 0];
  ranking: RankEntry[] = [];
  readonly cfg: WorldConfig;

  constructor(cfg: WorldConfig) {
    this.cfg = cfg;
    this.map = MAPS[cfg.mapId];
    this.mode = MODES[cfg.modeId];
    this.teams = this.mode.teams;
    this.timeLeft = Math.max(30, cfg.seconds) * C.TICK_RATE;
    this.rng = makeRng(cfg.seed);
    // 노템전이면 상자·드럼통을 놓지 않는다. 하트·폭탄은 상자에서만 나오므로 같이 사라진다.
    // (KO 악세서리 드랍은 「악세전」 규칙 몫이라 여기서 막지 않는다)
    if (cfg.items !== false) {
      this.map.crates.forEach((c, i) => {
        this.items.push(createItem(this.nextItemId++, 'crate', c.x, c.y, c.z, i));
        this.crateTimers[i] = 0;
      });
      this.map.barrels.forEach((c, i) => {
        this.items.push(createItem(this.nextItemId++, 'barrel', c.x, c.y, c.z, i));
        this.barrelTimers[i] = 0;
      });
      (this.map.pickups ?? []).forEach((s, i) => { this.pickupTimers[i] = (s.firstSec ?? s.everySec) * C.TICK_RATE; this.pickupItems[i] = -1; });
    }
  }

  addPlayer(id: number, name: string, team: number, acc: AccessoryId, bot: boolean, style: StyleId = 'fighter', statsDelta?: Partial<Stats>): Player {
    // 진행으로 분배한 스탯은 여기서 다시 검사한다 — 명단은 클라이언트가 만든 값이라 상한을 믿지 않는다
    const stats = applyStatDelta(statsForStyle(style), sanitizeStatDelta(statsDelta));
    // 협동에서는 봇이 물결마다 한 번만 눕는다(목숨 1). 사람은 시나리오 전체에 걸쳐 mode.lives.
    const lives = this.mode.waves && bot ? 1 : this.mode.lives;
    const p = createPlayer(id, name, this.teams ? team : 0, allowedAccessory(style, acc), bot, lives, style, stats);
    const s = this.spawnFor(p);
    p.pos.x = s.x; p.pos.y = s.y; p.pos.z = s.z;
    p.yaw = yawFromDir(-s.x, -s.z);
    this.players[id] = p;
    return p;
  }

  removePlayer(id: number): void {
    const p = this.players[id];
    if (!p) return;
    this.releaseGrabs(p);
    if (p.holding >= 0) this.dropHeld(p);
    this.players[id] = undefined;
  }

  get alivePlayers(): Player[] {
    return this.players.filter((p): p is Player => !!p && p.alive);
  }

  spawnFor(p: Player): Spawn {
    const all = this.map.spawns;
    const pool = this.teams ? all.filter((s) => s.team === p.team) : all;
    const list = pool.length ? pool : all;
    let best = list[p.id % list.length], bestD = -1;
    for (const s of list) {
      let dmin = Infinity;
      for (const q of this.players) {
        if (!q || q === p || q.state === 'dead') continue;
        dmin = Math.min(dmin, Math.hypot(q.pos.x - s.x, q.pos.z - s.z));
      }
      if (dmin > bestD) { bestD = dmin; best = s; }
    }
    return best;
  }

  /** 한 틱. inputs[id] 가 없으면 그 플레이어의 마지막 입력을 다시 쓴다. */
  step(inputs: (Input | undefined)[]): WorldEvent[] {
    this.events = [];
    this.tick++;
    this.phaseT++;
    if (this.phase === 'countdown' && this.phaseT >= C.COUNTDOWN_TICKS) this.setPhase('play');
    else if (this.phase === 'play') this.timeLeft--;
    for (const p of this.players) {
      if (!p) continue;
      const input = inputs[p.id] ?? p.lastInput ?? EMPTY_INPUT;
      stepPlayer(this, p, input);
    }
    if (this.phase === 'play') this.stepBurning();
    this.syncHeld();
    this.separatePlayers();
    this.pushBarrels();
    this.recordHistory();
    if (this.phase === 'play') {
      this.resolveHits();
      this.stepProjectiles();
      this.stepItems();
    }
    this.handleDeaths();
    if (this.phase === 'play' && this.mode.waves) this.stepWaves();
    if (this.phase === 'play') this.checkEnd();
    return this.events;
  }

  private recordHistory(): void {
    for (const p of this.players) {
      if (!p) continue;
      const ring = this.hist[p.id] ?? (this.hist[p.id] = new Array(C.HISTORY_TICKS));
      ring[this.tick % C.HISTORY_TICKS] = { tick: this.tick, x: p.pos.x, y: p.pos.y, z: p.pos.z };
    }
  }

  /** 걸어서 드럼통을 민다 — 입력 방향 앞에 바닥의 드럼통이 붙어 있으면 그쪽으로 미끄러진다 (2026-09-12 「밀리는 오브젝트」) */
  private pushBarrels(): void {
    for (const p of this.players) {
      if (!p || p.state === 'dead' || p.state === 'held') continue;
      const inp = p.lastInput;
      const m = Math.hypot(inp.mx, inp.mz);
      if (m < 0.3) continue;
      for (const it of this.items) {
        if (it.kind !== 'barrel' || it.heldBy >= 0 || it.airborne || it.hp <= 0) continue;
        const dx = it.x - p.pos.x, dz = it.z - p.pos.z, d = Math.hypot(dx, dz);
        if (d < 1e-6 || d > 0.45 + C.PLAYER_RADIUS + 0.15 || Math.abs(it.y - p.pos.y) > 1.0) continue;
        if ((dx * inp.mx + dz * inp.mz) / (d * m) < 0.4) continue; // 앞쪽에 있을 때만
        it.vx = (dx / d) * BARREL_PUSH_SPEED; it.vz = (dz / d) * BARREL_PUSH_SPEED;
      }
    }
  }

  /** ticksAgo 틱 전의 위치 (기록이 없으면 지금 위치). 지연 보상용 — 공격자가 봤던 시점의 상대 위치 */
  posAgo(p: Player, ticksAgo: number): { x: number; y: number; z: number } {
    const n = Math.min(Math.max(0, Math.round(ticksAgo)), C.LAG_COMP_MAX_TICKS);
    if (n <= 0) return p.pos;
    const want = this.tick - n;
    const ring = this.hist[p.id];
    if (!ring) return p.pos;
    const e = ring[((want % C.HISTORY_TICKS) + C.HISTORY_TICKS) % C.HISTORY_TICKS];
    if (e && e.tick === want) return e;
    // 그 틱 기록이 없으면(막 들어온 플레이어) 가장 오래된 기록으로
    let oldest: { tick: number; x: number; y: number; z: number } | undefined;
    for (const r of ring) if (r && (!oldest || r.tick < oldest.tick)) oldest = r;
    return oldest ?? p.pos;
  }

  /** 클라 예측: 내 캐릭터만 한 틱 돌린다 (판정 없음). */
  stepLocal(id: number, input: Input): void {
    const p = this.players[id];
    if (!p) return;
    stepPlayer(this, p, input);
    if (p.state === 'held') this.syncHeld();
  }

  private setPhase(ph: 'countdown' | 'play' | 'ended'): void {
    this.phase = ph;
    this.phaseT = 0;
    this.events.push({ t: 'phase', phase: ph });
  }

  // ---- SimContext ----
  onWallHit(p: Player): void {
    const a = this.players[p.lastHitBy] ?? null;
    const dmg = applyDamage(this, p, a, C.THROW_WALL_BONUS);
    this.events.push({ t: 'hit', a: a ? a.id : -1, v: p.id, dmg, x: p.pos.x, y: p.pos.y + C.BODY_HEIGHT, z: p.pos.z, kind: 'wall', launch: false });
    if (p.hp <= 0) this.kill(p, 'throw', a);
  }

  onFall(p: Player): void {
    if (p.state === 'dead') {
      p.vel.x = p.vel.y = p.vel.z = 0; p.grounded = true;
      return;
    }
    const lost = Math.round(p.maxHp * RULES.fallCost);
    if (lost > 0 && p.hp > lost) this.climbBack(p, lost);
    else this.kill(p, 'fall', null);
  }

  /** 떨어진 사람이 체력을 잃고 상대에게서 가장 먼 자리로 돌아온다. */
  private climbBack(p: Player, lost: number): void {
    const by = p.lastHitBy !== p.id && this.tick - p.lastHitTick <= C.KO_CREDIT_TICKS ? this.players[p.lastHitBy] : undefined;
    if (by) by.dmgDealt += lost;
    this.releaseGrabs(p);
    if (p.holding >= 0) this.dropHeld(p);
    const left = p.hp - lost, s = this.spawnFor(p);
    respawn(p, s.x, s.y, s.z, yawFromDir(-s.x, -s.z));
    p.hp = left;
    this.events.push({ t: 'respawn', id: p.id, fell: { lost, by: by ? by.id : -1 } });
  }

  onProjectile(p: Player, move: MoveId, volley = 0): void {
    const spec = PROJECTILE_MOVES[move];
    if (!spec) return;
    const boost = isCharged(p), n = spec.fanCount + (boost && spec.fanCount > 1 ? RULES.charge!.extra : 0);
    const group = RULES.volleyOnce && n > 1 ? { volley: this.nextProjId } : {};
    const ox = p.pos.x + facingX(p) * 0.6, oz = p.pos.z + facingZ(p) * 0.6, oy = p.pos.y + C.HIT_HEIGHT;
    for (let i = 0; i < n; i++) {
      const off = (n > 1 ? ((i - (n - 1) / 2) * spec.fanDeg) / (n - 1) : 0) + volley * (spec.turn ?? 0);
      const yaw = p.yaw + (off * Math.PI) / 180;
      this.projectiles.push({
        id: this.nextProjId++, owner: p.id, move,
        x: ox, y: oy, z: oz, vx: dirX(yaw) * spec.speed, vz: dirZ(yaw) * spec.speed,
        life: Math.ceil((spec.range / spec.speed) * C.TICK_RATE), radius: spec.radius, hitMask: 0, pierce: spec.pierce ?? false, ...(boost ? { boost } : {}), ...group,
      });
    }
    this.events.push({ t: 'shot', id: p.id, x: ox, y: oy, z: oz, move });
  }

  /** 바닥에 놓인 상자(1m)·드럼통(0.9×1.1m)은 상자로 막힌다 (들려 있거나 날아가는 중이면 아니다) */
  solidCrates(): Box[] {
    const out: Box[] = [];
    for (const it of this.items) {
      if ((it.kind !== 'crate' && it.kind !== 'barrel') || it.heldBy >= 0 || it.airborne || it.hp <= 0) continue;
      const r = it.kind === 'barrel' ? 0.45 : 0.5, h = it.kind === 'barrel' ? 1.1 : 1;
      out.push({ minX: it.x - r, maxX: it.x + r, minY: it.y, maxY: it.y + h, minZ: it.z - r, maxZ: it.z + r });
    }
    return out;
  }

  onPad(p: Player, pad: Pad): void {
    this.events.push({ t: 'pad', id: p.id, x: pad.x, y: pad.y, z: pad.z });
  }

  tryPickup(p: Player): boolean {
    let best: Item | null = null, bestD = PICKUP_RANGE;
    for (const it of this.items) {
      if (!canTake(it)) continue;
      if (it.kind === 'acc' && allowedAccessory(p.style, it.acc) !== it.acc) continue; // 내 직업이 못 드는 것은 줍지 않는다
      if (Math.abs(it.y - p.pos.y) > 1.5) continue;
      const d = Math.hypot(it.x - p.pos.x, it.z - p.pos.z);
      if (d < bestD) { bestD = d; best = it; }
    }
    if (!best) return false;
    if (best.kind === 'acc') return this.equip(p, best);
    best.heldBy = p.id;
    best.vx = best.vy = best.vz = 0;
    if (best.kind === 'bomb' && best.fuse < 0) best.fuse = BOMB_FUSE_TICKS;
    p.holding = best.id;
    this.events.push({ t: 'pickup', id: p.id, item: best.id, kind: best.kind });
    return true;
  }

  /** 떨어진 악세서리를 주워 든다. 이미 든 것이 있으면 그 자리에 내려놓는다(바꿔 들기) */
  private equip(p: Player, it: Item): boolean {
    if (p.acc !== 'none') {
      const old = createItem(this.nextItemId++, 'acc', p.pos.x, p.pos.y, p.pos.z);
      old.acc = p.acc; old.fuse = ACC_DESPAWN_TICKS;
      this.items.push(old);
    }
    p.acc = it.acc;
    p.ammo = ACCESSORIES[it.acc].ammo; p.reload = 0;
    it.hp = 0;
    this.items = this.items.filter((x) => x.hp > 0);
    this.events.push({ t: 'equip', id: p.id, acc: p.acc });
    return true;
  }

  dropHeld(p: Player): void {
    const it = this.items.find((i) => i.id === p.holding);
    p.holding = -1;
    if (!it) return;
    it.heldBy = -1;
    it.x = p.pos.x + facingX(p) * 0.7; it.z = p.pos.z + facingZ(p) * 0.7; it.y = p.pos.y + 0.6;
    it.vx = 0; it.vz = 0; it.vy = 0;
    it.airborne = true;
    it.thrownBy = -1;
  }

  heldKind(p: Player): ItemKind | null {
    return p.holding >= 0 ? this.items.find((i) => i.id === p.holding)?.kind ?? null : null;
  }

  wearHeld(p: Player): void {
    const it = this.items.find((i) => i.id === p.holding);
    if (!it || --it.hp > 0) return;
    p.holding = -1; it.heldBy = -1;
    p.comboIdx = 99; // 없어진 물건으로 다음 타를 이어 치지 않는다
    this.events.push({ t: 'toolBreak', id: p.id, kind: it.kind, x: p.pos.x + facingX(p) * 0.6, y: p.pos.y + 1.1, z: p.pos.z + facingZ(p) * 0.6 });
  }

  useHeld(p: Player): void {
    const it = this.items.find((i) => i.id === p.holding);
    if (!it) return;
    if (it.kind === 'drink') { p.haste = HASTE_TICKS; it.hp = 0; }
    else if (it.kind === 'vest') { p.vest = VEST_POINTS; it.hp = 0; }
    else if (it.kind === 'mine') {
      it.x = p.pos.x + facingX(p) * 0.5; it.z = p.pos.z + facingZ(p) * 0.5; it.y = p.pos.y + 0.3;
      it.vx = it.vy = it.vz = 0; it.airborne = true; it.thrownBy = p.id;
    } else return;
    p.holding = -1; it.heldBy = -1;
    this.events.push({ t: 'use', id: p.id, kind: it.kind });
  }

  throwHeld(p: Player): void {
    const it = this.items.find((i) => i.id === p.holding);
    p.holding = -1;
    if (!it) return;
    it.heldBy = -1;
    it.x = p.pos.x + facingX(p) * 0.8; it.z = p.pos.z + facingZ(p) * 0.8; it.y = p.pos.y + 1.6;
    it.vx = facingX(p) * THROW_ITEM_VEL_H + p.vel.x * 0.5; it.vz = facingZ(p) * THROW_ITEM_VEL_H + p.vel.z * 0.5; it.vy = THROW_ITEM_VEL_V;
    it.airborne = true;
    it.thrownBy = p.id;
  }

  // ---- 판정 ----
  private resolveHits(): void {
    for (const a of this.players) {
      if (!a || !a.move) continue;
      if (a.state !== 'attack' && a.state !== 'special' && a.state !== 'dashAttack' && a.state !== 'jumpAttack') continue;
      const m = MOVES[a.move];
      if (PROJECTILE_MOVES[a.move] || m.damage <= 0) continue;
      const active = m.activeUntilLand ? a.t >= m.startup : isActiveAt(m, a.t);
      if (!active) continue;
      // 다단 히트: 일정 틱마다 같은 상대를 다시 때릴 수 있다 (회전 발차기)
      const last = m.finisher > 0 && a.t >= m.startup + m.active - m.finisher;
      if (last ? a.t === m.startup + m.active - m.finisher : m.multiHit > 0 && a.t > m.startup && (a.t - m.startup) % m.multiHit === 0) a.hitMask = 0;
      const blow: MoveDef = last ? { ...m, effect: 'launch', damage: m.finishDamage } : isCharged(a) ? charged(m) : m;
      const fx = facingX(a), fz = facingZ(a);
      const cx = a.pos.x + fx * m.reach, cz = a.pos.z + fz * m.reach;
      const cy = a.pos.y + (a.state === 'jumpAttack' ? 0.3 : C.HIT_HEIGHT);
      const rr = (m.radius + C.BODY_RADIUS) ** 2;
      const arcCos = m.arcDeg >= 360 ? -2 : Math.cos((m.arcDeg / 2) * (Math.PI / 180));
      const lag = this.latency[a.id] ?? 0; // 지연 보상: 상대는 공격자가 봤던 시점(왕복 지연 + 보간 지연)의 위치로 판정한다
      for (const v of this.players) {
        if (!v || v === a || !canBeHit(v) || (a.hitMask & (1 << v.id)) !== 0) continue;
        if ((v.state === 'launched' || v.state === 'thrown') && v.juggled) continue;
        const vp = lag > 0 ? this.posAgo(v, lag) : v.pos;
        const dx = vp.x - cx, dy = vp.y + C.BODY_HEIGHT - cy, dz = vp.z - cz;
        if (dx * dx + dy * dy + dz * dz > rr) continue;
        if (arcCos > -2) {
          const ddx = vp.x - a.pos.x, ddz = vp.z - a.pos.z;
          const d = Math.hypot(ddx, ddz);
          if (d > 1e-6 && (ddx * fx + ddz * fz) / d < arcCos) continue;
        }
        if (a.hitMask === 0 && a.chain === TOOL_CHAIN && a.state === 'attack' && toolOf(this.heldKind(a))?.wear === 'hit') this.wearHeld(a);
        a.hitMask |= 1 << v.id;
        this.hitPlayer(a, v, blow, a.pos.x, a.pos.z);
        // 내리꽂은 발이 닿으면 그 자리에서 살짝 튀어 오른다. 그대로 지나가면 상대를 등지게 된다
        const dive = a.state === 'jumpAttack' ? DIVES[a.move] : undefined;
        if (dive && dive.bounce > 0) { a.vel.x *= 0.1; a.vel.z *= 0.1; a.vel.y = dive.bounce; }
      }
      for (const it of this.items) {
        if ((it.kind !== 'crate' && it.kind !== 'barrel') || it.heldBy >= 0 || it.hp <= 0) continue;
        // 상자·드럼통은 몸에서 판정 중심까지 이어지는 선분에 걸리면 맞는다 — 붙어 서서 때려도 들어간다 (2차 소감: 판정이 좁다)
        if (Math.abs(it.y + 0.5 - cy) > 1.2) continue;
        const sx = a.pos.x, sz = a.pos.z, ex = cx, ez = cz;
        const lx = ex - sx, lz = ez - sz, ll = lx * lx + lz * lz;
        const tt = ll > 1e-6 ? Math.max(0, Math.min(1, ((it.x - sx) * lx + (it.z - sz) * lz) / ll)) : 0;
        const qx = sx + lx * tt, qz = sz + lz * tt;
        if (Math.hypot(it.x - qx, it.z - qz) > m.radius + 0.75) continue;
        this.hitCrate(it, a, blow.damage);
      }
    }
  }

  /** 몸에 붙은 불이 체력을 깎는다. 이것만으로는 쓰러지지 않는다. */
  private stepBurning(): void {
    for (const p of this.players) {
      if (!p || p.burn <= 0) continue;
      const burn = RULES.traits[p.burnFrom]?.burn;
      if (!burn || p.state === 'dead') { p.burn = 0; continue; }
      p.burn--;
      if (p.burn % burn.every === 0) this.sting(p, this.players[p.burnBy] ?? null, burn.damage);
    }
  }

  /** 쓰러뜨리지 않는 피해. 체력 1 은 남긴다. 실제로 준 양을 돌려준다. */
  private sting(v: Player, a: Player | null, damage: number): number {
    const dealt = Math.min(damage, Math.max(0, v.hp - 1));
    v.hp -= dealt;
    if (a && a !== v) a.dmgDealt += dealt;
    return dealt;
  }

  /** 던진 것이 주인에게 되돌아간다. 오는 길에 만나는 상대를 한 번씩 더 친다. */
  private comeBack(pr: Projectile, owner: Player): void {
    pr.back = true; pr.pierce = true; pr.hitMask = pr.spent ?? 0; pr.life = C.TICK_RATE * 2;
    const speed = Math.hypot(pr.vx, pr.vz), dx = owner.pos.x - pr.x, dz = owner.pos.z - pr.z, d = Math.hypot(dx, dz) || 1;
    pr.vx = (dx / d) * speed; pr.vz = (dz / d) * speed;
  }

  /** 탄이 터진 자리 둘레의 다른 상대도 함께 맞는다. */
  private splash(pr: Projectile, owner: Player | null, m: MoveDef, splash: { radius: number; mult: number }): void {
    for (const v of this.players) {
      if (!v || v.id === pr.owner || !canBeHit(v) || (pr.hitMask & (1 << v.id)) !== 0) continue;
      if (Math.hypot(v.pos.x - pr.x, v.pos.z - pr.z) > splash.radius || Math.abs(v.pos.y + C.BODY_HEIGHT - pr.y) > 1.6) continue;
      pr.hitMask |= 1 << v.id;
      this.hitPlayer(owner, v, { ...m, damage: m.damage * splash.mult }, pr.x, pr.z, pr);
    }
  }

  /** 모아 쏘거나 쏟아붓는 탄은 같이 나간 것끼리 한 사람을 한 번만 맞힌다. 붙어서 쏘면 여러 발이 한꺼번에 박히기 때문이다. 규칙(volleyOnce)으로 모든 탄에 켤 수 있다. */
  private spendVolley(pr: Projectile, victim: number, pouring: boolean): void {
    if (pr.volley !== undefined) for (const q of this.projectiles) {
      if (q.volley !== pr.volley) continue;
      if (pr.back) q.spent = (q.spent ?? 0) | (1 << victim);
      if (q.back === pr.back) q.hitMask |= 1 << victim;
    }
    if (!pouring && !pr.boost) return;
    // 같은 틱에 나간 탄은 남은 시간이 같다. 이번 틱에 이미 움직인 것과 아직인 것이 1 차이 난다
    for (const q of this.projectiles) if (q.owner === pr.owner && q.move === pr.move && (pouring ? Math.abs(q.life - pr.life) <= 1 : q.boost && q.back === pr.back)) q.hitMask |= 1 << victim;
  }

  private stepProjectiles(): void {
    const keep: Projectile[] = [];
    for (const pr of this.projectiles) {
      pr.x += pr.vx * C.DT; pr.z += pr.vz * C.DT; pr.life--;
      let dead = pr.life <= 0;
      const owner = this.players[pr.owner] ?? null;
      const from = ownerOf(pr.move), trait = from && RULES.traits[from.acc];
      const full = pr.boost ? charged(MOVES[pr.move]) : MOVES[pr.move];
      const m = pr.back && trait?.comeback ? { ...full, damage: full.damage * trait.comeback } : full;
      if (pr.back) {
        if (!owner || owner.state === 'dead' || Math.hypot(owner.pos.x - pr.x, owner.pos.z - pr.z) < 0.7) dead = true;
        else { const speed = Math.hypot(pr.vx, pr.vz), dx = owner.pos.x - pr.x, dz = owner.pos.z - pr.z, d = Math.hypot(dx, dz); pr.vx = (dx / d) * speed; pr.vz = (dz / d) * speed; }
      }
      let returned = false;
      const pouring = (PROJECTILE_MOVES[pr.move]?.every ?? 0) > 0;
      if (!dead) {
        for (const v of this.players) {
          if (!v || v.id === pr.owner || !canBeHit(v) || (pr.hitMask & (1 << v.id)) !== 0) continue;
          // 쏟아붓는 탄은 날아가고 있는 사람을 다시 띄우지 않는다
          if (pouring && (v.state === 'launched' || v.state === 'thrown')) continue;
          const dx = v.pos.x - pr.x, dy = v.pos.y + C.BODY_HEIGHT - pr.y, dz = v.pos.z - pr.z;
          if (dx * dx + dy * dy + dz * dz > (pr.radius + C.BODY_RADIUS) ** 2) continue;
          pr.hitMask |= 1 << v.id;
          this.spendVolley(pr, v.id, pouring);
          if (this.hitPlayer(owner, v, m, pr.x - pr.vx * 0.1, pr.z - pr.vz * 0.1, pr)) { returned = true; break; }
          if (trait?.comeback && !pr.back && !pr.pierce) pr.life = Math.min(pr.life, PASS_TICKS);
          else if (!pr.pierce) { dead = true; break; }
        }
      }
      if (!dead) {
        for (const it of this.items) {
          if ((it.kind !== 'crate' && it.kind !== 'barrel') || it.heldBy >= 0 || it.hp <= 0) continue;
          if (Math.hypot(it.x - pr.x, it.z - pr.z) < pr.radius + 0.6 && Math.abs(it.y + 0.5 - pr.y) < 0.9) { this.hitCrate(it, owner, m.damage); if (!PROJECTILE_MOVES[pr.move]?.pierce) { dead = true; break; } }
        }
      }
      if (!dead) {
        const map = this.map;
        if (map.wallRadius > 0 && Math.hypot(pr.x, pr.z) > map.wallRadius) dead = true;
        for (const c of map.cylinders) if (Math.hypot(pr.x - c.x, pr.z - c.z) < c.r + pr.radius && pr.y < c.h) dead = true;
        for (const b of map.boxes) if (pr.x > b.minX && pr.x < b.maxX && pr.z > b.minZ && pr.z < b.maxZ && pr.y > b.minY && pr.y < b.maxY) dead = true;
      }
      if (dead && !returned) {
        if (trait?.splash && pr.life > 0) this.splash(pr, owner, m, trait.splash);
        if (trait?.comeback && !pr.back && owner && owner.state !== 'dead') { this.comeBack(pr, owner); dead = false; }
      }
      if (!dead) keep.push(pr);
    }
    this.projectiles = keep;
  }

  // ---- 아이템 ----
  private groundAt(x: number, y: number, z: number, prevY: number): number {
    return supportHeight(this.map, { pos: { x, y, z } } as Player, prevY);
  }

  private stepItems(): void {
    // 없어진 아이템은 hp 0 으로 표시만 하고 마지막에 한 번 걸러 낸다 — 폭발·파괴가 도중에 드랍을 넣거나 남을 지워도 안전하다
    // (전에는 폭탄에 부서진 상자가 keep 목록에 다시 들어가 hp 0 인 채 남았다)
    for (const it of this.items) {
      if (it.hp <= 0) continue;
      if (it.heldBy >= 0) {
        const h = this.players[it.heldBy];
        if (!h || h.holding !== it.id || h.state === 'dead') { it.heldBy = -1; it.airborne = true; it.thrownBy = -1; if (h) { it.x = h.pos.x; it.z = h.pos.z; it.y = h.pos.y + 0.5; } }
        else { it.x = h.pos.x; it.z = h.pos.z; it.y = h.pos.y + 1.9; }
      } else if (it.airborne) {
        const prevY = it.y;
        it.vy -= C.GRAVITY * C.DT;
        it.x += it.vx * C.DT; it.y += it.vy * C.DT; it.z += it.vz * C.DT;
        // 날아가다 플레이어에 맞으면
        if (it.thrownBy >= 0) {
          for (const v of this.players) {
            if (!v || v.id === it.thrownBy || !canBeHit(v)) continue;
            const th = this.players[it.thrownBy];
            if (Math.hypot(v.pos.x - it.x, v.pos.z - it.z) < 0.75 && it.y > v.pos.y - 0.2 && it.y < v.pos.y + 1.9) {
              if (it.kind === 'crate') this.breakCrate(it, th ?? null, true);
              else if (it.kind === 'barrel') this.explode(it);
              else if (BURSTS.has(it.kind)) this.burst(it);
              else if (toolOf(it.kind) && it.kind !== 'mine') this.bump(it, v, th ?? null);
              else { it.vx = 0; it.vz = 0; it.vy = Math.min(it.vy, 0); }
              break;
            }
          }
        }
        if (it.hp > 0) {
          const wallR = this.map.wallRadius;
          if (wallR > 0 && Math.hypot(it.x, it.z) > wallR - 0.4) { const k = (wallR - 0.4) / Math.hypot(it.x, it.z); it.x *= k; it.z *= k; it.vx = 0; it.vz = 0; }
          // 던진 것은 벽을 지나가지 않는다
          if (RULES.itemKeys && this.inWall(it)) { it.x -= it.vx * C.DT; it.z -= it.vz * C.DT; it.vx = 0; it.vz = 0; }
          const g = this.groundAt(it.x, it.y, it.z, prevY);
          if (it.vy <= 0 && it.y <= g + 1e-4) {
            it.y = g; it.vy = 0; it.airborne = false;
            if (it.kind === 'crate' && it.thrownBy >= 0) this.breakCrate(it, this.players[it.thrownBy] ?? null, true);
            else if (it.kind === 'barrel' && it.thrownBy >= 0) this.explode(it);
            else if (BURSTS.has(it.kind) && it.thrownBy >= 0) this.burst(it);
            else if (it.kind === 'mine' && it.thrownBy >= 0) { it.fuse = MINE_LIFE_TICKS; it.lastHitBy = it.thrownBy; }
            it.vx = 0; it.vz = 0; it.thrownBy = -1;
          }
          if (it.y < this.map.fallY) it.hp = 0;
        }
      }
      else if (it.kind === 'barrel' && (it.vx !== 0 || it.vz !== 0)) {
        // 밀린 드럼통: 바닥을 미끄러지다 선다. 발판 밖으로 나가면 떨어진다
        it.x += it.vx * C.DT; it.z += it.vz * C.DT;
        it.vx *= BARREL_FRICTION; it.vz *= BARREL_FRICTION;
        if (Math.hypot(it.vx, it.vz) < 0.05) { it.vx = 0; it.vz = 0; }
        const wallR = this.map.wallRadius;
        if (wallR > 0 && Math.hypot(it.x, it.z) > wallR - 0.5) { const k = (wallR - 0.5) / Math.hypot(it.x, it.z); it.x *= k; it.z *= k; it.vx = 0; it.vz = 0; }
        const g = this.groundAt(it.x, it.y, it.z, it.y);
        if (g < it.y - 0.05) it.airborne = true; else if (g > it.y) it.y = g;
      }
      if (it.hp > 0 && it.kind === 'acc' && it.fuse > 0) {
        it.fuse--;
        if (it.fuse <= 0) it.hp = 0; // 25초 안에 안 주우면 사라진다
      }
      if (it.hp > 0 && it.kind === 'bomb' && it.fuse >= 0) {
        it.fuse--;
        if (it.fuse <= 0) this.explode(it);
      }
      if (it.hp > 0 && it.kind === 'mine' && it.fuse > 0) {
        if (--it.fuse === 0) it.hp = 0;
        else if (it.fuse < MINE_LIFE_TICKS - MINE_ARM_TICKS && this.players.some((v) => v && v.id !== it.lastHitBy && canBeHit(v) && Math.hypot(v.pos.x - it.x, v.pos.z - it.z) < 0.8 && Math.abs(v.pos.y - it.y) < 0.5)) this.explode(it);
      }
      if (it.hp > 0 && it.kind === 'fire') {
        if (--it.fuse <= 0) it.hp = 0;
        else if (it.fuse % FIRE_EVERY === 0) {
          const by = this.players[it.lastHitBy] ?? null;
          for (const v of this.players) {
            if (!v || !canBeHit(v) || Math.hypot(v.pos.x - it.x, v.pos.z - it.z) > FIRE_RADIUS || Math.abs(v.pos.y - it.y) > 0.7) continue;
            this.hitPlayer(by && by.id !== v.id ? by : null, v, FIRE_HIT, it.x, it.z);
          }
        }
      }
      if (it.hp > 0 && it.kind === 'heart' && !it.airborne) {
        for (const v of this.players) {
          if (!v || v.state === 'dead' || !v.alive) continue;
          if (Math.hypot(v.pos.x - it.x, v.pos.z - it.z) < 0.9 && Math.abs(v.pos.y - it.y) < 1.2) {
            const before = v.hp;
            v.hp = Math.min(v.maxHp, v.hp + HEART_HEAL * RULES.health);
            this.events.push({ t: 'heal', id: v.id, amount: v.hp - before });
            it.hp = 0;
            break;
          }
        }
      }
    }
    this.items = this.items.filter((x) => x.hp > 0);
    // 상자·드럼통 재생성 (자리에 사람이 없을 때)
    this.respawnSpots(this.crateTimers, this.map.crates, 'crate');
    this.respawnSpots(this.barrelTimers, this.map.barrels, 'barrel');
    this.placePickups();
  }

  /** 정해진 자리에 체력약·폭탄을 간격마다 놓는다. 놓인 것이 손대지 않은 채 있으면 기다린다. */
  private placePickups(): void {
    const spots = this.map.pickups;
    if (!spots) return;
    for (let i = 0; i < this.pickupTimers.length; i++) {
      const s = spots[i];
      const placed = this.pickupItems[i] >= 0 ? this.items.find((it) => it.id === this.pickupItems[i]) : undefined;
      if (placed && placed.heldBy < 0 && placed.fuse < 0 && Math.hypot(placed.x - s.x, placed.z - s.z) < 1) continue;
      this.pickupItems[i] = -1;
      if (--this.pickupTimers[i] > 0) continue;
      const kind = Array.isArray(s.kind) ? s.kind[Math.floor(this.rng() * s.kind.length)]! : s.kind;
      const it = createItem(this.nextItemId++, kind, s.x, s.y, s.z);
      this.items.push(it);
      this.pickupItems[i] = it.id;
      this.pickupTimers[i] = s.everySec * C.TICK_RATE;
    }
  }

  /** 물건이 벽이나 발판의 옆면 속에 들어가 있는가. 윗면에 막 닿는 것은 땅에 내려앉는 것이라 세지 않는다. */
  private inWall(it: Item): boolean {
    return this.map.boxes.some((b) => it.x > b.minX && it.x < b.maxX && it.z > b.minZ && it.z < b.maxZ && it.y < b.maxY - 0.35 && it.y > b.minY);
  }

  /** 던진 물건에 맞았다. 한 번 쓴 만큼 닳고 그 자리에 떨어진다. */
  private bump(it: Item, v: Player, by: Player | null): void {
    this.hitPlayer(by, v, TOOL_HIT, it.x - it.vx * 0.1, it.z - it.vz * 0.1);
    it.vx *= -0.15; it.vz *= -0.15; it.vy = 1.5; it.thrownBy = -1;
    if (--it.hp <= 0) this.events.push({ t: 'toolBreak', id: by ? by.id : -1, kind: it.kind, x: it.x, y: it.y, z: it.z });
  }

  /** 섬광탄이나 화염병이 터진다. */
  private burst(it: Item): void {
    it.hp = 0;
    if (it.kind === 'molotov') {
      const fire = createItem(this.nextItemId++, 'fire', it.x, this.groundAt(it.x, it.y, it.z, it.y), it.z);
      fire.fuse = FIRE_TICKS; fire.lastHitBy = it.thrownBy;
      if (fire.y > this.map.fallY) this.items.push(fire);
      this.events.push({ t: 'ignite', x: it.x, y: it.y, z: it.z });
      return;
    }
    let mask = 0;
    for (const v of this.players) {
      if (!v || v.id === it.thrownBy || !canBeHit(v) || !v.grounded || v.state === 'guard' || v.state === 'held') continue;
      if (Math.hypot(v.pos.x - it.x, v.pos.z - it.z) > FLASH_RADIUS || Math.abs(v.pos.y - it.y) > 2) continue;
      this.releaseGrabs(v);
      v.move = null;
      setState(v, 'stun');
      v.t = C.STUN_TICKS - FLASH_STUN_TICKS;
      mask |= 1 << v.id;
    }
    this.events.push({ t: 'flash', x: it.x, y: it.y, z: it.z, mask });
  }

  private respawnSpots(timers: number[], spots: CrateSpot[], kind: ItemKind): void {
    for (let i = 0; i < timers.length; i++) {
      if (timers[i] <= 0) continue;
      timers[i]--;
      if (timers[i] > 0) continue;
      const c = spots[i];
      const blocked = this.players.some((p) => p && Math.hypot(p.pos.x - c.x, p.pos.z - c.z) < 1.5);
      if (blocked) { timers[i] = 60; continue; }
      this.items.push(createItem(this.nextItemId++, kind, c.x, c.y, c.z, i));
    }
  }

  /** 상자·드럼통 타격. 내구도가 다하면 상자는 부서지고 드럼통은 터진다 */
  private hitCrate(it: Item, a: Player | null, dmg: number): void {
    if (it.hp <= 0) return;
    if (a && it.lastHitBy === a.id && this.tick - it.lastHitTick < 10) return;
    it.lastHitBy = a ? a.id : -1;
    it.lastHitTick = this.tick;
    it.hp -= Math.max(1, dmg);
    if (it.hp <= 0) {
      if (it.kind === 'barrel') this.explode(it); else this.breakCrate(it, a, false);
      this.items = this.items.filter((x) => x.hp > 0);
    }
  }

  /** 상자 파괴: 던져진 것이면 주변 피해, 드랍 굴림, 자리 재생성 예약. hp 0 으로 표시하면 stepItems 끝에서 없어진다 */
  private breakCrate(it: Item, by: Player | null, thrown: boolean): void {
    it.hp = 0;
    if (thrown) {
      for (const v of this.players) {
        if (!v || !canBeHit(v) || (by && v.id === by.id)) continue;
        if (Math.hypot(v.pos.x - it.x, v.pos.z - it.z) < CRATE_BREAK_RADIUS && Math.abs(v.pos.y + C.BODY_HEIGHT - it.y) < 1.6) this.hitPlayer(by, v, CRATE_HIT, it.x, it.z);
      }
    }
    let r = this.rng(), drop: ItemKind | null = null;
    for (const [kind, chance] of RULES.crateDrops) {
      if (r < chance) { drop = kind; break; }
      r -= chance;
    }
    if (drop) {
      const d = createItem(this.nextItemId++, drop, it.x, it.y, it.z);
      d.airborne = true; d.vy = 2; d.y = it.y + 0.5;
      this.items.push(d);
    }
    if (it.spot >= 0) this.crateTimers[it.spot] = CRATE_RESPAWN_TICKS;
    this.events.push({ t: 'crateBreak', x: it.x, y: it.y + 0.5, z: it.z, drop });
  }

  /** 폭탄·드럼통 폭발: 반경 안 플레이어 피해(던진/때린 사람이 주체, 자신도 맞는다), 반경 안 상자는 부서지고 드럼통은 연쇄로 터진다 */
  private explode(it: Item): void {
    it.hp = 0;
    const barrel = it.kind === 'barrel', mine = it.kind === 'mine';
    if (barrel && it.spot >= 0) this.barrelTimers[it.spot] = BARREL_RESPAWN_TICKS;
    const radius = barrel ? BARREL_RADIUS : mine ? MINE_RADIUS : BOMB_RADIUS, hit = barrel ? BARREL_HIT : BOMB_HIT;
    const by = this.players[it.thrownBy >= 0 ? it.thrownBy : it.lastHitBy] ?? null;
    for (const v of this.players) {
      if (!v || !canBeHit(v)) continue;
      if (Math.hypot(v.pos.x - it.x, v.pos.z - it.z) < radius && Math.abs(v.pos.y - it.y) < 2.5) {
        if (v.holding === it.id) v.holding = -1;
        this.hitPlayer(by && by.id !== v.id ? by : null, v, hit, it.x, it.z);
      }
    }
    const crates: Item[] = [], chain: Item[] = [];
    for (const c of this.items) {
      if (c === it || c.heldBy >= 0 || c.hp <= 0 || (c.kind !== 'crate' && c.kind !== 'barrel')) continue;
      if (Math.hypot(c.x - it.x, c.z - it.z) >= radius) continue;
      c.hp = 0; // 먼저 표시해야 연쇄가 서로를 다시 터뜨리지 않는다
      (c.kind === 'crate' ? crates : chain).push(c);
    }
    for (const c of crates) this.breakCrate(c, by, false);
    this.events.push({ t: 'explode', x: it.x, y: it.y + 0.5, z: it.z });
    for (const b of chain) { if (by) b.lastHitBy = by.id; this.explode(b); }
  }

  /** 타격 적용: 가드 → 데미지 → 반응(경직/띄움) → 사망. shot 은 날아와 맞은 탄이고, 그 탄을 되돌려 보냈으면 true 다. */
  private hitPlayer(a: Player | null, v: Player, m: MoveDef, ox: number, oz: number, shot?: Projectile): boolean {
    let dx = v.pos.x - ox, dz = v.pos.z - oz;
    const d = Math.hypot(dx, dz);
    if (d < 1e-6) { dx = a ? facingX(a) : 0; dz = a ? facingZ(a) : 1; } else { dx /= d; dz /= d; }
    const hx = (v.pos.x + ox) / 2, hz = (v.pos.z + oz) / 2, hy = v.pos.y + C.BODY_HEIGHT;
    const acc = ACCESSORIES[v.acc];
    const from = ownerOf(m.id), trait = from && RULES.traits[from.acc], strong = from?.kind === 'heavy' || from?.kind === 'special';
    if (v.state === 'guard' && !m.guardBreak) {
      const toA = -dx * facingX(v) + -dz * facingZ(v);
      if (toA >= Math.cos((acc.guardAngleDeg / 2) * (Math.PI / 180))) {
        const shield = RULES.traits[v.acc];
        if (shot && shield?.reflect) {
          // 막은 탄이 막은 사람의 것이 되어 온 길을 되돌아간다
          shot.owner = v.id; shot.vx = -shot.vx; shot.vz = -shot.vz; shot.hitMask = 0; shot.back = false; shot.pierce = false; shot.life = C.TICK_RATE;
          v.counterT = RULES.counterWindow;
          this.events.push({ t: 'hit', a: a ? a.id : -1, v: v.id, dmg: 0, x: hx, y: hy, z: hz, kind: 'guard', launch: false });
          return true;
        }
        v.guard -= m.damage * C.GUARD_COST_MULT * (trait?.guardDrain ?? 1);
        const chipped = trait?.chip ? this.sting(v, a, Math.round(m.damage * trait.chip)) : 0;
        v.vel.x = dx * m.push * 0.6; v.vel.z = dz * m.push * 0.6;
        if (v.guard <= 0) {
          if (acc.guardCrushImmune) { v.guard = 1; }
          else {
            v.guard = 0;
            setState(v, 'stun');
            this.events.push({ t: 'hit', a: a ? a.id : -1, v: v.id, dmg: 0, x: hx, y: hy, z: hz, kind: 'guardBreak', launch: false });
            return false;
          }
        }
        v.counterT = RULES.counterWindow; // 막았다 — 이 안에 공격 키를 누르면 반격기
        this.events.push({ t: 'hit', a: a ? a.id : -1, v: v.id, dmg: chipped, x: hx, y: hy, z: hz, kind: 'guard', launch: false });
        if (shield?.repel && a && !shot && a.grounded && a.state !== 'special') {
          // 때린 쪽이 튕겨 나가 잠깐 굳는다. 기술은 튕겨 내지 못한다
          a.move = null; a.hitstunLeft = shield.repel; a.vel.x = -dx * 4; a.vel.z = -dz * 4;
          setState(a, 'hitstun');
        }
        return false;
      }
    }
    // 슈퍼아머: 발동~지속 중인 강공격은 경타에 끊기지 않는다 (데미지는 받는다)
    const vm = v.move ? MOVES[v.move] : null;
    const armored = !!vm && vm.superArmor && (v.state === 'attack' || v.state === 'special') && v.t < vm.startup + vm.active && m.effect === 'hitstun' && v.grounded;
    if (!armored) {
      this.releaseGrabs(v);
      // 쥐고 쓰는 물건은 넘어질 때만 놓친다
      if (v.holding >= 0 && !(RULES.itemKeys && toolOf(this.heldKind(v)))) this.dropHeld(v);
    }
    const wasAir = v.state === 'launched' || v.state === 'thrown' || (!v.grounded && !RULES.airFlinch);
    let mult = v.open > 0 ? v.openMult : 1;
    if (trait && a) {
      if (trait.back && dx * facingX(v) + dz * facingZ(v) > 0.4) mult *= trait.back;
      if (trait.tip && Math.hypot(v.pos.x - a.pos.x, v.pos.z - a.pos.z) >= trait.tip.from) mult *= trait.tip.mult;
      if (trait.heat) {
        mult *= 1 + trait.heat.step * a.heat;
        a.heat = Math.min(trait.heat.max, a.heat + 1); a.heatLeft = trait.heat.ticks;
      }
      if (trait.refund && from!.kind !== 'special') a.cooldown = Math.max(0, a.cooldown - trait.refund);
    }
    const dmg = applyDamage(this, v, a, m.damage * mult);
    const ultimate = isSuper(m.id), big = ultimate || (shot ? !!shot.boost : !!a && isCharged(a));
    // 필살기로 준 피해로는 게이지가 차지 않는다. 맞은 쪽은 찬다
    gainPower(ultimate ? null : a, v, dmg);
    if (trait && strong) {
      if (trait.burn) { v.burn = trait.burn.ticks; v.burnBy = a ? a.id : -1; v.burnFrom = from!.acc; }
      if (trait.slow) { v.slow = trait.slow.ticks; v.slowMult = trait.slow.mult; }
      if (trait.bind) v.bound = trait.bind;
      if (trait.open && from!.kind === 'special') { v.open = trait.open.ticks; v.openMult = trait.open.mult; }
    }
    if (a && v.consecBy === a.id) v.consecCount++; else { v.consecBy = a ? a.id : -1; v.consecCount = 1; }
    const kb = v.consecCount >= C.CONSEC_HIT_KNOCKBACK_FROM ? RULES.consecKnock : 1;
    v.poiseTaken = (this.tick - v.poiseAt > POISE_MEMORY ? 0 : v.poiseTaken) + dmg;
    v.poiseAt = this.tick;
    const countered = RULES.counterMaster && !!a && isCounter(a);
    const sure = !a || a.state === 'special' || a.state === 'jumpAttack' || m.guardBreak || countered;
    const held = RULES.poise > 0 && !wasAir && !sure && m.effect === 'launch' && v.poiseTaken < RULES.poise;
    const launch = (m.effect === 'launch' && !held) || wasAir || countered;
    if (launch) v.poiseTaken = 0;
    this.events.push({ t: 'hit', a: a ? a.id : -1, v: v.id, dmg, x: hx, y: hy, z: hz, kind: 'hit', launch, ...(big ? { big } : {}) });
    if (v.hp <= 0) { this.kill(v, 'hit', a); return false; }
    if (armored) return false;
    // 맞은 쪽으로 돌려 세운다. 시선을 따로 보내는 플레이어(1인칭)는 화면이 돌아가면 안 되니 그대로 둔다
    if (v.lastInput.look === undefined) v.yaw = yawFromDir(-dx, -dz);
    if (launch) {
      if (v.holding >= 0) this.dropHeld(v);
      v.vel.x = dx * m.launchH * kb; v.vel.z = dz * m.launchH * kb; v.vel.y = m.launchV;
      v.grounded = false;
      v.juggled = wasAir;
      v.move = null;
      setState(v, 'launched');
    } else {
      const push = (held ? POISE_STAGGER.push : m.push) * kb;
      const fromAir = a?.state === 'jumpAttack' && !!RULES.air[a.style];
      v.airTaken = (v.state === 'hitstun' ? v.airTaken : 0) + (fromAir ? 1 : 0);
      v.hitstunLeft = held ? POISE_STAGGER.hitstun : fromAir && v.airTaken > 2 ? AIR_LOOP_HITSTUN : m.hitstun;
      v.vel.x = dx * push; v.vel.z = dz * push;
      v.move = null;
      setState(v, 'hitstun');
    }
    return false;
  }

  private releaseGrabs(v: Player): void {
    if (v.grabbedBy >= 0) {
      const g = this.players[v.grabbedBy];
      if (g && g.grabbing === v.id) { g.grabbing = -1; if (g.state === 'grabbing' || g.state === 'throw') setState(g, 'idle'); }
      v.grabbedBy = -1;
      if (v.state === 'held') setState(v, 'idle');
    }
    if (v.grabbing >= 0) {
      const h = this.players[v.grabbing];
      if (h && h.grabbedBy === v.id) { h.grabbedBy = -1; if (h.state === 'held') setState(h, 'idle'); }
      v.grabbing = -1;
    }
  }

  kill(v: Player, cause: 'hit' | 'fall' | 'throw', a: Player | null): void {
    if (v.state === 'dead') return;
    v.hp = 0;
    v.deaths++;
    let credit = a;
    if (!credit && v.lastHitBy >= 0 && this.tick - v.lastHitTick <= C.KO_CREDIT_TICKS) credit = this.players[v.lastHitBy] ?? null;
    if (credit && credit.id === v.id) credit = null;
    if (credit && this.teams && credit.team === v.team) {
      credit.kos--; // 아군 KO: 팀 점수 없이 KO 만 깎인다 (팀전에서도 아군이 맞는다, 2차 소감)
    } else if (credit) {
      credit.kos++;
      if (this.teams) this.score[credit.team]++;
    } else if (cause === 'fall') {
      v.kos--;
    }
    this.releaseGrabs(v);
    if (v.holding >= 0) this.dropHeld(v);
    if (cause !== 'fall' && v.acc !== 'none') {
      // 들고 있던 악세서리가 그 자리에 떨어진다 — 주운 사람이 든다(원래 주인도). 낙사는 같이 떨어져 없어진다
      const d = createItem(this.nextItemId++, 'acc', v.pos.x, v.pos.y, v.pos.z);
      d.acc = v.acc; d.fuse = ACC_DESPAWN_TICKS;
      d.airborne = true; d.vy = 3; d.vx = (this.rng() - 0.5) * 2; d.vz = (this.rng() - 0.5) * 2;
      this.items.push(d);
      this.events.push({ t: 'accDrop', id: v.id, acc: v.acc, x: v.pos.x, y: v.pos.y + 0.8, z: v.pos.z });
      v.acc = 'none'; v.ammo = 0; v.reload = 0;
    }
    v.move = null;
    setState(v, 'dead');
    if (this.mode.lives > 0) {
      v.lives--;
      if (v.lives <= 0) v.alive = false;
    }
    this.events.push({ t: 'ko', a: credit ? credit.id : -1, v: v.id, cause });
  }

  private handleDeaths(): void {
    for (const p of this.players) {
      if (!p || p.state !== 'dead') continue;
      if (this.mode.respawn && p.alive && this.phase === 'play' && p.t >= C.DEAD_TICKS + C.RESPAWN_WAIT_TICKS) {
        const s = this.spawnFor(p);
        respawn(p, s.x, s.y, s.z, yawFromDir(-s.x, -s.z));
        this.events.push({ t: 'respawn', id: p.id });
      }
    }
  }

  private syncHeld(): void {
    for (const p of this.players) {
      if (!p || p.state !== 'held') continue;
      const g = this.players[p.grabbedBy];
      if (!g) continue;
      p.pos.x = g.pos.x + facingX(g) * C.GRAB_HOLD_OFFSET;
      p.pos.z = g.pos.z + facingZ(g) * C.GRAB_HOLD_OFFSET;
      p.pos.y = g.pos.y;
      p.yaw = g.yaw + Math.PI;
      p.grounded = g.grounded;
    }
  }

  private separatePlayers(): void {
    const ps = this.players;
    const minD = C.PLAYER_RADIUS * 2;
    for (let i = 0; i < ps.length; i++) {
      const a = ps[i];
      if (!a || !isSolid(a)) continue;
      for (let j = i + 1; j < ps.length; j++) {
        const b = ps[j];
        if (!b || !isSolid(b)) continue;
        if (Math.abs(a.pos.y - b.pos.y) > 1.2) continue;
        const dx = b.pos.x - a.pos.x, dz = b.pos.z - a.pos.z;
        const d = Math.hypot(dx, dz);
        if (d >= minD) continue;
        const nx = d > 1e-6 ? dx / d : 1, nz = d > 1e-6 ? dz / d : 0;
        const push = (minD - d) / 2;
        a.pos.x -= nx * push; a.pos.z -= nz * push;
        b.pos.x += nx * push; b.pos.z += nz * push;
      }
    }
  }

  /**
   * 협동 물결. 블루(봇)가 다 누우면 다음 물결이 더 세게 온다 — 물결마다 체력·공격 +1 (5까지).
   * 사람이 목숨을 다 쓰면 checkEnd 가 끝낸다.
   */
  private stepWaves(): void {
    const bots = this.players.filter((p): p is Player => !!p && p.bot);
    if (!bots.length || bots.some((p) => p.alive)) return;
    if (this.wave >= (this.mode.waves ?? 1)) {
      this.score[0] = 1; this.score[1] = 0; // 사람 승
      this.ranking = this.computeRanking();
      this.setPhase('ended');
      this.events.push({ t: 'end', ranking: this.ranking });
      return;
    }
    this.wave++;
    const boost = Math.min(5, this.wave - 1);
    for (const b of bots) {
      b.lives = 1; b.alive = true;
      // 물결이 올라갈수록 세진다. maxHp 는 스탯에서 나오므로 같이 올리고 hp 를 꽉 채운다.
      b.stats = applyStatDelta(b.stats, { hp: boost, atk: boost });
      b.maxHp = C.hpFromStat(b.stats.hp) * RULES.health;
      const s = this.spawnFor(b);
      respawn(b, s.x, s.y, s.z, yawFromDir(-s.x, -s.z));
      b.hp = b.maxHp;
    }
    this.events.push({ t: 'wave', n: this.wave, of: this.mode.waves ?? 1 });
  }

  private checkEnd(): void {
    let end = this.timeLeft <= 0;
    // 협동은 「블루가 다 누웠다」로 끝나지 않는다 — 그건 물결 넘김이다. 사람이 다 나가면 끝.
    if (!end && this.mode.waves) {
      const humans = this.players.filter((p): p is Player => !!p && !p.bot);
      if (humans.length && humans.every((p) => !p.alive)) { this.score[0] = 0; this.score[1] = 1; end = true; }
    } else if (!end && this.mode.lives > 0) {
      const alive = this.alivePlayers;
      const total = this.players.filter((p) => !!p).length;
      if (total > 1) {
        if (this.teams) end = new Set(alive.map((p) => p.team)).size <= 1;
        else end = alive.length <= 1;
      }
    }
    if (end) {
      this.ranking = this.computeRanking();
      this.setPhase('ended');
      this.events.push({ t: 'end', ranking: this.ranking });
    }
  }

  computeRanking(): RankEntry[] {
    const list = this.players.filter((p): p is Player => !!p);
    const survival = this.mode.lives > 0;
    const survivalKey = (p: Player) => (p.alive && p.state !== 'dead' ? 1 + p.hp / p.maxHp : -1);
    list.sort((a, b) => {
      if (this.teams && this.score[a.team] !== this.score[b.team]) return this.score[b.team] - this.score[a.team];
      if (survival) {
        const ka = survivalKey(a), kb = survivalKey(b);
        if (ka !== kb) return kb - ka;
      }
      if (a.kos !== b.kos) return b.kos - a.kos;
      if (a.deaths !== b.deaths) return a.deaths - b.deaths;
      return b.dmgDealt - a.dmgDealt;
    });
    let winTeam = -1;
    if (this.teams) winTeam = this.score[0] === this.score[1] ? -1 : this.score[0] > this.score[1] ? 0 : 1;
    return list.map((p, i) => ({
      id: p.id, name: p.name, team: p.team, kos: p.kos, deaths: p.deaths, dmg: p.dmgDealt, alive: p.alive && p.state !== 'dead', hp: p.hp,
      rank: i + 1, win: this.teams ? p.team === winTeam : i === 0,
    }));
  }
}
