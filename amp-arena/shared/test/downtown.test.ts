// 도심 옥상: 다섯 건물 사이의 틈과 널빤지, 계단과 환풍구, 공중 통로, 방 안의 체력약, 방 지붕 위의 폭탄, 봇 길찾기.
import { afterEach, beforeEach, describe, it, expect } from 'vitest';
import { World } from '../src/world.ts';
import { MAPS } from '../src/maps.ts';
import * as C from '../src/constants.ts';
import { BTN_DASH, BTN_JUMP, BTN_PICKUP, type Input } from '../src/input.ts';
import { RULES, tuneRules } from '../src/rules.ts';
import { createItem } from '../src/items.ts';
import { botInput, newBotMemory } from '../src/bot.ts';
import { ACCESSORY_IDS, STYLE_IDS, allowedAccessory, makeRng, randomLoadout } from '../src/index.ts';

const inp = (mx = 0, mz = 0, btn = 0): Input => ({ seq: 0, mx, mz, btn });
const map = MAPS.downtown;

// 이 맵은 물건을 주워 쓰는 규칙으로만 쓴다
const base = { ...RULES };
beforeEach(() => tuneRules({ itemKeys: true }));
afterEach(() => tuneRules(base));

type Spot = [x: number, z: number, y: number];
/** 방 지붕의 높이. */
const roof = map.rooms[0]!.floor + map.rooms[0]!.height + 0.3;

function world(items = true) {
  const w = new World({ mapId: 'downtown', modeId: 'ffa_dm', seconds: 180, seed: 11, items });
  const a = w.addPlayer(0, 'A', 0, 'none', false);
  const b = w.addPlayer(1, 'B', 1, 'none', false);
  for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
  b.pos.x = 14; b.pos.z = 8; b.pos.y = 0;
  return { w, a, b };
}
function place(w: World, x: number, z: number, y = 0) {
  const p = w.players[0]!;
  p.pos.x = x; p.pos.z = z; p.pos.y = y; p.yaw = 0; p.vel.x = p.vel.y = p.vel.z = 0; p.grounded = true;
}
const run = (w: World, input: (tick: number) => Input, n: number) => { const ev = []; for (let i = 0; i < n; i++) ev.push(...w.step([input(i), inp()])); return ev; };

describe('도심 옥상', () => {
  it('스폰 8개가 지지면 위에 있고, 상자·드럼통 자리가 발판이나 방과 겹치지 않는다', () => {
    expect(map.spawns.length).toBe(8);
    expect(map.crates.length).toBeGreaterThanOrEqual(4);
    const w = new World({ mapId: 'downtown', modeId: 'ffa_dm', seconds: 60, seed: 1 });
    for (let i = 0; i < 8; i++) w.addPlayer(i, `P${i}`, i % 2, 'none', false);
    for (let i = 0; i < 30; i++) w.step([]);
    for (const p of w.players) { expect(p!.grounded).toBe(true); expect(p!.pos.y).toBeGreaterThanOrEqual(-0.01); }
    const raised = map.boxes.filter((b) => b.maxY > 0.01);
    for (const spot of [...map.crates, ...map.barrels]) {
      const hit = raised.find((b) => spot.x + 0.5 > b.minX && spot.x - 0.5 < b.maxX && spot.z + 0.5 > b.minZ && spot.z - 0.5 < b.maxZ && spot.y < b.maxY - 0.01 && spot.y + 1 > b.minY + 0.01);
      expect(hit, `자리 (${spot.x}, ${spot.z}) 가 상자와 겹친다`).toBeUndefined();
    }
  });

  it('반 바퀴 돌리면 같은 맵이다', () => {
    const key = (...n: number[]) => n.map((v) => (Math.round(v * 100) / 100 + 0).toFixed(2)).join();
    const boxes = new Set(map.boxes.map((b) => key(b.minX, b.maxX, b.minZ, b.maxZ, b.minY, b.maxY)));
    for (const b of map.boxes) expect(boxes.has(key(-b.maxX, -b.minX, -b.maxZ, -b.minZ, b.minY, b.maxY))).toBe(true);
    for (const list of [map.spawns, map.crates, map.barrels, map.pads, map.pickups!]) {
      const spots = new Set(list.map((q) => key(q.x, q.z, q.y)));
      for (const q of list) expect(spots.has(key(-q.x, -q.z, q.y))).toBe(true);
    }
  });

  it('틈: 걸어 들어가면 떨어지고, 달려서 뛰면 건너편 건물에 선다', () => {
    for (const [x, z, mx, mz] of [[-5.5, -1, -1, 0], [0.5, 6.5, 0, 1]] as const) {
      const fell = world();
      place(fell.w, x, z);
      const ev = run(fell.w, () => inp(mx, mz), 240);
      expect(ev.some((e) => e.t === 'ko' && e.v === 0 && e.cause === 'fall'), `(${x}, ${z})`).toBe(true);
    }

    // 가장 느린 직업과 무거운 악세서리로도 건너야 양옆 건물이 모두의 것이다
    for (const style of STYLE_IDS) {
      for (const acc of ACCESSORY_IDS.filter((id) => allowedAccessory(style, id) === id)) {
        const w = new World({ mapId: 'downtown', modeId: 'ffa_dm', seconds: 180, seed: 11, items: false });
        const p = w.addPlayer(0, 'A', 0, acc, false, style);
        w.addPlayer(1, 'B', 1, 'none', false);
        for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
        place(w, -5, -1);
        run(w, () => (p.pos.x > -11.5 ? inp(-1, 0, BTN_DASH | (p.pos.x < -7.7 ? BTN_JUMP : 0)) : inp()), 110);
        expect(p.pos.x, `${style}/${acc}`).toBeLessThan(-10.4);
        expect(p.pos.y, `${style}/${acc}`).toBeCloseTo(0, 1);
        // 앞쪽 건물로도 건넌다. 착지한 뒤 바로 앞의 컨테이너에 걸리지 않는 자리에서 뛴다
        place(w, -3, 5);
        run(w, () => (p.pos.z < 12.4 ? inp(0, 1, BTN_DASH | (p.pos.z > 8.7 ? BTN_JUMP : 0)) : inp()), 110);
        expect(p.pos.z, `${style}/${acc} 앞쪽`).toBeGreaterThan(11.4);
        expect(p.pos.y, `${style}/${acc} 앞쪽`).toBeCloseTo(0, 1);
      }
    }
  });

  it('널빤지: 양쪽 다 뛰지 않고 걸어서 건넌다', () => {
    for (const side of [1, -1]) {
      const { w, a } = world();
      place(w, -6 * side, 7.4 * side);
      run(w, () => inp(-side, 0), 90);
      expect(a.pos.x * side).toBeLessThan(-11);
      expect(a.pos.y).toBeCloseTo(0, 1);
      expect(a.alive).toBe(true);
      place(w, 3 * side, 7 * side);
      run(w, () => inp(0, side), 75);
      expect(a.pos.z * side).toBeGreaterThan(11.6);
      expect(a.pos.y).toBeCloseTo(0, 1);
    }
  });

  it('계단: 걸어 오르면 방 지붕에 닿고, 계단 없이 뛰어서는 못 오른다', () => {
    const stairs = world();
    place(stairs.w, -11.2, 5.25);
    // 서쪽으로 열 단을 걸어 오른 뒤 북쪽으로 꺾어 지붕에 올라선다
    run(stairs.w, () => inp(-1, 0), 96);
    expect(stairs.a.pos.y).toBeCloseTo(roof, 1);
    run(stairs.w, () => inp(0, -1), 40);
    expect(stairs.a.pos.y).toBeCloseTo(roof, 1);
    expect(stairs.a.pos.z).toBeLessThan(4);

    const jump = world();
    place(jump.w, -12, 1.5);
    let top = 0;
    for (let i = 0; i < 80; i++) { jump.w.step([inp(-1, 0, i % 20 === 0 ? BTN_JUMP : 0), inp()]); top = Math.max(top, jump.a.pos.y); }
    expect(top).toBeGreaterThan(0.8);
    expect(top).toBeLessThan(roof - 0.5);
  });

  it('위층: 앞쪽 계단으로 2층에 오르고, 공중 통로를 걸어 양옆 건물의 지붕까지 간다', () => {
    for (const side of [1, -1]) {
      const { w, a } = world();
      place(w, -3.6 * side, 22.9 * side);
      run(w, () => inp(-side, 0), 130);
      expect(a.pos.y).toBeCloseTo(roof, 1);
      place(w, -17.2 * side, 20 * side, roof);
      let low = Infinity;
      for (let i = 0; i < 400 && a.pos.z * side > 2; i++) { w.step([inp(0, -side), inp()]); low = Math.min(low, a.pos.y); }
      expect(a.pos.z * side).toBeLessThan(2.1);
      expect(low).toBeGreaterThan(roof - 0.35); // 계단 끝단을 가로지르며 한 단 내려갔다 올라온다
    }
  });

  it('컨테이너: 디딤을 밟고 두 번 뛰면 올라서고, 바닥에서 바로는 못 오른다', () => {
    const { w, a } = world();
    place(w, 0.9, 22.4);
    run(w, (t) => inp(a.pos.x < 4.6 ? 1 : 0, 0, t < 60 && t % 24 === 4 ? BTN_JUMP : 0), 120);
    expect(a.pos.y).toBeCloseTo(2.35, 1);
    place(w, 2.6, 19.6);
    let top = 0;
    for (let i = 0; i < 90; i++) { w.step([inp(1, 0, i % 24 === 4 ? BTN_JUMP : 0), inp()]); top = Math.max(top, a.pos.y); }
    expect(top).toBeLessThan(2);
  });

  it('환풍구: 밟으면 튀어 올라 방 지붕에 내려설 수 있다', () => {
    const pad = map.pads.find((q) => q.x < 0)!;
    const { w, a } = world();
    place(w, pad.x, pad.z - 1.6);
    const ev = run(w, () => inp(0, 1), 150);
    expect(ev.some((e) => e.t === 'pad' && e.id === 0)).toBe(true);
    expect(a.pos.y).toBeCloseTo(roof, 1);
    expect(a.pos.z).toBeGreaterThan(map.rooms[0]!.minZ);
  });

  it('체력약: 양쪽 방에 정해진 간격으로 놓이고, 먹으면 다시 놓인다', () => {
    const { w, a } = world();
    const inRoom = (q: { x: number; z: number }) => map.rooms.some((r) => q.x > r.minX && q.x < r.maxX && q.z > r.minZ && q.z < r.maxZ);
    const hearts = () => w.items.filter((i) => i.kind === 'heart' && inRoom(i));
    place(w, -5, 8);
    const heart = map.pickups!.find((p) => p.kind === 'heart' && inRoom(p))!;
    const every = heart.everySec * C.TICK_RATE;
    run(w, () => inp(), heart.firstSec! * C.TICK_RATE - 2);
    expect(hearts().length).toBe(0);
    run(w, () => inp(), 4);
    expect(hearts().length).toBe(2);
    run(w, () => inp(), every);
    expect(hearts().length).toBe(2); // 놓인 것이 그대로 있으면 더 놓지 않는다

    a.hp = 40;
    const spot = map.pickups!.find((p) => p.kind === 'heart' && p.x < 0 && inRoom(p))!;
    place(w, spot.x, spot.z);
    const ev = run(w, () => inp(), 3);
    expect(ev.some((e) => e.t === 'heal' && e.id === 0)).toBe(true);
    expect(hearts().length).toBe(1);
    place(w, -5, 8);
    run(w, () => inp(), every + 2);
    expect(hearts().length).toBe(2);
  });

  it('폭탄: 양쪽 방 지붕 위에 세 개씩 놓인다', () => {
    const { w } = world();
    place(w, -5, 8);
    run(w, () => inp(), map.pickups!.find((p) => p.kind === 'bomb')!.firstSec! * C.TICK_RATE + 2);
    const bombs = w.items.filter((i) => i.kind === 'bomb');
    expect(bombs.filter((b) => b.x < 0).length).toBe(3);
    expect(bombs.filter((b) => b.x > 0).length).toBe(3);
    for (const bomb of bombs) expect(bomb.y).toBeCloseTo(roof, 1);
  });

  it('노템전에서는 체력약도 폭탄도 놓이지 않는다', () => {
    const { w } = world(false);
    place(w, -5, 8);
    run(w, () => inp(), 40 * C.TICK_RATE);
    expect(w.items.length).toBe(0);
  });

  it('봇은 다른 건물에 있는 상대에게도, 방 안과 지붕 위의 상대에게도 간다', () => {
    const goals: [string, Spot][] = [['서쪽 방 안', [-16, 2, 0]], ['서쪽 방 지붕', [-16, 0, roof]], ['동쪽 테라스', [14, 7, 0]], ['가운데 옥탑 위', [-2.3, -5.6, 2.3]],
      ['주차 옥상', [-2, 22, 0]], ['주차 옥상 2층', [-13, 20, roof]], ['공사장 컨테이너 위', [-4.9, -20, 2.35]], ['공사장 2층 아래', [14, -20, 0]]];
    const starts: Spot[] = [[0, 6, 0], [16, -7, 0], [-16, 0, roof], [6, -23, 0]];
    for (const style of STYLE_IDS) {
      for (const [name, to] of goals) {
        for (const from of starts) {
          if (Math.hypot(from[0] - to[0], from[1] - to[1]) < 3) continue;
          const w = new World({ mapId: 'downtown', modeId: 'ffa_dm', seconds: 180, seed: 5, items: false });
          const bot = w.addPlayer(0, '봇', 0, 'none', true, style), prey = w.addPlayer(1, '표적', 1, 'none', false);
          for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
          const mem = newBotMemory(w.rng);
          Object.assign(bot.pos, { x: from[0], z: from[1], y: from[2] });
          let reached = false;
          for (let t = 0; t < 25 * C.TICK_RATE && !reached; t++) {
            Object.assign(prey.pos, { x: to[0], z: to[1], y: to[2] });
            w.step([botInput(w, bot, mem), inp()]);
            reached = Math.hypot(bot.pos.x - to[0], bot.pos.z - to[1]) < 1.8 && Math.abs(bot.pos.y - to[2]) < 0.6;
          }
          expect(reached, `${style}: (${from.join()}) 에서 ${name} 까지 못 갔다. 멈춘 곳 (${bot.pos.x.toFixed(1)}, ${bot.pos.z.toFixed(1)}, ${bot.pos.y.toFixed(1)})`).toBe(true);
        }
      }
    }
  }, 30_000);

  it('봇은 틈을 뛰어 건너고, 폭탄을 들었을 때는 널빤지로 돌아간다', () => {
    const cross = (bomb: boolean) => {
      const w = new World({ mapId: 'downtown', modeId: 'ffa_dm', seconds: 180, seed: 5 });
      const bot = w.addPlayer(0, '봇', 0, 'none', true, 'fighter'), prey = w.addPlayer(1, '표적', 1, 'none', false);
      for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
      const mem = newBotMemory(w.rng);
      mem.skipToolsUntil = Infinity;
      Object.assign(bot.pos, { x: -5, z: 4, y: 0 });
      if (bomb) { w.items = [createItem(w.nextItemId++, 'bomb', -5, 0, 4)]; w.step([{ ...inp(), btn: BTN_PICKUP }]); expect(w.heldKind(bot)).toBe('bomb'); }
      for (let t = 0; t < 12 * C.TICK_RATE; t++) {
        Object.assign(prey.pos, { x: -17, z: -1, y: 0 });
        w.step([botInput(w, bot, mem), inp()]);
        if (bomb && w.heldKind(bot) !== 'bomb') return 'thrown';
        if (bot.pos.x < -8.4 && bot.pos.x > -10.2) return bot.grounded ? 'plank' : 'hop';
      }
      return 'never';
    };
    expect(cross(false)).toBe('hop');
    expect(cross(true)).toBe('plank');
  });

  it('봇은 상대가 멀어도 심지가 다 타기 전에 폭탄을 던진다', () => {
    const w = new World({ mapId: 'downtown', modeId: 'ffa_dm', seconds: 180, seed: 5 });
    const bot = w.addPlayer(0, '봇', 0, 'none', true, 'fighter'), prey = w.addPlayer(1, '표적', 1, 'none', false);
    for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
    const mem = newBotMemory(w.rng);
    mem.skipToolsUntil = Infinity;
    Object.assign(bot.pos, { x: -16, z: -7.5, y: 0 });
    w.items = [createItem(w.nextItemId++, 'bomb', -16, 0, -7.5)];
    w.step([{ ...inp(), btn: BTN_PICKUP }]);
    expect(w.heldKind(bot)).toBe('bomb');
    const ev = [];
    for (let t = 0; t < 4 * C.TICK_RATE; t++) {
      Object.assign(prey.pos, { x: 16, z: 7, y: 0 });
      ev.push(...w.step([botInput(w, bot, mem), inp()]));
    }
    expect(ev.some((e) => e.t === 'explode')).toBe(true);
    expect(ev.some((e) => e.t === 'hit' && e.v === 0)).toBe(false);
  });

  it('봇은 이 맵에서 스스로 떨어져 죽지 않고, 서로 때린다', () => {
    let selfFalls = 0, hits = 0;
    const matches = 6;
    for (let m = 0; m < matches; m++) {
      const seed = 4200 + m * 7919;
      const w = new World({ mapId: 'downtown', modeId: 'ffa_dm', seconds: 60, seed });
      const rng = makeRng(seed ^ 0x5bd1e995);
      const mems = [];
      for (let i = 0; i < C.MAX_PLAYERS; i++) {
        const { style, acc } = randomLoadout(rng);
        w.addPlayer(i, `봇${i}`, 0, acc, true, style);
        mems[i] = newBotMemory(w.rng);
      }
      let done = false;
      for (let t = 0; t < 70 * 60 && !done; t++) {
        const inputs = [];
        for (let i = 0; i < C.MAX_PLAYERS; i++) inputs[i] = botInput(w, w.players[i]!, mems[i]!);
        for (const e of w.step(inputs)) {
          if (e.t === 'end') done = true;
          else if (e.t === 'ko' && e.cause === 'fall' && e.a < 0) selfFalls++;
          else if (e.t === 'hit' && e.kind === 'hit') hits++;
        }
      }
    }
    expect(selfFalls / matches).toBeLessThan(3);
    expect(hits / matches).toBeGreaterThan(40);
  }, 30_000);
});
