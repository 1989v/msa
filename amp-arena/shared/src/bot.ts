// 봇: 사람과 같은 입력 파이프라인을 탄다. 서버(온라인)와 클라(연습 모드)가 같이 쓴다.
import { type Input, BTN_ATTACK, BTN_HEAVY, BTN_JUMP, BTN_GUARD, BTN_SPECIAL, BTN_DASH, BTN_PICKUP } from './input.ts';
import { type Player, canCharge, isActionable, powerFull } from './player.ts';
import { SUPERS } from './supers.ts';
import { BOMB_FUSE_TICKS, TOOLS, canTake, toolOf, type Item, type ItemKind, type ToolKind } from './items.ts';
import type { World } from './world.ts';
import { navOf, route, straight } from './nav.ts';
import { MOVES, PROJECTILE_MOVES } from './moves.ts';
import { ACCESSORIES } from './accessories.ts';
import { STYLES, allowedAccessory } from './styles.ts';
import * as C from './constants.ts';
import { RULES } from './rules.ts';
import { supportHeight } from './player.ts';

export interface BotMemory {
  targetId: number;
  retargetAt: number;
  guardUntil: number;
  strafeDir: number;
  strafeUntil: number;
  attackHold: number; // 버튼 눌림 토글용
  aggression: number; // 0.3~0.8
  restUntil: number;  // 이 틱까지는 치지 않고 옆을 돈다
  seekFrom: number;   // 물건을 쫓기 시작한 틱과 마지막으로 쫓은 틱
  seekSeen: number;
  skipToolsUntil: number; // 이 틱까지는 물건을 쫓지 않는다
  hopUntil: number;   // 틈을 뛰어 건너는 동안 뛴 쪽으로 계속 간다
  hopX: number;
  hopZ: number;
  chargeUntil: number; // 이 틱까지 강공 키를 누르고 힘을 모은다
}

export const newBotMemory = (rng: () => number): BotMemory => ({
  targetId: -1, retargetAt: 0, guardUntil: 0, strafeDir: rng() < 0.5 ? -1 : 1, strafeUntil: 0, attackHold: 0, aggression: 0.35 + rng() * 0.45, restUntil: 0, seekFrom: 0, seekSeen: -1000, skipToolsUntil: 0, hopUntil: 0, hopX: 0, hopZ: 0, chargeUntil: 0,
});

type Spot = { x: number; y: number; z: number };
/** 거기까지 가야 하는 거리. 길찾기가 있는 맵에서는 벽과 틈을 돌아가는 길이다. */
function wayTo(w: World, p: Player, to: Spot): number {
  const nav = navOf(w.map), d = Math.hypot(to.x - p.pos.x, to.z - p.pos.z);
  if (!nav || straight(nav, p.pos, to)) return d;
  return route(nav, p.pos, to, canHop(w, p))?.left ?? d + 40;
}

/** 틈을 뛰어 건널 수 있는가. 상자나 폭탄을 들면 달리지 못해서 모자란다. */
function canHop(w: World, p: Player): boolean {
  const held = w.heldKind(p);
  return !held || !!toolOf(held);
}

/** 곧장 갈 수 없는 곳으로 길을 따라 간다. 곧장 갈 수 있거나 길찾기가 없는 맵이면 false 이고, 부르는 쪽이 하던 대로 움직인다. */
function follow(w: World, p: Player, mem: BotMemory, out: Input, to: Spot): boolean {
  const nav = navOf(w.map);
  if (!nav) return false;
  if (!p.grounded || straight(nav, p.pos, to)) return false;
  const step = route(nav, p.pos, to, canHop(w, p));
  if (!step) return false;
  out.mx = step.dx; out.mz = step.dz;
  if (step.climb) {
    if (w.tick % 8 === 0) { out.btn |= BTN_JUMP; mem.hopUntil = w.tick + 40; mem.hopX = step.dx; mem.hopZ = step.dz; }
    return true;
  }
  if (!step.hop) { if (step.left > 5 && footing(w, p, step.dx, step.dz, 1.8)) out.btn |= BTN_DASH; return true; }
  out.btn |= BTN_DASH;
  // 가장자리에 다 와서 뛴다. 일찍 뛰면 그만큼 모자란다. 점프는 새로 눌러야 나가므로 한 틱씩 떼었다 누른다
  if (step.toEdge < 0.12 && w.tick % 2 === 0) { out.btn |= BTN_JUMP; mem.hopUntil = w.tick + 60; mem.hopX = step.dx; mem.hopZ = step.dz; }
  return true;
}

function pickTarget(w: World, p: Player): Player | null {
  let best: Player | null = null, bestD = Infinity;
  for (const q of w.players) {
    if (!q || q === p || !q.alive || q.state === 'dead' || (w.teams && q.team === p.team)) continue;
    let crowd = 0;
    if (RULES.botCrowd > 0) for (const o of w.players) if (o && o !== q && o !== p && o.alive && Math.hypot(o.pos.x - q.pos.x, o.pos.z - q.pos.z) < 2.6) crowd++;
    const d = wayTo(w, p, q.pos) + (q.invuln > 0 ? 6 : 0) + crowd * RULES.botCrowd;
    if (d < bestD) { bestD = d; best = q; }
  }
  return best;
}

const ATTACKING = new Set(['attack', 'dashAttack', 'jumpAttack', 'special', 'grabTry']);

/**
 * 그 방향 dist 미터 앞에 딛을 곳이 있나. 원형 벽 안쪽은 애초에 떨어질 데가 없다.
 * 점프대도 「딛을 곳 없음」으로 친다 — 벽 없는 맵에서 밟으면 12~13 으로 튕겨 올라가고,
 * 공중 조작이 틱당 5% 라 그 속도를 되돌리지 못해 그대로 장외로 날아간다(남은 자멸의 대부분이 이것이었다).
 */
function footing(w: World, p: Player, mx: number, mz: number, dist: number): boolean {
  if (w.map.wallRadius > 0 && p.pos.y < w.map.wallHeight) return true;
  // 끝 지점 하나만 보면 그 사이의 틈을 못 본다 — 달릴 때는 3m 앞을 보는데, 3m 틈 건너편 건물이 「딛을 곳」으로 잡혀
  // 그대로 틈으로 걸어 들어갔다. 가는 길을 반 미터마다 본다.
  for (let s = Math.min(dist, 0.5); ; s = Math.min(dist, s + 0.5)) {
    const x = p.pos.x + mx * s, z = p.pos.z + mz * s;
    for (const pad of w.map.pads) {
      if (Math.abs(pad.y - p.pos.y) < 1.5 && Math.hypot(x - pad.x, z - pad.z) < pad.r + 0.6) return false;
    }
    const probe = { pos: { x, y: p.pos.y, z } } as Player;
    if (supportHeight(w.map, probe, p.pos.y) <= p.pos.y - 3) return false;
    if (s >= dist) return true;
  }
}

/**
 * 낭떠러지 회피: 가려던 쪽에 바닥이 없으면 옆으로 튼다(±34°·±69°·±115°), 다 없으면 멈춘다.
 * 멈추는 것만으로는 모자라 방향을 트는 이유 — 멈춰 서 있으면 밀려서 떨어지고, 목표가 건너편이면 계속 벽에 붙어 있게 된다.
 * 앞을 보는 거리는 속도에 비례한다(달리기 6.2 m/s 는 0.9m 앞을 봐 봐야 0.15초라 이미 늦다).
 */
function avoidEdge(w: World, p: Player, out: Input): void {
  const len = Math.hypot(out.mx, out.mz);
  if (len < 1e-6) return;
  if (w.map.wallRadius > 0 && p.pos.y < w.map.wallHeight) return;
  const mx = out.mx / len, mz = out.mz / len;
  // 공중이면 「그 쪽으로 가면 착지할 데가 있나」를 본다 — 지상 발밑 검사는 발이 떠 있으면 뜻이 없다
  if (!p.grounded) {
    if (landingSpot(w, p, mx, mz, false)) return;
    for (let i = 1; i <= 12; i++) {
      const a = ((i % 2 ? 1 : -1) * Math.ceil(i / 2) * Math.PI) / 6; // ±30°, ±60°, … ±180°
      const c = Math.cos(a), s = Math.sin(a);
      const rx = mx * c - mz * s, rz = mx * s + mz * c;
      if (landingSpot(w, p, rx, rz, false)) { out.mx = rx; out.mz = rz; return; }
    }
    return;
  }
  const dist = 0.8 + Math.hypot(p.vel.x, p.vel.z) * 0.35;
  if (footing(w, p, mx, mz, dist)) return;
  for (const a of [0.6, -0.6, 1.2, -1.2, 2.0, -2.0]) {
    const c = Math.cos(a), s = Math.sin(a);
    const rx = mx * c - mz * s, rz = mx * s + mz * c;
    if (footing(w, p, rx, rz, dist)) { out.mx = rx; out.mz = rz; out.btn &= ~BTN_DASH; return; }
  }
  out.mx = 0; out.mz = 0; out.btn &= ~BTN_DASH;
}

/**
 * 뛰면 어디에 떨어지나. 광선 위에 발판이 하나라도 있으면 뛰던 앞 판이 무의미했던 이유 —
 * 3.6m 앞에 발판이 보여도 점프가 거기까지 안 닿으면 그냥 사이 빈 곳으로 떨어진다.
 * 그래서 **탄도로 착지 예상 지점을 구해** 그 자리에 딛을 곳이 있는지만 본다.
 * (스카이독 자멸 140건 중 138건이 「봇이 점프 버튼을 눌러서」였다.)
 */
function landingSpot(w: World, p: Player, mx: number, mz: number, jumping: boolean): boolean {
  if (w.map.wallRadius > 0 && p.pos.y < w.map.wallHeight) return true;
  const v0 = jumping ? C.jumpSpeed(p.stats.jmp) : p.vel.y;
  // 지금 높이로 돌아오는 데 걸리는 시간 (내려갈 곳이 더 낮으면 조금 더 날아가지만 짧게 잡는 편이 안전하다)
  const t = v0 > 0 ? (2 * v0) / C.GRAVITY : 0.25;
  const sp = Math.hypot(p.vel.x, p.vel.z);
  const apex = v0 > 0 ? (v0 * v0) / (2 * C.GRAVITY) : 0;
  const reach = Math.max(sp * t, 0.4);
  // 예상 지점 한 곳만 보면 모자란다 — 공중 조작으로 더 밀려 가고, 착지면이 낮으면 더 오래 난다.
  // 0.5~1.6배 구간이 **전부** 딛을 수 있어야 뛴다. 즉 봇은 틈을 건너뛰지 않는다(사람은 건넌다).
  for (const k of jumping ? [0.5, 0.9, 1.25, 1.6] : [1]) {
    const probe = { pos: { x: p.pos.x + mx * reach * k, y: p.pos.y, z: p.pos.z + mz * reach * k } } as Player;
    if (supportHeight(w.map, probe, p.pos.y + apex) <= p.pos.y - 3) return false;
  }
  return true;
}

/** 돌진·구르기 기술은 낭떠러지에서 자살 버튼이다 — 이동 거리만큼 앞(또는 뒤)에 바닥이 있어야 쓴다 */
function specialIsSafe(w: World, p: Player, moveId: string, nx: number, nz: number): boolean {
  const m = MOVES[moveId as keyof typeof MOVES];
  if (!m) return true;
  // 기술은 시작하면 수십 틱 동안 방향을 못 바꾼다. 그래서 **안 움직이는 기술도** 절벽 앞에서는 쓰지 않는다 —
  // 그 사이에 밀리거나 튕기면 회피 로직이 아예 못 돈다 (직업당 3종을 넣은 뒤 자멸의 1/4 이 state 'special' 이었다).
  if (!footing(w, p, nx, nz, 1.6)) return false;
  if (m.moveSpeed === 0 || m.moveUntil === 'none') return true;
  const ticks = m.moveUntil === 'active' ? m.startup + m.active : m.startup;
  const travel = Math.abs(m.moveSpeed) * (ticks / 60) + 0.5;
  const sign = m.moveSpeed > 0 ? 1 : -1;
  return footing(w, p, nx * sign, nz * sign, travel);
}

/** 휘두르면 닿는 거리 안에 서 있는 드럼통. 치면 터져서 자기가 날아간다. */
function barrelInReach(w: World, p: Player, reach: number): { x: number; z: number } | null {
  for (const it of w.items) {
    if (it.kind !== 'barrel' || it.heldBy >= 0 || it.airborne || it.hp <= 0 || Math.abs(it.y - p.pos.y) > 1.5) continue;
    if (Math.hypot(it.x - p.pos.x, it.z - p.pos.z) < reach + 1.1) return it;
  }
  return null;
}

export function botInput(w: World, p: Player, mem: BotMemory): Input {
  // 틈을 뛰어 건너는 동안에는 딴짓을 하지 않고 건너편으로 계속 간다
  if (w.tick < mem.hopUntil && (p.state === 'jump' || p.state === 'fall')) return { seq: w.tick, mx: mem.hopX, mz: mem.hopZ, btn: BTN_DASH };
  const kind = RULES.itemKeys && w.phase === 'play' && isActionable(p) ? w.heldKind(p) : null;
  const out = (kind && useTool(w, p, mem, kind)) || decide(w, p, mem);
  if (RULES.charge) {
    // 강공을 시작할 때 가끔 끝까지 모은다. 모으는 동안은 키를 누르고만 있는다
    if ((out.btn & BTN_HEAVY) !== 0 && isActionable(p) && w.rng() < 0.3) mem.chargeUntil = w.tick + RULES.charge.ticks + 24;
    if (w.tick < mem.chargeUntil && canCharge(p)) return { seq: w.tick, mx: out.mx, mz: out.mz, btn: BTN_HEAVY };
  }
  // 휘두르는 물건을 든 동안 강공 키는 던지기라서 약공으로 바꾸고, 기술은 쓸 수 없다
  if (RULES.itemKeys && p.holding >= 0 && (out.btn & BTN_HEAVY) !== 0 && toolOf(w.heldKind(p))?.wear === 'hit') out.btn = (out.btn & ~BTN_HEAVY) | BTN_ATTACK;
  // 일어나는 순간 이동 입력이 있으면 그쪽으로 3m 를 구른다. 구르는 동안은 방향을 못 바꾸니 그 길에 바닥이 있을 때만 구른다
  if ((p.state === 'down' || p.state === 'getup') && (out.mx !== 0 || out.mz !== 0)) {
    const l = Math.hypot(out.mx, out.mz);
    if (!footing(w, p, out.mx / l, out.mz / l, 3.6)) { out.mx = 0; out.mz = 0; }
  }
  return out;
}

/** 든 물건을 쓴다. 휘두르는 것이면 평소처럼 싸우라는 뜻으로 null 을 돌려준다. */
function useTool(w: World, p: Player, mem: BotMemory, kind: ItemKind): Input | null {
  const out: Input = { seq: w.tick, mx: 0, mz: 0, btn: 0 };
  const target = mem.targetId >= 0 ? w.players[mem.targetId] : undefined;
  if (!target || !target.alive || TOOLS[kind as ToolKind]?.wear === 'hit') return null;
  const dx = target.pos.x - p.pos.x, dz = target.pos.z - p.pos.z, d = Math.hypot(dx, dz) || 1;
  // 던지는 것은 높은 데서 던지면 더 멀리 간다
  const above = Math.max(0, p.pos.y - target.pos.y);
  const near = kind === 'spray' ? 2.2 : kind === 'pistol' ? 9 : kind === 'mine' ? 4 : 5.5 + above;
  const instant = kind === 'drink' || kind === 'vest';
  // 심지가 거의 다 탔으면 어디서든 던진다. 들고 있으면 손에서 터진다
  const burning = kind === 'bomb' && (w.items.find((it) => it.id === p.holding)?.fuse ?? BOMB_FUSE_TICKS) < 60;
  // 다가가면서 쓸 거리가 되면 쓴다. 던지는 것은 그쪽을 보고 던져야 하므로 방향키도 같이 누른다
  out.mx = dx / d; out.mz = dz / d;
  const level = Math.abs(target.pos.y - p.pos.y) < 1.5 || (above > 0 && !TOOLS[kind as ToolKind]?.chain.length);
  if (burning) { if (w.tick % 2 === 0) out.btn |= BTN_HEAVY; }
  else if (instant ? d > 2.5 || w.rng() < 0.05 : d < near && level) {
    if (w.rng() < (kind === 'pistol' ? 0.12 : 0.2)) out.btn |= instant || TOOLS[kind as ToolKind]?.chain.length ? BTN_ATTACK : BTN_HEAVY;
  } else if (follow(w, p, mem, out, target.pos)) return out;
  else if (d > 5) out.btn |= BTN_DASH;
  const throws = (out.btn & BTN_HEAVY) !== 0 || kind === 'pistol' && (out.btn & BTN_ATTACK) !== 0;
  if (!throws) avoidEdge(w, p, out);
  return out;
}

function decide(w: World, p: Player, mem: BotMemory): Input {
  const rng = w.rng;
  const tick = w.tick;
  const out: Input = { seq: tick, mx: 0, mz: 0, btn: 0 };
  if (w.phase !== 'play' || p.state === 'dead') return out;

  if (p.state === 'held') {
    // 연타 탈출: 격틱으로 누른다
    if (tick % 2 === 0) out.btn |= BTN_ATTACK;
    return out;
  }
  if (tick >= mem.retargetAt || mem.targetId < 0 || !w.players[mem.targetId]?.alive) {
    const t = pickTarget(w, p);
    mem.targetId = t ? t.id : -1;
    mem.retargetAt = tick + 120 + Math.floor(rng() * 120);
  }
  const target = mem.targetId >= 0 ? w.players[mem.targetId] : undefined;
  if (!target) return out;

  const dx = target.pos.x - p.pos.x, dz = target.pos.z - p.pos.z;
  const d = Math.hypot(dx, dz);
  const nx = d > 1e-6 ? dx / d : 0, nz = d > 1e-6 ? dz / d : 1;
  const acc = ACCESSORIES[p.acc];
  const combo = acc.id === 'none' ? STYLES[p.style].combo : acc.combo;
  const swing = RULES.itemKeys ? toolOf(w.heldKind(p)) : undefined;
  const ranged = acc.ranged && !swing;
  // 쏘는 무기는 탄이 닿는 거리 안에서 자리를 잡는다
  const range = (ranged && PROJECTILE_MOVES[combo[0]]?.range) || 12, stand = Math.min(9, range * 0.75);
  const reach = swing ? MOVES[swing.chain[0] ?? 'jab'].reach + 0.3 : ranged ? stand : MOVES[combo[0]].reach + 0.3;

  if (tick >= mem.strafeUntil) { mem.strafeDir = rng() < 0.5 ? -1 : 1; mem.strafeUntil = tick + 40 + Math.floor(rng() * 80); }

  // 체력이 낮으면 근처 하트를 먼저 줍는다
  if (p.hp < p.maxHp * 0.55 && isActionable(p)) {
    // 길을 찾아 다니는 맵에서는 방 안의 체력약까지 돌아가는 길이 길다
    let heart = null as Item | null, hd = w.map.nav ? 18 : 7;
    for (const it of w.items) {
      if (it.kind !== 'heart') continue;
      const hdist = wayTo(w, p, it);
      if (hdist < hd) { hd = hdist; heart = it; }
    }
    if (heart) {
      if (follow(w, p, mem, out, heart)) return out;
      const hx = heart.x - p.pos.x, hz = heart.z - p.pos.z, hl = Math.hypot(hx, hz) || 1;
      out.mx = hx / hl; out.mz = hz / hl;
      if (hd > 4) out.btn |= BTN_DASH;
      avoidEdge(w, p, out);
      return out;
    }
  }
  // 싸우는 중이 아니면 가까이 있는 쓸 물건을 주우러 간다
  if (RULES.itemKeys && isActionable(p) && p.holding < 0 && d > 2.6 && tick >= mem.skipToolsUntil) {
    let tool: Item | null = null, td = w.map.nav ? 9 : 6;
    for (const it of w.items) {
      if (!(toolOf(it.kind) || it.kind === 'bomb') || !canTake(it) || (!w.map.nav && Math.abs(it.y - p.pos.y) > 0.6) || Math.hypot(it.x - p.pos.x, it.z - p.pos.z) > td) continue;
      const dist = wayTo(w, p, it);
      if (dist < td) { td = dist; tool = it; }
    }
    if (tool) {
      const il = td || 1, ix = (tool.x - p.pos.x) / il, iz = (tool.z - p.pos.z) / il;
      // 틈 너머의 물건은 쫓아가지 않는다
      if (w.map.nav || td < 1 || footing(w, p, ix, iz, Math.min(td, 2))) {
        // 벽 너머에 있는 것이면 계속 벽에 부딪힌다. 오래 걸리면 한동안 잊는다
        if (tick - mem.seekSeen > 30) mem.seekFrom = tick;
        mem.seekSeen = tick;
        if (tick - mem.seekFrom > 150) mem.skipToolsUntil = tick + 400;
        if (follow(w, p, mem, out, tool)) return out;
        if (td > 0.9) { out.mx = ix; out.mz = iz; avoidEdge(w, p, out); }
        if (td < 1.2 && tick % 2 === 0) out.btn |= BTN_PICKUP;
        return out;
      }
    }
  }
  // 맨손이면 근처에 떨어진 쓸 수 있는 악세서리를 주우러 간다 (KO 드랍)
  if (p.acc === 'none' && isActionable(p) && p.holding < 0) {
    let item = null as { x: number; z: number } | null, id = 8;
    for (const it of w.items) {
      if (it.kind !== 'acc' || it.heldBy >= 0 || it.airborne || it.hp <= 0 || allowedAccessory(p.style, it.acc) !== it.acc) continue;
      const dist = Math.hypot(it.x - p.pos.x, it.z - p.pos.z);
      if (dist < id) { id = dist; item = it; }
    }
    if (item) {
      const ix = item.x - p.pos.x, iz = item.z - p.pos.z, il = Math.hypot(ix, iz) || 1;
      if (id > 0.9) { out.mx = ix / il; out.mz = iz / il; if (id > 4) out.btn |= BTN_DASH; avoidEdge(w, p, out); }
      if (id < 1.2 && tick % 2 === 0) out.btn |= BTN_PICKUP; // 격틱으로 눌러 엣지를 만든다
      return out;
    }
  }
  // 벽이나 틈 너머, 다른 층에 있으면 길을 따라 간다. 쏘는 무기는 같은 높이면 틈 너머로도 쏜다
  if (isActionable(p) && !(ranged && d < stand && Math.abs(target.pos.y - p.pos.y) < 1) && follow(w, p, mem, out, target.pos)) return out;
  // 상대가 누워 있으면 살짝 물러난다
  if (target.state === 'down' || target.state === 'getup') {
    if (d < 2.2) { out.mx = -nx; out.mz = -nz; avoidEdge(w, p, out); }
    return out;
  }

  if (d > reach) {
    // 접근 (옆걸음 섞어서)
    const sx = -nz * mem.strafeDir * 0.35, sz = nx * mem.strafeDir * 0.35;
    out.mx = nx + sx; out.mz = nz + sz;
    const l = Math.hypot(out.mx, out.mz); out.mx /= l; out.mz /= l;
    if (d > 5 && !ranged) out.btn |= BTN_DASH;
    if (p.grounded && (target.pos.y > p.pos.y + 0.6 ? rng() < 0.08 : rng() < 0.004) && landingSpot(w, p, out.mx, out.mz, true)) out.btn |= BTN_JUMP;
    avoidEdge(w, p, out);
    // 원거리는 사거리 안이면 쏜다
    if (ranged && d < Math.min(12, range) && isActionable(p) && rng() < 0.22) { out.btn |= BTN_ATTACK; out.mx = nx; out.mz = nz; } // 0.3 은 더블탭 봇이 KO 비 1.71 (밸런스 2차)
    return out;
  }

  // 근접 범위
  out.mx = 0; out.mz = 0;
  // 본격적인 반격 규칙에서는 가드를 끝까지 들고 있지 않고 도중에 반격한다
  if (RULES.counterMaster && p.state === 'guard' && p.counterT > 0 && rng() < RULES.botCounter) { out.btn |= BTN_ATTACK; return out; }
  if (tick < mem.guardUntil) { out.btn |= BTN_GUARD; return out; }
  if (isActionable(p)) {
    // 드럼통 옆에서는 휘두르지 않고 그 자리에서 벗어난다
    const barrel = barrelInReach(w, p, reach);
    if (barrel) {
      const bx = p.pos.x - barrel.x, bz = p.pos.z - barrel.z, bl = Math.hypot(bx, bz) || 1;
      out.mx = bx / bl; out.mz = bz / bl;
      avoidEdge(w, p, out);
      return out;
    }
    // 낭떠러지를 등지고 싸우지 않는다: 뒤로 날아갈 거리 안에 바닥이 없으면 상대 옆으로 돌아 나온다
    if (!footing(w, p, -nx, -nz, 2.8)) {
      for (const side of [mem.strafeDir, -mem.strafeDir]) {
        const sx = -nz * side * 0.85 + nx * 0.5, sz = nx * side * 0.85 + nz * 0.5;
        if (!footing(w, p, sx, sz, 1.6)) continue;
        out.mx = sx; out.mz = sz;
        // 돌아 나오는 동안에도 가끔은 친다. 치지 않으면 밀려나기만 한다
        if (rng() < 0.25) out.btn |= BTN_ATTACK;
        return out;
      }
    }
  }
  if (ATTACKING.has(target.state) && isActionable(p) && rng() < 0.3 * (1 - mem.aggression)) {
    mem.guardUntil = tick + 18 + Math.floor(rng() * 20);
    out.btn |= BTN_GUARD;
    return out;
  }
  if (p.state === 'guard' && p.counterT > 0 && rng() < RULES.botCounter) { out.btn |= BTN_ATTACK; return out; } // 막았으면 반격
  if (p.state === 'attack' || p.state === 'special') {
    if (RULES.botRest > 0) mem.restUntil = tick + Math.round(RULES.botRest * (1.4 - mem.aggression));
    // 사슬 이어가기: 같은 키를 격틱으로 눌러 엣지를 만든다. 약공 사슬 끝에 가끔 강공 피니시
    if (rng() < 0.75 && tick % 3 === 0) out.btn |= p.chain === 1 ? BTN_HEAVY : (p.comboIdx >= 1 && rng() < 0.3 ? BTN_HEAVY : BTN_ATTACK);
    return out;
  }
  if (tick < mem.restUntil && isActionable(p)) {
    // 숨 고르기: 상대를 보며 옆으로 돈다
    out.mx = -nz * mem.strafeDir - nx * 0.25; out.mz = nx * mem.strafeDir - nz * 0.25;
    avoidEdge(w, p, out);
    return out;
  }
  if (isActionable(p)) {
    const full = powerFull(p), special = full ? SUPERS[p.acc] : acc.id === 'none' ? STYLES[p.style].special : acc.special;
    if ((full || p.cooldown <= 0) && rng() < (full ? 0.2 : 0.12 * mem.aggression) && specialIsSafe(w, p, special, nx, nz)) { out.btn |= BTN_SPECIAL; out.mx = nx; out.mz = nz; return out; }
    if (rng() < 0.35 + mem.aggression * 0.4) { out.btn |= rng() < 0.3 ? BTN_HEAVY : BTN_ATTACK; out.mx = nx; out.mz = nz; return out; }
    // 아니면 옆으로 돈다
    out.mx = -nz * mem.strafeDir; out.mz = nx * mem.strafeDir;
    avoidEdge(w, p, out);
  }
  return out;
}
