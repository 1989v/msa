// 모아 치기와 필살기. 규칙에서 켜지 않으면 아무 일도 없어야 한다.
import { afterEach, describe, expect, it } from 'vitest';
import { World, type WorldEvent } from '../src/world.ts';
import * as C from '../src/constants.ts';
import { BTN_ATTACK, BTN_GUARD, BTN_HEAVY, BTN_SPECIAL, type Input } from '../src/input.ts';
import { ACCESSORIES, ACCESSORY_IDS, type AccessoryId } from '../src/accessories.ts';
import { MOVES, PROJECTILE_MOVES, totalTicks, tuneShots } from '../src/moves.ts';
import { RULES, tuneRules, type Rules } from '../src/rules.ts';
import { ownerOf } from '../src/traits.ts';
import { POWER_MAX, SUPERS, isSuper } from '../src/supers.ts';
import { applySnapshot, decodePlayer, encodePlayer, encodeSnapshot } from '../src/snapshot.ts';
import { createPlayer, type Player } from '../src/player.ts';
import { createItem } from '../src/items.ts';
import { botInput, newBotMemory } from '../src/bot.ts';
import { STYLES, STYLE_IDS, type StyleId } from '../src/styles.ts';

const BASE = { ...RULES };
afterEach(() => tuneRules(BASE));

const CHARGE = { ticks: 30, hold: 20, mult: 2, extra: 2, fanMult: 3, launchH: 5, launchV: 6 };
const POWER = { deal: 1, take: 0.5 };
const inp = (btn = 0, mx = 0, mz = 0): Input => ({ seq: 0, mx, mz, btn });
const styleOf = (acc: AccessoryId): StyleId => (acc === 'none' ? 'fighter' : STYLE_IDS.find((id) => STYLES[id].accessories.includes(acc))!);

function place(p: Player, x: number, z: number, yaw: number): void { p.pos.x = x; p.pos.y = 0; p.pos.z = z; p.yaw = yaw; p.vel.x = p.vel.y = p.vel.z = 0; p.invuln = 0; }
/** a 가 +z 쪽 gap 만큼 떨어진 b 를 보고 선다. b 도 a 를 본다. */
function duel(acc: AccessoryId, rules: Partial<Rules>, gap = 1.3): { w: World; a: Player; b: Player } {
  tuneRules(rules);
  const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 4 });
  const a = w.addPlayer(0, 'A', 0, acc, false, styleOf(acc)), b = w.addPlayer(1, 'B', 1, 'none', false);
  for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
  w.items = [];
  place(a, 0, 0, 0); place(b, 0, gap, Math.PI);
  return { w, a, b };
}
/** a 가 hold 틱 동안 키를 누르고 있다가 뗀다. b 는 guard 를 누르고 있다. */
function press(w: World, btn: number, hold: number, ticks: number, guard = 0): WorldEvent[] {
  const out: WorldEvent[] = [];
  for (let i = 0; i < ticks; i++) out.push(...w.step([inp(i < hold ? btn : 0), inp(guard)]).map((e) => ({ ...e, tick: i })));
  return out;
}
const hitsOn = (events: WorldEvent[], v: number) => events.filter((e): e is Extract<WorldEvent, { t: 'hit' }> & { tick: number } => e.t === 'hit' && e.v === v && e.kind === 'hit');
const heavyOf = (acc: AccessoryId) => MOVES[ACCESSORIES[acc].heavy[0]!];

describe('모아 치기', () => {
  it('켜지 않으면 누르고 있어도 바로 나간다', () => {
    expect(BASE.charge).toBeNull();
    const { w, a, b } = duel('greatsword', {});
    const [hit] = hitsOn(press(w, BTN_HEAVY, 60, 60), b.id);
    expect(hit!.tick).toBe(heavyOf('greatsword').startup);
    expect(a.charge).toBe(0);
  });

  it('짧게 누르면 켜지 않았을 때와 같은 틱에 같은 피해로 맞는다', () => {
    const one = (rules: Partial<Rules>) => { const { w, b } = duel('greatsword', rules); const [hit] = hitsOn(press(w, BTN_HEAVY, 4, 50), b.id); return [hit!.tick, hit!.dmg, hit!.big]; };
    expect(one({ charge: CHARGE })).toEqual(one({ charge: null }));
  });

  it('다 모으면 그만큼 늦게 나가고, 더 아프고, 넘어뜨린다', () => {
    const { w, a, b } = duel('staff', { charge: CHARGE, poise: 200 });
    const [hit] = hitsOn(press(w, BTN_HEAVY, 100, 110), b.id), m = heavyOf('staff');
    const tap = duel('staff', { charge: CHARGE }), [plain] = hitsOn(press(tap.w, BTN_HEAVY, 2, 50), tap.b.id);
    expect(hit!.tick).toBe(m.startup + CHARGE.ticks + CHARGE.hold);
    expect(Math.abs(hit!.dmg - plain!.dmg * CHARGE.mult)).toBeLessThanOrEqual(1);
    expect([hit!.launch, hit!.big]).toEqual([true, true]);
    expect(a.hp).toBe(a.maxHp);
  });

  it('덜 모으고 떼면 보통 강공이다', () => {
    const { w, b } = duel('staff', { charge: CHARGE });
    const [hit] = hitsOn(press(w, BTN_HEAVY, 20, 70), b.id);
    expect(hit!.dmg).toBe(heavyOf('staff').damage);
    expect(hit!.big).toBeUndefined();
  });

  it('다 모은 강공은 막을 수 없다', () => {
    const lost = (hold: number) => { const { w, b } = duel('staff', { charge: CHARGE }); for (let i = 0; i < 3; i++) w.step([inp(), inp(BTN_GUARD)]); press(w, BTN_HEAVY, hold, 100, BTN_GUARD); return b.maxHp - b.hp; };
    expect(lost(2)).toBe(0);
    expect(lost(60)).toBeGreaterThan(0);
  });

  it('띄우지 않는 강공도 다 모으면 정한 만큼 띄운다', () => {
    const acc = ACCESSORY_IDS.find((id) => id !== 'none' && !PROJECTILE_MOVES[heavyOf(id).id as 'jab'] && heavyOf(id).effect === 'hitstun');
    const { w, b } = duel(acc ?? 'dagger', { charge: CHARGE });
    const events = press(w, BTN_HEAVY, 60, 90);
    expect(hitsOn(events, b.id)[0]!.launch).toBe(true);
  });

  it('모으는 동안 막기로 거둘 수 있다', () => {
    const { w, a, b } = duel('greatsword', { charge: CHARGE, chordTicks: 7 });
    press(w, BTN_HEAVY, 30, 30);
    expect(a.charge).toBeGreaterThan(10);
    for (let i = 0; i < 3; i++) w.step([inp(BTN_HEAVY | BTN_GUARD), inp()]);
    expect(a.state).toBe('guard');
    expect(b.hp).toBe(b.maxHp);
  });

  it('모으는 동안 맞으면 끊긴다', () => {
    const { w, a, b } = duel('greatsword', { charge: CHARGE }, 1.1);
    for (let i = 0; i < 25; i++) w.step([inp(BTN_HEAVY), inp(i === 12 ? BTN_ATTACK : 0)]);
    expect(a.hp).toBeLessThan(a.maxHp);
    expect(a.state).not.toBe('attack');
    expect(b.hp).toBe(b.maxHp);
  });

  it('여러 발을 쏘는 강공은 더 많이 나가고, 한 사람은 한 발에만 맞는다', () => {
    const shot = (hold: number) => {
      const { w, b } = duel('chakram', { charge: CHARGE }, 4);
      let most = 0; const events: WorldEvent[] = [];
      for (let i = 0; i < 90; i++) { events.push(...w.step([inp(i < hold ? BTN_HEAVY : 0), inp()])); most = Math.max(most, w.projectiles.length); }
      return { most, hits: hitsOn(events, b.id) };
    };
    const plain = shot(2), full = shot(60), spec = PROJECTILE_MOVES.ckHeavy!;
    expect(plain.most).toBe(spec.fanCount);
    expect(plain.hits.length).toBe(spec.fanCount);
    expect(full.most).toBe(spec.fanCount + CHARGE.extra);
    expect(full.hits.map((h) => [h.dmg, h.launch])).toEqual([[MOVES.ckHeavy.damage * CHARGE.fanMult, true]]);
  });
});

describe('같이 나간 탄', () => {
  const volley = (on: boolean, presses: number[], acc: AccessoryId = 'pistols') => {
    const { w, b } = duel(acc, { volleyOnce: on }, 1.6);
    const events: WorldEvent[] = [];
    for (let i = 0; i < 120; i++) events.push(...w.step([inp(presses.includes(i) ? BTN_HEAVY : 0), inp()]));
    return hitsOn(events, b.id).length;
  };
  it('켜지 않으면 붙어 선 상대에게 여러 발이 다 박힌다', () => { expect(volley(false, [0])).toBe(PROJECTILE_MOVES.gunBurst!.fanCount); });
  it('켜면 한 사람은 한 발에만 맞고, 다음에 쏜 것은 또 맞는다', () => {
    expect(volley(true, [0])).toBe(1);
    expect(volley(true, [0, 50])).toBe(2);
  });
  it('되돌아오는 원반 여럿은 가며 한 번, 오며 한 번만 맞힌다', () => {
    const most = (on: boolean) => Math.max(...[1.5, 2, 2.5, 3, 3.5, 4].map((gap) => {
      const { w, b } = duel('chakram', { volleyOnce: on, traits: { chakram: { comeback: 0.5 } } }, gap);
      const events: WorldEvent[] = [];
      for (let i = 0; i < 200; i++) events.push(...w.step([inp(i < 2 ? BTN_SPECIAL : 0), inp()]));
      return hitsOn(events, b.id).length;
    }));
    expect(most(false)).toBeGreaterThan(2);
    expect(most(true)).toBe(2);
  });
  it('두 사람이 같은 순간에 쏘면 두 사람 것에 다 맞는다', () => {
    const { w, b } = duel('pistols', { volleyOnce: true }, 1.6), c = w.addPlayer(2, 'C', 2, 'pistols', false, styleOf('pistols'));
    place(c, 0, 3.2, Math.PI);
    const events: WorldEvent[] = [];
    for (let i = 0; i < 40; i++) events.push(...w.step([inp(i === 0 ? BTN_HEAVY : 0), inp(), inp(i === 0 ? BTN_HEAVY : 0)]));
    expect(hitsOn(events, b.id).map((h) => h.a).sort()).toEqual([0, 2]);
  });
});

describe('탄의 사거리', () => {
  const base = PROJECTILE_MOVES.ckThrow!.range;
  afterEach(() => tuneShots({ ckThrow: { range: base } }));
  /** 차크람을 든 봇이 10m 떨어진 곳에서 처음 던질 때의 거리. */
  const firstThrow = () => {
    const { w, a, b } = duel('chakram', {}, 10), mind = newBotMemory(w.rng);
    for (let i = 0; i < 900; i++) { if (w.step([botInput(w, a, mind), inp()]).some((e) => e.t === 'shot')) return Math.hypot(a.pos.x - b.pos.x, a.pos.z - b.pos.z); b.hp = b.maxHp; }
    return Infinity;
  };
  it('줄이면 봇도 그만큼 다가가서 던진다', () => {
    expect(firstThrow()).toBeGreaterThan(8);
    tuneShots({ ckThrow: { range: 5 } });
    expect(firstThrow()).toBeLessThan(5);
  });
});

describe('필살기', () => {
  const full = (acc: AccessoryId, gap = 1.3, rules: Partial<Rules> = {}) => { const d = duel(acc, { power: POWER, ...rules }, gap); d.a.power = POWER_MAX; return d; };

  it('켜지 않으면 게이지가 차지 않고, 차 있어도 보통 기술이 나간다', () => {
    expect(BASE.power).toBeNull();
    const { w, a, b } = duel('greatsword', {});
    press(w, BTN_ATTACK, 1, 25);
    expect(b.hp).toBeLessThan(b.maxHp);
    expect([a.power, b.power]).toEqual([0, 0]);
    a.power = POWER_MAX; a.state = 'idle'; a.move = null;
    w.step([inp(BTN_SPECIAL), inp()]);
    expect(a.move).toBe(ACCESSORIES.greatsword.special);
  });

  it('악세서리마다 서로 다른 필살기가 있고, 그 악세서리의 기술로 친다', () => {
    expect(new Set(Object.values(SUPERS)).size).toBe(ACCESSORY_IDS.length);
    for (const acc of ACCESSORY_IDS) {
      expect(isSuper(MOVES[SUPERS[acc]].id), acc).toBe(true);
      if (acc !== 'none') expect(ownerOf(SUPERS[acc]), acc).toEqual({ acc, kind: 'special' });
      expect(isSuper(ACCESSORIES[acc].special), acc).toBe(false);
    }
  });

  it('주고받은 피해만큼 차고, 100 을 넘지 않는다', () => {
    const { w, a, b } = duel('greatsword', { power: POWER });
    press(w, BTN_ATTACK, 1, 25);
    const dealt = b.maxHp - b.hp;
    expect(dealt).toBeGreaterThan(0);
    expect(a.power).toBeCloseTo(dealt * POWER.deal);
    expect(b.power).toBeCloseTo(dealt * POWER.take);
    a.power = b.power = POWER_MAX - 1; a.state = b.state = 'idle'; a.move = null; place(a, 0, 0, 0); place(b, 0, 1.3, Math.PI);
    press(w, BTN_ATTACK, 1, 25);
    expect([a.power, b.power]).toEqual([POWER_MAX, POWER_MAX]);
  });

  it('가득 차야 나가고, 쓰면 비고, 기술 대기 시간을 보지도 건드리지도 않는다', () => {
    const { w, a } = full('spear', 6);
    a.power = POWER_MAX - 1; a.cooldown = 200;
    w.step([inp(BTN_SPECIAL), inp()]);
    expect(a.state).toBe('idle');
    w.step([inp(), inp()]);
    a.power = POWER_MAX;
    w.step([inp(BTN_SPECIAL), inp()]);
    expect([a.move, a.power, a.cooldown]).toEqual([SUPERS.spear, 0, 197]);
  });

  it('필살기로 준 피해로는 다시 차지 않는다', () => {
    const { w, a, b } = full('greatsword');
    press(w, BTN_SPECIAL, 1, 50);
    expect(b.hp).toBeLessThan(b.maxHp);
    expect(a.power).toBe(0);
    expect(b.power).toBeGreaterThan(0);
  });

  it('준비하는 동안은 맞지 않고, 나간 뒤에는 맞는다', () => {
    const { w, a } = full('chain', 1.1);
    w.step([inp(BTN_SPECIAL), inp(BTN_ATTACK)]);
    for (let i = 1; i < MOVES.ultChain.startup - 1; i++) w.step([inp(), inp(i % 8 === 0 ? BTN_ATTACK : 0)]);
    expect(a.hp).toBe(a.maxHp);
    const late = full('hammer', 1.1);
    press(late.w, BTN_SPECIAL, 1, MOVES.ultHammer.startup + MOVES.ultHammer.active + 2);
    late.b.state = 'idle'; late.b.grounded = true; late.b.move = null; place(late.b, 0, 1.1, Math.PI);
    for (let i = 0; i < 12; i++) late.w.step([inp(), inp(i === 0 ? BTN_ATTACK : 0)]);
    expect(late.a.hp).toBeLessThan(late.a.maxHp);
  });

  it.each(ACCESSORY_IDS)('%s: 막고 있는 상대도 맞고, 피해가 보통 기술보다 크다', (acc) => {
    const { w, b } = full(acc, 1.4);
    for (let i = 0; i < 3; i++) w.step([inp(), inp(BTN_GUARD)]);
    const events = press(w, BTN_SPECIAL, 1, totalTicks(MOVES[SUPERS[acc]]) + 30, BTN_GUARD), hits = hitsOn(events, b.id);
    const dealt = hits.reduce((sum, h) => sum + h.dmg, 0);
    expect(dealt).toBeGreaterThanOrEqual(18);
    expect(dealt).toBeLessThanOrEqual(45);
    expect(hits.every((h) => h.big)).toBe(true);
    // 더블탭의 난사만 상대를 세워 두고, 나머지는 마지막에 반드시 날려 보낸다
    expect(hits.at(-1)!.launch).toBe(acc !== 'pistols');
  });

  it('몰아치는 필살기는 마지막 타 전에는 띄우지 않는다', () => {
    const { w, b } = full('knuckle', 1.2);
    const hits = hitsOn(press(w, BTN_SPECIAL, 1, 100), b.id);
    expect(hits.length).toBeGreaterThan(5);
    expect(hits.slice(0, -1).some((h) => h.launch)).toBe(false);
    expect(hits.at(-1)!.dmg).toBe(MOVES.ultKnuckle.finishDamage);
  });

  it('꿰뚫는 필살기는 앞뒤로 선 두 사람을 다 맞히고, 보통 탄은 앞사람에서 멈춘다', () => {
    const both = (btn: number) => {
      const { w, a, b } = full('spear', 2.5);
      if (btn !== BTN_SPECIAL) { a.acc = 'cannon'; a.ammo = 5; }
      const c = w.addPlayer(2, 'C', 2, 'none', false); place(c, 0, 5, Math.PI);
      press(w, btn, 1, 90);
      return [b.hp < b.maxHp, c.hp < c.maxHp];
    };
    expect(both(BTN_SPECIAL)).toEqual([true, true]);
    expect(both(BTN_ATTACK)).toEqual([true, false]);
  });

  it('쏟아붓는 필살기는 한 번에 나간 탄 가운데 하나만 맞는다', () => {
    const { w, b } = full('pistols', 1.0);
    const hits = hitsOn(press(w, BTN_SPECIAL, 1, 90), b.id), volleys = Math.ceil(MOVES.ultPistols.active / PROJECTILE_MOVES.ultPistols!.every);
    expect(hits.length).toBeGreaterThan(3);
    expect(hits.length).toBeLessThanOrEqual(volleys);
  });

  it('꿰뚫는 필살기는 상자를 부수고도 나아간다', () => {
    const { w, b } = full('spear', 9);
    w.items = [{ ...createItem(900, 'crate', 0, 0, 2.5), hp: 1 }];
    press(w, BTN_SPECIAL, 1, 90);
    expect(w.items.some((it) => it.id === 900 && it.hp > 0)).toBe(false);
    expect(b.hp).toBeLessThan(b.maxHp);
  });

  it.each(['pistols', 'chakram', 'cannon'] as const)('%s: 필살기는 탄을 쓰지 않는다', (acc) => {
    const { w, a } = full(acc, 9);
    const before = a.ammo;
    press(w, BTN_SPECIAL, 1, 60);
    expect(a.ammo).toBe(before);
  });
});

describe('모아 치기와 필살기의 스냅샷', () => {
  it('모은 힘과 게이지는 스냅샷을 거쳐도 같고, 없으면 아무것도 더 보내지 않는다', () => {
    const make = () => createPlayer(0, 'A', 0, 'rocket', false, 3);
    const plain = make(), marked = Object.assign(make(), { charge: 12, power: 64.5 }), got = make();
    expect(encodePlayer(marked).length).toBeGreaterThan(encodePlayer(plain).length);
    decodePlayer(got, encodePlayer(marked));
    expect([got.charge, got.power, got.burn, got.slowMult]).toEqual([12, 64.5, 0, 1]);
    decodePlayer(got, encodePlayer(plain));
    expect([got.charge, got.power]).toEqual([0, 0]);
  });

  it('모아서 쏜 탄과 꿰뚫는 탄은 스냅샷을 거쳐도 그대로다', () => {
    const copyOf = (w: World) => { const copy = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 4 }); applySnapshot(copy, encodeSnapshot(w)); return copy.projectiles; };
    const one = duel('chakram', { charge: CHARGE }, 9);
    for (let i = 0; i < 90 && one.w.projectiles.length === 0; i++) one.w.step([inp(i < 60 ? BTN_HEAVY : 0), inp()]);
    expect(copyOf(one.w).map((p) => [p.boost, p.back])).toEqual(one.w.projectiles.map(() => [true, undefined]));
    const two = duel('spear', { power: POWER }, 9);
    two.a.power = POWER_MAX;
    for (let i = 0; i < 60 && two.w.projectiles.length === 0; i++) two.w.step([inp(i === 0 ? BTN_SPECIAL : 0), inp()]);
    expect(copyOf(two.w).map((p) => [p.pierce, p.boost])).toEqual([[true, undefined]]);
  });
});

describe('봇', () => {
  it('게이지가 차면 필살기를 쓰고, 가끔 강공을 끝까지 모은다', () => {
    tuneRules({ charge: CHARGE, power: { deal: 3, take: 3 } });
    let supers = 0, charged = 0;
    for (let seed = 1; seed <= 4; seed++) {
      const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 60, seed });
      const accs: AccessoryId[] = ['greatsword', 'staff', 'knuckle', 'anchor'];
      accs.forEach((acc, i) => w.addPlayer(i, acc, 0, acc, true, styleOf(acc)));
      const memories = accs.map(() => newBotMemory(w.rng));
      for (let t = 0; t < 3000; t++) {
        for (const e of w.step(w.players.slice(0, 4).map((p, i) => botInput(w, p!, memories[i]!)))) if (e.t === 'hit' && e.big && e.a >= 0) { if (isSuper(w.players[e.a]!.move)) supers++; else charged++; }
      }
    }
    expect(supers).toBeGreaterThan(5);
    expect(charged).toBeGreaterThan(2);
  });

  it('기술이 대기 중이어도 게이지가 차 있으면 필살기를 쓴다', () => {
    tuneRules({ power: POWER });
    const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 60, seed: 3 });
    for (let i = 0; i < 4; i++) w.addPlayer(i, `봇${i}`, 0, 'staff', true, 'martial');
    const memories = w.players.map(() => newBotMemory(w.rng));
    let used = 0;
    for (let t = 0; t < 1800; t++) {
      for (const p of w.players.slice(0, 4)) { p!.cooldown = 500; p!.power = POWER_MAX; }
      w.step(w.players.slice(0, 4).map((p, i) => botInput(w, p!, memories[i]!)));
      if (w.players.some((p) => p && isSuper(p.move) && p.t === 1)) used++;
    }
    expect(used).toBeGreaterThan(5);
  });
});
