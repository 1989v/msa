// 주워서 쥐고 쓰는 물건 (RULES.itemKeys): 약공 키로 쓰고 강공 키로 던진다.
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import * as C from '../src/constants.ts';
import { BTN_ATTACK, BTN_DASH, BTN_GUARD, BTN_HEAVY, BTN_PICKUP, type Input } from '../src/input.ts';
import { FIRE_TICKS, ITEM_KINDS, MINE_ARM_TICKS, MINE_LIFE_TICKS, TOOLS, createItem, type ItemKind, type ToolKind } from '../src/items.ts';
import { MOVES, totalTicks } from '../src/moves.ts';
import { RULES, tuneRules } from '../src/rules.ts';
import { applySnapshot, encodeSnapshot } from '../src/snapshot.ts';
import { World, type WorldEvent } from '../src/world.ts';
import { botInput, newBotMemory } from '../src/bot.ts';

const base = { ...RULES };
beforeEach(() => tuneRules({ itemKeys: true }));
afterEach(() => tuneRules(base));
const inp = (btn = 0, mx = 0, mz = 0): Input => ({ seq: 0, mx, mz, btn });
/** 앞(+z) gap 미터에 상대를 세우고, kind 를 손에 쥔 채로 시작한다. */
function setup(kind: ItemKind | null, gap = 1.6) {
  const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 4 });
  const a = w.addPlayer(0, 'A', 0, 'none', false), b = w.addPlayer(1, 'B', 1, 'none', false);
  for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
  w.items = []; w.crateTimers = []; w.barrelTimers = [];
  a.pos.x = a.pos.z = 0; a.yaw = 0; b.pos.x = 0; b.pos.z = gap; a.vel.x = a.vel.z = b.vel.x = b.vel.z = 0; a.pos.y = b.pos.y = 0;
  const events: WorldEvent[] = [];
  const run = (ticks: number, input: Input = inp(), other: Input = inp()) => { for (let i = 0; i < ticks; i++) events.push(...w.step([input, other])); };
  if (kind) {
    w.items.push(createItem(w.nextItemId++, kind, 0, 0, 0.4));
    run(1, inp(BTN_PICKUP)); run(1);
    expect(w.heldKind(a)).toBe(kind);
  }
  return { w, a, b, events, run };
}

describe('쥐고 쓰는 물건', () => {
  it('종류는 스냅샷 번호가 밀리지 않게 뒤에만 붙는다', () => {
    expect(ITEM_KINDS.slice(0, 5)).toEqual(['crate', 'heart', 'bomb', 'barrel', 'acc']);
    for (const kind of Object.keys(TOOLS) as ToolKind[]) expect(ITEM_KINDS).toContain(kind);
  });

  it('든 채로 달리고 막을 수 있다', () => {
    const { a, run } = setup('bat', 8);
    run(3, inp(BTN_DASH, 1));
    expect(a.state).toBe('run');
    run(3); run(1, inp(BTN_GUARD));
    expect(a.state).toBe('guard');
    expect(a.holding).toBeGreaterThanOrEqual(0);
  });

  it('방망이: 약공 키로 휘두르고 이어 누르면 날려 보낸다. 맞힌 만큼만 닳고, 다 닳으면 없어진다', () => {
    const { w, a, b, events, run } = setup('bat');
    run(1, inp(BTN_ATTACK));
    expect(a.move).toBe('batSwing');
    run(MOVES.batSwing.startup + 1); run(1, inp(BTN_ATTACK)); run(totalTicks(MOVES.batSwing));
    expect(a.move).toBe('batSmash');
    run(MOVES.batSmash.startup + 3);
    expect(b.state).toBe('launched');
    expect(w.items[0]!.hp).toBe(TOOLS.bat.uses - 2);
    // 허공에 휘두르면 닳지 않는다
    b.pos.z = 12; run(60); run(1, inp(BTN_ATTACK)); run(60);
    expect(w.items[0]!.hp).toBe(TOOLS.bat.uses - 2);
    w.items[0]!.hp = 1; b.state = 'idle'; b.invuln = 0; b.pos.z = a.pos.z + 1.6; b.pos.x = a.pos.x; b.pos.y = 0;
    run(1, inp(BTN_ATTACK)); run(30);
    expect(events.some((e) => e.t === 'toolBreak' && e.kind === 'bat')).toBe(true);
    expect(a.holding).toBe(-1);
    expect(w.items.length).toBe(0);
  });

  it('권총: 쏠 때마다 한 발씩 줄고, 여섯 발이면 없어진다', () => {
    const { a, b, events, run } = setup('pistol', 6);
    let shots = 0;
    for (let i = 0; i < 8; i++) { run(1, inp(BTN_ATTACK)); run(40); }
    shots = events.filter((e) => e.t === 'shot' && e.move === 'pistolShot').length;
    expect(shots).toBe(TOOLS.pistol.uses);
    expect(a.holding).toBe(-1);
    expect(b.hp).toBeLessThan(b.maxHp);
  });

  it('소화기: 상대를 밀어낸다. 피해는 거의 없다', () => {
    const { b, run } = setup('spray', 1.4);
    run(1, inp(BTN_ATTACK)); run(45);
    expect(b.pos.z).toBeGreaterThan(2.4);
    expect(b.maxHp - b.hp).toBeLessThanOrEqual(5);
  });

  it('지뢰: 놓은 사람은 밟아도 괜찮고, 상대가 밟으면 터진다', () => {
    const { w, a, b, events, run } = setup('mine', 9);
    run(1, inp(BTN_ATTACK)); run(60 + MINE_ARM_TICKS);
    const mine = w.items.find((i) => i.kind === 'mine')!;
    expect(mine.heldBy).toBe(-1);
    a.pos.x = mine.x; a.pos.z = mine.z; run(5);
    expect(events.some((e) => e.t === 'explode')).toBe(false);
    run(1, inp(BTN_PICKUP));
    expect(a.holding).toBe(-1); // 놓은 지뢰는 다시 줍지 못한다
    a.pos.x = 9; b.pos.x = mine.x; b.pos.z = mine.z; run(3);
    expect(events.some((e) => e.t === 'explode')).toBe(true);
    expect(b.hp).toBeLessThan(b.maxHp);
    expect(b.lastHitBy).toBe(a.id);
  });

  it('지뢰: 아무도 안 밟으면 터지지 않고 사라진다', () => {
    const { w, events, run } = setup('mine', 9);
    run(1, inp(BTN_ATTACK)); run(MINE_LIFE_TICKS + 80);
    expect(w.items.some((i) => i.kind === 'mine')).toBe(false);
    expect(events.some((e) => e.t === 'explode')).toBe(false);
  });

  it('섬광탄: 던져서 터지면 상대가 굳고, 막고 있던 상대와 던진 사람은 멀쩡하다', () => {
    const open = setup('flash', 6);
    open.run(1, inp(BTN_HEAVY)); open.run(50);
    expect(open.events.some((e) => e.t === 'flash' && e.mask === 2)).toBe(true);
    expect(open.b.state).toBe('stun');
    expect(open.b.hp).toBe(open.b.maxHp);
    const guarded = setup('flash', 6);
    guarded.run(1, inp(BTN_HEAVY), inp(BTN_GUARD)); guarded.run(50, inp(), inp(BTN_GUARD));
    expect(guarded.events.some((e) => e.t === 'flash' && e.mask === 0)).toBe(true);
    expect(guarded.b.state).toBe('guard');
  });

  it('화염병: 깨진 자리에 불이 남아 서 있는 상대가 조금씩 닳고, 시간이 지나면 꺼진다', () => {
    const { w, b, events, run } = setup('molotov', 6);
    run(1, inp(BTN_ATTACK)); run(60);
    expect(events.some((e) => e.t === 'ignite')).toBe(true);
    const fire = w.items.find((i) => i.kind === 'fire')!;
    b.pos.x = fire.x; b.pos.z = fire.z; b.vel.x = b.vel.z = 0;
    run(60);
    expect(b.hp).toBeLessThan(b.maxHp);
    run(FIRE_TICKS);
    expect(w.items.some((i) => i.kind === 'fire')).toBe(false);
  });

  it('음료는 빨라지고 보호대는 맞는 피해를 반으로 줄인다', () => {
    const walk = (kind: ItemKind | null) => { const s = setup(kind, 9); if (kind) { s.run(1, inp(BTN_ATTACK)); s.run(40); } const x = s.a.pos.x; s.run(30, inp(0, 1)); return s.a.pos.x - x; };
    expect(walk('drink') / walk(null)).toBeCloseTo(1.3, 1);
    const hurt = (kind: ItemKind | null) => { const s = setup(kind, 3); if (kind) { s.run(1, inp(BTN_ATTACK)); s.run(40); } s.b.pos.z = 1.2; s.b.yaw = Math.PI; s.run(1, inp(), inp(BTN_HEAVY)); s.run(30); return s.a.maxHp - s.a.hp; };
    expect(hurt(null)).toBeGreaterThan(6);
    expect(hurt('vest')).toBe(Math.ceil(hurt(null) / 2));
  });

  it('맞아도 쥐고 있고, 넘어지면 놓친다', () => {
    const { w, a, b, run } = setup('bat', 1.2);
    b.yaw = Math.PI;
    run(1, inp(), inp(BTN_ATTACK)); run(10);
    expect(a.hp).toBeLessThan(a.maxHp);
    expect(w.heldKind(a)).toBe('bat');
    run(40); run(1, inp(), inp(BTN_HEAVY)); run(25);
    expect(['launched', 'down', 'getup']).toContain(a.state);
    expect(a.holding).toBe(-1);
  });

  it('스냅샷으로 옮겨도 빨라진 시간과 보호대가 남는다', () => {
    const { w, a } = setup('bat');
    a.haste = 300; a.vest = 12;
    const copy = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 4 });
    copy.addPlayer(0, 'A', 0, 'none', false); copy.addPlayer(1, 'B', 1, 'none', false);
    applySnapshot(copy, JSON.parse(JSON.stringify(encodeSnapshot(w))));
    expect([copy.players[0]!.haste, copy.players[0]!.vest, copy.heldKind(copy.players[0]!)]).toEqual([300, 12, 'bat']);
  });

  it('봇이 떨어진 물건을 주워서 쓴다', () => {
    for (const kind of Object.keys(TOOLS) as ToolKind[]) {
      const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 9 });
      const a = w.addPlayer(0, 'A', 0, 'none', true), b = w.addPlayer(1, 'B', 1, 'none', false);
      for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
      w.items = [createItem(900, kind, 2, 0, 0)]; w.crateTimers = []; w.barrelTimers = [];
      a.pos.x = 0; a.pos.z = 0; b.pos.x = 9; b.pos.z = 0;
      const memory = newBotMemory(w.rng), seen: WorldEvent[] = [];
      let took = false;
      for (let t = 0; t < 900; t++) { seen.push(...w.step([botInput(w, a, memory), inp()])); took ||= w.heldKind(a) === kind; }
      expect(took, `${kind} 줍기`).toBe(true);
      if (kind === 'mine') expect(seen.some((e) => e.t === 'use' && e.kind === 'mine'), '지뢰 놓기').toBe(true);
      else expect(w.items.find((i) => i.id === 900)?.hp ?? 0, `${kind} 쓰기`).toBeLessThan(TOOLS[kind].uses);
    }
  });

  it('기본 규칙에서는 약공 키가 던지기이고, 상자에서 체력약과 폭탄만 나온다', () => {
    tuneRules(base);
    expect(RULES.itemKeys).toBe(false);
    expect(RULES.crateDrops.map(([kind]) => kind)).toEqual(['heart', 'bomb']);
    const { a, run } = setup('bat');
    run(1, inp(BTN_ATTACK));
    expect(a.move).toBe('itemThrow');
    expect(a.holding).toBe(-1);
  });
});
