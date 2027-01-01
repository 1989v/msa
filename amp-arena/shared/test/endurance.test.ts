// 오래 싸우게 하는 규칙: 체력 배율, 떨어졌을 때 체력을 잃고 돌아오기, 잇달아 맞을 때의 넉백.
import { afterEach, describe, expect, it } from 'vitest';
import { World, type WorldEvent } from '../src/world.ts';
import * as C from '../src/constants.ts';
import { BTN_ATTACK, type Input } from '../src/input.ts';
import { HEART_HEAL, createItem } from '../src/items.ts';
import { RULES, tuneRules, type Rules } from '../src/rules.ts';
import type { Player } from '../src/player.ts';

const BASE = { ...RULES };
afterEach(() => tuneRules(BASE));

const inp = (btn = 0): Input => ({ seq: 0, mx: 0, mz: 0, btn });
function open(rules: Partial<Rules>, mapId: 'colosseum' | 'downtown' = 'colosseum'): { w: World; a: Player; b: Player } {
  tuneRules(rules);
  const w = new World({ mapId, modeId: 'ffa_survival', seconds: 180, seed: 4 });
  const a = w.addPlayer(0, 'A', 0, 'none', false), b = w.addPlayer(1, 'B', 1, 'none', false);
  for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
  w.items = [];
  a.invuln = b.invuln = 0;
  return { w, a, b };
}
/** b 를 바닥 밑으로 떨어뜨린다. */
function drop(w: World, b: Player): WorldEvent[] { b.pos.y = w.map.fallY - 1; b.grounded = false; return w.step([]); }
const back = (events: WorldEvent[]) => events.find((e): e is Extract<WorldEvent, { t: 'respawn' }> => e.t === 'respawn');

describe('체력 배율', () => {
  it('체력과 체력약이 채우는 양이 같이 늘고, 한 대의 피해는 그대로다', () => {
    const plain = open({}), normal = plain.b.maxHp;
    const { w, a, b } = open({ health: 2 });
    expect(b.maxHp).toBe(normal * 2);
    expect(b.hp).toBe(b.maxHp);
    a.pos = { x: 0, y: 0, z: 0 }; a.yaw = 0; b.pos = { x: 0, y: 0, z: 1.2 };
    const hit = Array.from({ length: 20 }, (_, i) => w.step([inp(i < 2 ? BTN_ATTACK : 0)])).flat().find((e) => e.t === 'hit');
    expect(hit && hit.t === 'hit' ? hit.dmg : 0).toBe(6);

    a.hp = 10;
    w.items.push(createItem(900, 'heart', a.pos.x, a.pos.y, a.pos.z));
    for (let i = 0; i < 5; i++) w.step([]);
    expect(a.hp).toBe(10 + HEART_HEAL * 2);
  });
});

describe('떨어졌을 때', () => {
  it('규칙을 켜지 않으면 바로 탈락한다', () => {
    const { w, b } = open({}, 'downtown');
    const events = drop(w, b);
    expect(events.some((e) => e.t === 'ko' && e.v === 1 && e.cause === 'fall')).toBe(true);
    expect(b.alive).toBe(false);
  });

  it('체력을 잃고 발 디딜 곳으로 돌아오고, 떨어뜨린 사람이 준 피해로 친다', () => {
    const { w, a, b } = open({ fallCost: 0.3 }, 'downtown');
    b.hp = 80; b.lastHitBy = a.id; b.lastHitTick = w.tick;
    const events = drop(w, b);
    expect(events.some((e) => e.t === 'ko')).toBe(false);
    expect(back(events)?.fell).toEqual({ lost: 30, by: a.id });
    expect(b.hp).toBe(50);
    expect(b.alive).toBe(true);
    expect(a.dmgDealt).toBe(30);
    expect(b.invuln).toBeGreaterThan(0);
    for (let i = 0; i < 60; i++) w.step([]);
    expect(b.grounded).toBe(true);
    expect(b.pos.y).toBeGreaterThan(-0.1);
  });

  it('남은 체력이 잃을 만큼보다 많지 않으면 탈락한다', () => {
    const { w, a, b } = open({ fallCost: 0.3 }, 'downtown');
    b.hp = 30; b.lastHitBy = a.id; b.lastHitTick = w.tick;
    const events = drop(w, b);
    expect(events.find((e) => e.t === 'ko')).toMatchObject({ v: 1, a: 0, cause: 'fall' });
    expect(back(events)).toBeUndefined();
  });

  it('스스로 떨어지면 아무도 준 피해로 치지 않는다', () => {
    const { w, a, b } = open({ fallCost: 0.3 }, 'downtown');
    expect(back(drop(w, b))?.fell?.by).toBe(-1);
    expect(a.dmgDealt).toBe(0);
  });
});

describe('잇달아 맞을 때의 넉백', () => {
  const pushed = (rules: Partial<Rules>): number => {
    const { w, a, b } = open(rules);
    b.consecBy = a.id; b.consecCount = C.CONSEC_HIT_KNOCKBACK_FROM;
    a.pos = { x: 0, y: 0, z: 0 }; a.yaw = 0; b.pos = { x: 0, y: 0, z: 1.2 };
    let fastest = 0;
    for (let i = 0; i < 20; i++) { w.step([inp(i < 2 ? BTN_ATTACK : 0)]); fastest = Math.max(fastest, b.vel.z); }
    return fastest;
  };
  it('규칙이 정한 만큼 곱해지고, 1 이면 몇 번을 맞아도 그대로다', () => {
    const flat = pushed({ consecKnock: 1 });
    expect(flat).toBeGreaterThan(0);
    expect(pushed({ consecKnock: BASE.consecKnock }) / flat).toBeCloseTo(1.5, 2);
    expect(pushed({ consecKnock: 2 }) / flat).toBeCloseTo(2, 2);
  });
});
