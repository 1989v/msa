// 봇 길찾기. 건물이 여럿이고 방과 계단이 있는 맵에서 벽을 돌아가고, 계단을 오르고, 틈을 뛰어 건너는 길을 찾는다.
// 맵의 상자에서 0.5m 격자를 한 번 만들고, 목적지마다 거기까지의 거리를 채운 표를 만들어 가까워지는 쪽으로 걷는다.
// MapDef.nav 를 켠 맵에서만 쓴다. 나머지 맵의 봇은 상대 쪽으로 곧장 간다.
import * as C from './constants.ts';
import type { Box, MapDef } from './maps.ts';

const CELL = 0.5;
/** 몸이 벽에서 떨어져 있어야 하는 거리. */
const CLEAR = C.PLAYER_RADIUS + 0.03;
/** 뛰어 건너는 틈의 폭을 칸 수로: 2~3m. */
const HOP_MIN = 4, HOP_MAX = 6;
/** 뛰어내리는 것은 아래에 이만큼 바닥이 이어져 있을 때만 한다. 좁은 턱으로 뛰면 지나쳐서 떨어진다. */
const DROP_RUN = 7;
/** 제자리에서 뛰어올라 설 수 있는 높이. */
const CLIMB = 1.25;
const WALK_COST = 2, SLANT_COST = 3, EDGE_COST = 5, HOP_COST = 26, DROP_COST = 10, CLIMB_COST = 14;
const FAR = 0xffff;

interface Link { to: number; cost: number; hop: boolean; climb: boolean }
export interface Nav {
  /** 칸의 자리와 높이. */
  x: number[]; y: number[]; z: number[];
  links: Link[][];
  back: { from: number; cost: number; hop: boolean }[][];
  /** (칸 x, 칸 z) → 그 자리에 설 수 있는 높이마다의 칸 번호. */
  at: Map<number, number[]>;
  fields: Map<number, Uint16Array>;
  boxes: Box[];
}
/** 다음에 갈 쪽. hop 이면 이 방향으로 달려가 가장자리에서 뛰고, climb 이면 앞의 턱으로 뛰어오른다. */
export interface Step { dx: number; dz: number; /** 목적지까지 남은 길(m 로 어림). */ left: number; hop: boolean; /** 뛰는 자리까지 남은 거리(m). */ toEdge: number; climb: boolean }

const key = (cx: number, cz: number): number => (cx + 512) * 1024 + (cz + 512);
const cellOf = (v: number): number => Math.floor(v / CELL);
/** 그 자리에 디딜 것도 막는 것도 없는가. */
const isVoid = (boxes: Box[], x: number, z: number, y: number): boolean => !boxes.some((b) => inside(b, x, z, 0) && b.maxY > y - 1);
/** 그 자리가 걸어서 못 넘는 턱이나 벽 속인가. */
const isWall = (boxes: Box[], x: number, z: number, y: number, r = 0): boolean => boxes.some((b) => inside(b, x, z, r) && b.maxY > y + C.STEP_UP + 0.05 && b.minY < y + C.PLAYER_HEIGHT);
const inside = (b: Box, x: number, z: number, r: number): boolean => x > b.minX - r && x < b.maxX + r && z > b.minZ - r && z < b.maxZ + r;

function build(map: MapDef): Nav {
  const nav: Nav = { x: [], y: [], z: [], links: [], back: [], at: new Map(), fields: new Map(), boxes: map.boxes };
  const x0 = Math.min(...map.boxes.map((b) => b.minX)), x1 = Math.max(...map.boxes.map((b) => b.maxX));
  const z0 = Math.min(...map.boxes.map((b) => b.minZ)), z1 = Math.max(...map.boxes.map((b) => b.maxZ));
  for (let cx = cellOf(x0); cx <= cellOf(x1); cx++) {
    for (let cz = cellOf(z0); cz <= cellOf(z1); cz++) {
      const x = (cx + 0.5) * CELL, z = (cz + 0.5) * CELL;
      const tops = new Set(map.boxes.filter((b) => inside(b, x, z, 0)).map((b) => b.maxY));
      const here: number[] = [];
      for (const y of tops) {
        // 머리가 들어갈 틈이 없거나, 걸어서 못 넘는 것이 몸 폭 안에 있으면 못 선다
        if (map.boxes.some((b) => inside(b, x, z, CLEAR) && b.minY < y + C.PLAYER_HEIGHT && b.maxY > y + C.STEP_UP + 0.01)) continue;
        if (map.pads.some((p) => Math.abs(p.y - y) < 0.5 && Math.hypot(p.x - x, p.z - z) < p.r + 0.5)) continue;
        here.push(nav.x.length);
        nav.x.push(x); nav.y.push(y); nav.z.push(z); nav.links.push([]); nav.back.push([]);
      }
      if (here.length) nav.at.set(key(cx, cz), here);
    }
  }
  const near = (cx: number, cz: number, y: number, up: number, down: number): number => (nav.at.get(key(cx, cz)) ?? []).find((n) => nav.y[n]! <= y + up && nav.y[n]! >= y - down) ?? -1;
  const step = (cx: number, cz: number, y: number): number => near(cx, cz, y, C.STEP_UP + 0.01, C.STEP_UP + 0.01);
  const link = (from: number, to: number, cost: number, hop = false, climb = false): void => { nav.links[from]!.push({ to, cost, hop, climb }); nav.back[to]!.push({ from, cost, hop }); };
  /** 그 칸에 디딜 것이 아무것도 없는가(벽도 난간도 없는 빈 곳). */
  const empty = (cx: number, cz: number, y: number): boolean => isVoid(map.boxes, (cx + 0.5) * CELL, (cz + 0.5) * CELL, y);
  for (let n = 0; n < nav.x.length; n++) {
    const cx = cellOf(nav.x[n]!), cz = cellOf(nav.z[n]!), y = nav.y[n]!;
    // 떨어지는 가장자리 바로 옆은 돌아갈 수 있으면 돌아간다
    const edge = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dz]) => empty(cx + dx!, cz + dz!, y)) ? EDGE_COST : 0;
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const flat = step(cx + dx, cz + dz, y);
      if (flat >= 0) { link(n, flat, WALK_COST + edge); continue; }
      // 턱 위로 뛰어오르기. 턱 바로 앞 칸에는 몸이 못 들어가서 한두 칸 떨어져 있다
      for (let i = 1; i <= 3; i++) {
        const top = near(cx + dx * i, cz + dz * i, y, CLIMB, -C.STEP_UP - 0.02);
        if (top >= 0) {
          // 바깥 난간처럼 바로 뒤가 낭떠러지인 턱은 뛰어오른 힘에 넘어가 버린다
          const tx = cx + dx * i, tz = cz + dz * i;
          if (![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([ex, ez]) => empty(tx + ex!, tz + ez!, y))) link(n, top, CLIMB_COST, false, true);
          break;
        }
        if (step(cx + dx * i, cz + dz * i, y) >= 0) break;
      }
      if (!empty(cx + dx, cz + dz, y)) continue;
      // 틈: 건너편에 같은 높이의 바닥이 있고 그 뒤로도 1m 더 이어지면 뛰어 건넌다
      for (let i = HOP_MIN + 1; i <= HOP_MAX; i++) {
        if (!Array.from({ length: i - 1 }, (_, k) => k + 1).every((k) => empty(cx + dx * k, cz + dz * k, y))) break;
        const land = step(cx + dx * i, cz + dz * i, y);
        if (land >= 0 && step(cx + dx * (i + 2), cz + dz * (i + 2), y) >= 0) { link(n, land, HOP_COST, true); break; }
      }
      // 아래로 뛰어내리기
      const down = near(cx + dx, cz + dz, y, -1, 3.5);
      if (down >= 0 && Array.from({ length: DROP_RUN }, (_, k) => k + 1).every((k) => near(cx + dx * k, cz + dz * k, nav.y[down]!, 0.4, 0.4) >= 0)) link(n, down, DROP_COST);
    }
    for (const [dx, dz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]] as const) {
      const flat = step(cx + dx, cz + dz, y);
      if (flat >= 0 && step(cx + dx, cz, y) >= 0 && step(cx, cz + dz, y) >= 0) link(n, flat, SLANT_COST + edge);
    }
  }
  return nav;
}

const built = new Map<MapDef, Nav>();
export function navOf(map: MapDef): Nav | null {
  if (!map.nav) return null;
  let nav = built.get(map);
  if (!nav) { nav = build(map); built.set(map, nav); }
  return nav;
}

/** 그 자리에서 가장 가까운 칸. 벽에 붙어 서면 칸 밖일 수 있어 둘레 1m 까지 본다. 없으면 -1. */
export function nodeAt(nav: Nav, x: number, y: number, z: number): number {
  const cx = cellOf(x), cz = cellOf(z);
  let best = -1, bestD = Infinity;
  for (let i = -2; i <= 2; i++) for (let k = -2; k <= 2; k++) {
    for (const n of nav.at.get(key(cx + i, cz + k)) ?? []) {
      const dy = y - nav.y[n]!;
      if (dy < -0.5) continue; // 아직 못 오른 높이
      const d = Math.hypot(nav.x[n]! - x, nav.z[n]! - z) + Math.abs(dy) * 0.7;
      if (d < bestD) { bestD = d; best = n; }
    }
  }
  return best;
}

/** goal 까지의 거리 표. hops 가 false 면 틈을 뛰지 않는 길만 센다. 물건 자리처럼 되풀이해 묻는 곳이 많아 최근 것을 남겨 둔다. */
function fieldTo(nav: Nav, goal: number, hops: boolean): Uint16Array {
  const id = goal * 2 + (hops ? 1 : 0), kept = nav.fields.get(id);
  if (kept) { nav.fields.delete(id); nav.fields.set(id, kept); return kept; }
  const field = new Uint16Array(nav.x.length).fill(FAR);
  const span = HOP_COST + EDGE_COST + 1;
  const rings: number[][] = Array.from({ length: span }, () => []);
  field[goal] = 0; rings[0]!.push(goal);
  for (let d = 0, waiting = 1; waiting > 0; d++) {
    const ring = rings[d % span]!;
    while (ring.length) {
      const n = ring.pop()!; waiting--;
      if (field[n] !== d) continue;
      for (const { from, cost, hop } of nav.back[n]!) {
        if ((hop && !hops) || d + cost >= field[from]!) continue;
        field[from] = d + cost;
        rings[(d + cost) % span]!.push(from); waiting++;
      }
    }
  }
  nav.fields.set(id, field);
  if (nav.fields.size > 96) nav.fields.delete(nav.fields.keys().next().value!);
  return field;
}

const next = (nav: Nav, field: Uint16Array, n: number, hops: boolean): Link | null => {
  let best: Link | null = null, bestCost = FAR;
  for (const link of nav.links[n]!) if ((hops || !link.hop) && field[link.to]! + link.cost < bestCost) { bestCost = field[link.to]! + link.cost; best = link; }
  return best;
};

/** from 에서 to 로 가는 다음 걸음. hops 는 틈을 뛰어 건널 수 있는가. 길이 없으면 null. */
export function route(nav: Nav, from: { x: number; y: number; z: number }, to: { x: number; y: number; z: number }, hops: boolean): Step | null {
  const start = nodeAt(nav, from.x, from.y, from.z), goal = nodeAt(nav, to.x, to.y, to.z);
  if (start < 0 || goal < 0) return null;
  const field = fieldTo(nav, goal, hops);
  if (field[start] === FAR) return null;
  const left = (field[start]! / WALK_COST) * CELL;
  // 몇 칸 앞을 보고 간다. 바로 다음 칸만 보면 여덟 방향으로 꺾이며 비틀거린다
  let at = start;
  for (let i = 0; i < 8; i++) {
    const link = next(nav, field, at, hops);
    if (!link) break;
    if (link.hop) {
      const dx = nav.x[link.to]! - nav.x[at]!, dz = nav.z[link.to]! - nav.z[at]!, l = Math.hypot(dx, dz);
      const toEdge = ((nav.x[at]! - from.x) * dx + (nav.z[at]! - from.z) * dz) / l;
      const off = Math.abs((nav.x[at]! - from.x) * dz - (nav.z[at]! - from.z) * dx) / l;
      // 뛸 자리와 나란해졌으면 틈을 가로지르는 쪽으로 달린다
      if (off < 0.5) return { dx: dx / l, dz: dz / l, left, hop: true, toEdge, climb: false };
      break;
    }
    if (link.climb) {
      const dx = nav.x[link.to]! - from.x, dz = nav.z[link.to]! - from.z, l = Math.hypot(dx, dz);
      if (i === 0) return { dx: dx / l, dz: dz / l, left, hop: false, toEdge: 0, climb: true };
      break;
    }
    // 모서리를 가로지르면 틈이나 벽에 걸린다
    if (i > 0 && !straight(nav, from, { x: nav.x[link.to]!, z: nav.z[link.to]! })) break;
    at = link.to;
  }
  const dx = nav.x[at]! - from.x, dz = nav.z[at]! - from.z, l = Math.hypot(dx, dz);
  return l < 1e-3 ? { dx: 0, dz: 0, left, hop: false, toEdge: 0, climb: false } : { dx: dx / l, dz: dz / l, left, hop: false, toEdge: 0, climb: false };
}

/** from 에서 to 까지 곧장 걸어갈 수 있는가: 벽도 틈도 없고 걸어서 못 넘는 턱도 없다. */
export function straight(nav: Nav, from: { x: number; y: number; z: number }, to: { x: number; z: number; y?: number }): boolean {
  const d = Math.hypot(to.x - from.x, to.z - from.z), steps = Math.max(1, Math.ceil(d / 0.4));
  let y = from.y;
  for (let i = 1; i <= steps; i++) {
    const x = from.x + ((to.x - from.x) * i) / steps, z = from.z + ((to.z - from.z) * i) / steps;
    const n = (nav.at.get(key(cellOf(x), cellOf(z))) ?? []).find((m) => Math.abs(nav.y[m]! - y) <= C.STEP_UP + 0.05);
    // 벽에 바싹 붙어 있는 양 끝은 칸이 없을 수 있다. 벽 속이거나 아래가 빈 곳은 양 끝이라도 안 된다.
    // 떠나는 쪽은 몸 폭까지 본다. 계단 옆구리로 질러 가면 윗단 모서리에 어깨가 걸린다
    if (n === undefined) {
      const leaving = (i / steps) * d < 0.7;
      if ((leaving || (1 - i / steps) * d < 0.7) && !isVoid(nav.boxes, x, z, y) && !isWall(nav.boxes, x, z, y, leaving ? C.PLAYER_RADIUS * 0.75 : 0)) continue;
      return false;
    }
    y = nav.y[n]!;
  }
  return to.y === undefined || Math.abs(to.y - y) < 0.8;
}
