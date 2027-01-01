// 악세서리의 특성. 규칙에 적은 악세서리만 그 일을 하고, 적지 않으면 아무 일도 없어야 한다.
import { afterEach, describe, expect, it } from 'vitest';
import { World } from '../src/world.ts';
import * as C from '../src/constants.ts';
import { BTN_ATTACK, BTN_GUARD, BTN_HEAVY, BTN_JUMP, BTN_SPECIAL, type Input } from '../src/input.ts';
import { ACCESSORIES, ACCESSORY_IDS, type AccessoryId } from '../src/accessories.ts';
import { MOVES, PROJECTILE_MOVES, totalTicks } from '../src/moves.ts';
import { RULES, tuneRules } from '../src/rules.ts';
import { ownerOf, type Trait } from '../src/traits.ts';
import { decodePlayer, encodePlayer, encodeSnapshot, applySnapshot } from '../src/snapshot.ts';
import { createPlayer, type Player } from '../src/player.ts';
import type { StyleId } from '../src/styles.ts';

const BASE = { ...RULES };
afterEach(() => tuneRules(BASE));

const inp = (btn = 0, mx = 0, mz = 0): Input => ({ seq: 0, mx, mz, btn });
const STYLE_OF: Partial<Record<AccessoryId, StyleId>> = { rocket: 'fighter', knuckle: 'fighter', chain: 'fighter', shield: 'grappler', claw: 'grappler', anchor: 'grappler', pistols: 'speedster', dagger: 'speedster', chakram: 'speedster', greatsword: 'heavy', hammer: 'heavy', cannon: 'heavy', spear: 'martial', staff: 'martial', nunchaku: 'martial' };
const style = (acc: AccessoryId): StyleId => STYLE_OF[acc] ?? 'fighter';

/** a 가 +z 쪽 gap 만큼 떨어진 b 를 보고 선다. b 도 a 를 본다. */
function duel(acc: AccessoryId, trait: Trait | null, gap = 1.3, other: AccessoryId = 'none', owner: AccessoryId = acc): { w: World; a: Player; b: Player } {
  tuneRules({ traits: trait ? { [owner]: trait } : {} });
  const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 4 });
  const a = w.addPlayer(0, 'A', 0, acc, false, style(acc));
  const b = w.addPlayer(1, 'B', 1, other, false, style(other));
  for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
  w.items = [];
  place(a, 0, 0); place(b, gap, Math.PI);
  return { w, a, b };
}
function place(p: Player, z: number, yaw: number): void { p.pos.x = 0; p.pos.y = 0; p.pos.z = z; p.yaw = yaw; p.vel.x = p.vel.y = p.vel.z = 0; p.invuln = 0; }
/** a 가 키를 한 번 누르고, 그 뒤 ticks 만큼 지난다. */
function press(w: World, btn: number, ticks: number, guard = 0): void {
  w.step([inp(btn), inp(guard)]);
  for (let i = 1; i < ticks; i++) w.step([inp(), inp(guard)]);
}
const heavyOf = (acc: AccessoryId) => MOVES[ACCESSORIES[acc].heavy[0]!];
const specialOf = (acc: AccessoryId) => MOVES[ACCESSORIES[acc].special];

describe('악세서리의 특성', () => {
  it('아무것도 적지 않은 것이 기본값이다', () => {
    expect(BASE.traits).toEqual({});
    const { w, b } = duel('rocket', null);
    press(w, BTN_HEAVY, 30);
    expect(b.hp).toBeLessThan(b.maxHp);
    expect([b.burn, b.slow, b.bound, b.open]).toEqual([0, 0, 0, 0]);
  });

  it('모든 악세서리의 동작은 제 주인을 안다', () => {
    for (const acc of ACCESSORY_IDS) {
      if (acc === 'none') continue;
      const { combo, heavy, special } = ACCESSORIES[acc];
      for (const id of combo) expect(ownerOf(id), id).toEqual({ acc, kind: 'light' });
      for (const id of heavy) expect(ownerOf(id), id).toEqual({ acc, kind: 'heavy' });
      expect(ownerOf(special), special).toEqual({ acc, kind: 'special' });
    }
    expect(ownerOf('jab')).toBeUndefined();
  });

  it('불: 강공에 맞으면 정한 간격으로 체력이 줄고, 불만으로는 쓰러지지 않는다', () => {
    const { w, b } = duel('rocket', { burn: { ticks: 90, every: 30, damage: 2 } });
    press(w, BTN_HEAVY, heavyOf('rocket').startup + 1);
    expect(b.burn).toBeGreaterThan(80);
    const after = b.hp;
    for (let i = 0; i < 95; i++) w.step([]);
    expect(after - b.hp).toBe(6);
    expect(b.burn).toBe(0);

    b.hp = 2; b.burn = 90; b.burnFrom = 'rocket'; b.burnBy = 0;
    for (let i = 0; i < 95; i++) w.step([]);
    expect(b.hp).toBe(1);
    expect(b.state).not.toBe('dead');
  });

  it('불: 약공으로는 붙지 않는다', () => {
    const { w, b } = duel('rocket', { burn: { ticks: 90, every: 30, damage: 2 } });
    press(w, BTN_ATTACK, 15);
    expect(b.hp).toBeLessThan(b.maxHp);
    expect(b.burn).toBe(0);
  });

  it('느려짐: 걷는 거리가 정한 비율로 준다', () => {
    const walked = (slow: number) => {
      const { w, b } = duel('chain', { slow: { ticks: 200, mult: 0.5 } }, 6);
      if (slow) { b.slow = slow; b.slowMult = 0.5; }
      const from = b.pos.z;
      for (let i = 0; i < 30; i++) w.step([inp(), inp(0, 0, 1)]);
      return b.pos.z - from;
    };
    expect(walked(200) / walked(0)).toBeCloseTo(0.5, 1);
  });

  it('느려짐: 강공에 맞으면 걸리고, 약공으로는 걸리지 않는다', () => {
    const slowed = (btn: number) => { const { w, b } = duel('chain', { slow: { ticks: 200, mult: 0.5 } }, 1.8); press(w, btn, 16); expect(b.hp).toBeLessThan(b.maxHp); return [b.slow > 180, b.slowMult]; };
    expect(slowed(BTN_HEAVY)).toEqual([true, 0.5]);
    expect(slowed(BTN_ATTACK)).toEqual([false, 1]);
  });

  it('발 묶임: 강공에 맞으면 뛰지 못하고, 풀리면 다시 뛴다', () => {
    const { w, b } = duel('anchor', { bind: 40 }, 1.5);
    press(w, BTN_HEAVY, heavyOf('anchor').startup + 1);
    expect(b.bound).toBeGreaterThan(30);
    place(b, 6, Math.PI); b.state = 'idle'; b.grounded = true; b.move = null; b.bound = 10;
    w.step([inp(), inp(BTN_JUMP)]);
    expect(b.grounded).toBe(true);
    for (let i = 0; i < 12; i++) w.step([inp(), inp()]);
    w.step([inp(), inp(BTN_JUMP)]);
    expect(b.grounded).toBe(false);
  });

  it('누워 있는 동안에는 걸린 상태의 시간이 가지 않는다', () => {
    const { w, b } = duel('anchor', { bind: 40 }, 6);
    b.bound = 40; b.state = 'down'; b.t = 0;
    for (let i = 0; i < 10; i++) w.step([]);
    expect(b.state).toBe('down');
    expect(b.bound).toBe(40);
  });

  it('가드: 해머는 가드를 더 깎고, 브레이커는 막아도 체력이 준다', () => {
    const guardLeft = (trait: Trait | null, acc: AccessoryId) => {
      const { w, b } = duel(acc, trait, 1.5);
      for (let i = 0; i < 3; i++) w.step([inp(), inp(BTN_GUARD)]);
      press(w, BTN_ATTACK, MOVES[ACCESSORIES[acc].combo[0]!].startup + 2, BTN_GUARD);
      return { guard: C.GUARD_MAX - b.guard, hp: b.maxHp - b.hp };
    };
    const plain = guardLeft(null, 'hammer'), heavy = guardLeft({ guardDrain: 2 }, 'hammer');
    expect(plain.guard).toBeGreaterThan(0);
    expect(heavy.guard).toBeCloseTo(plain.guard * 2, 1);
    expect(guardLeft(null, 'greatsword').hp).toBe(0);
    expect(guardLeft({ chip: 0.5 }, 'greatsword').hp).toBe(Math.round(MOVES.gs1.damage * 0.5));
  });

  it('등 뒤: 대거는 등을 보인 상대에게 더 아프다', () => {
    const dealt = (yaw: number, trait: Trait | null) => {
      const { w, b } = duel('dagger', trait, 1.1);
      b.yaw = yaw;
      press(w, BTN_ATTACK, MOVES.dg1.startup + 2);
      return b.maxHp - b.hp;
    };
    const front = dealt(Math.PI, { back: 2 }), back = dealt(0, { back: 2 });
    expect(front).toBeGreaterThan(0);
    expect(front).toBe(dealt(Math.PI, null));
    expect(back).toBeGreaterThan(front * 1.5);
  });

  it('창끝: 스파이크는 멀리서 맞혀야 더 아프다', () => {
    const dealt = (gap: number, trait: Trait | null) => {
      const { w, b } = duel('spear', trait, gap);
      press(w, BTN_ATTACK, MOVES.sp1.startup + 2);
      return b.maxHp - b.hp;
    };
    const trait = { tip: { from: 1.8, mult: 2 } };
    expect(dealt(1.5, trait)).toBe(dealt(1.5, null));
    expect(dealt(2.1, trait)).toBeGreaterThan(dealt(2.1, null) * 1.5);
  });

  it('달아오름: 너클은 이어서 맞힐수록 아프고, 쉬면 식는다', () => {
    const { w, a, b } = duel('knuckle', { heat: { step: 0.5, max: 2, ticks: 60 } }, 1.1);
    const once = () => { place(b, 1.1, Math.PI); b.state = 'idle'; b.grounded = true; b.consecCount = 0; const before = b.hp; press(w, BTN_ATTACK, totalTicks(MOVES.kn1) + 2); return before - b.hp; };
    const first = once(), second = once(), third = once(), fourth = once();
    expect(second).toBeGreaterThan(first);
    expect(third).toBeGreaterThan(second);
    expect(fourth).toBe(third);
    expect(a.heat).toBe(2);
    for (let i = 0; i < 70; i++) w.step([]);
    expect(a.heat).toBe(0);
    expect(once()).toBe(first);
  });

  it('기술 대기: 넌척은 맞힐 때마다 줄고, 허공을 치면 그대로다', () => {
    const left = (gap: number) => {
      const { w, a } = duel('nunchaku', { refund: 50 }, gap);
      a.cooldown = 300;
      press(w, BTN_ATTACK, 12);
      return a.cooldown;
    };
    expect(left(1.1)).toBe(300 - 12 - 50);
    expect(left(6)).toBe(300 - 12);
  });

  it('빈틈: 클로의 기술에 맞은 상대는 누구에게 맞든 더 아프다', () => {
    const { w, b } = duel('claw', { open: { ticks: 120, mult: 2 } }, 3.2);
    press(w, BTN_SPECIAL, specialOf('claw').startup + 3);
    expect(b.open).toBeGreaterThan(100);
    const jab = (open: number) => {
      const { w: w2, b: b2 } = duel('claw', { open: { ticks: 120, mult: 2 } }, 1.1);
      b2.open = open; b2.openMult = 2;
      press(w2, BTN_ATTACK, 9);
      return b2.maxHp - b2.hp;
    };
    expect(jab(100)).toBeCloseTo(jab(0) * 2, 0);
  });

  it('튕겨 내기: 월이 막으면 때린 쪽이 굳는다', () => {
    const state = (trait: Trait | null) => {
      const { w, a } = duel('knuckle', trait, 1.2, 'shield', 'shield');
      for (let i = 0; i < 3; i++) w.step([inp(), inp(BTN_GUARD)]);
      press(w, BTN_ATTACK, MOVES.kn1.startup + 2, BTN_GUARD);
      return a.state;
    };
    expect(state(null)).toBe('attack');
    expect(state({ repel: 20 })).toBe('hitstun');
  });

  it('되돌려 보내기: 스태프가 막은 탄은 쏜 사람이 맞는다', () => {
    const { w, a, b } = duel('cannon', { reflect: true }, 4, 'staff', 'staff');
    for (let i = 0; i < 3; i++) w.step([inp(), inp(BTN_GUARD)]);
    press(w, BTN_ATTACK, 70, BTN_GUARD);
    expect(b.hp).toBe(b.maxHp);
    expect(a.hp).toBeLessThan(a.maxHp);
  });

  it('되돌아오기: 차크람은 돌아오는 길에 한 번 더 친다', () => {
    const hits = (trait: Trait | null) => {
      const { w, b } = duel('chakram', trait, 4);
      w.step([inp(BTN_ATTACK), inp()]);
      let n = 0;
      for (let i = 0; i < 160; i++) { n += w.step([]).filter((e) => e.t === 'hit' && e.v === b.id).length; place(b, 4, Math.PI); }
      return n;
    };
    expect(hits(null)).toBe(1);
    expect(hits({ comeback: 0.5 })).toBe(2);
  });

  it('번지는 폭발: 캐논의 포탄은 곁의 상대까지 맞힌다', () => {
    const near = (trait: Trait | null) => {
      const { w } = duel('cannon', trait, 4);
      const c = w.addPlayer(2, 'C', 2, 'none', false);
      place(c, 4, Math.PI); c.pos.x = 1.2;
      press(w, BTN_ATTACK, 60);
      return c.maxHp - c.hp;
    };
    expect(near(null)).toBe(0);
    expect(near({ splash: { radius: 1.6, mult: 0.5 } })).toBeGreaterThan(0);
  });

  it('다시 채우기: 더블탭은 기술을 쓰면 탄이 찬다', () => {
    const { w, a } = duel('pistols', { refill: true }, 6);
    a.ammo = 6;
    press(w, BTN_SPECIAL, specialOf('pistols').startup + 4);
    expect(PROJECTILE_MOVES.gunRoll).toBeTruthy();
    expect(a.ammo).toBe(ACCESSORIES.pistols.ammo);
  });

  it('걸린 상태는 스냅샷을 거쳐도 같고, 없으면 아무것도 더 보내지 않는다', () => {
    const plain = createPlayer(0, 'A', 0, 'rocket', false, 3), marked = createPlayer(0, 'A', 0, 'rocket', false, 3);
    Object.assign(marked, { burn: 40, burnBy: 2, burnFrom: 'rocket', slow: 30, slowMult: 0.68, bound: 12, open: 9, openMult: 1.25, heat: 3, heatLeft: 44 });
    expect(encodePlayer(marked).length).toBeGreaterThan(encodePlayer(plain).length);
    const got = createPlayer(0, 'A', 0, 'rocket', false, 3);
    for (const one of [{ burn: 5 }, { slow: 5 }, { bound: 5 }, { open: 5 }, { heat: 2 }]) {
      const only = Object.assign(createPlayer(0, 'A', 0, 'rocket', false, 3), one);
      decodePlayer(got, encodePlayer(only));
      expect(got).toMatchObject(one);
    }
    decodePlayer(got, encodePlayer(marked));
    for (const key of ['burn', 'burnBy', 'burnFrom', 'slow', 'slowMult', 'bound', 'open', 'openMult', 'heat', 'heatLeft'] as const) expect(got[key], key).toEqual(marked[key]);
    decodePlayer(got, encodePlayer(plain));
    expect([got.burn, got.slow, got.bound, got.open, got.heat]).toEqual([0, 0, 0, 0, 0]);
  });

  it('되돌아오는 탄은 스냅샷을 거쳐도 되돌아온다', () => {
    const { w } = duel('chakram', { comeback: 0.5 }, 9);
    w.step([inp(BTN_ATTACK), inp()]);
    for (let i = 0; i < 60 && !w.projectiles.some((pr) => pr.back); i++) w.step([]);
    expect(w.projectiles.some((pr) => pr.back)).toBe(true);
    const copy = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 4 });
    applySnapshot(copy, encodeSnapshot(w));
    expect(copy.projectiles[0]!.back).toBe(true);
  });
});
