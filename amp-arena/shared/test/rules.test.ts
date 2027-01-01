// 게임마다 달리 쓰는 규칙(rules.ts). 기본값에서는 기존 아레나와 같아야 하고, 켜면 1인칭판의 동작이 나와야 한다.
import { afterEach, describe, expect, it } from 'vitest';
import { BTN_ATTACK, BTN_GUARD, BTN_HEAVY, BTN_JUMP, COUNTDOWN_TICKS, EMPTY_INPUT, MOVES, RULES, World, tuneRules } from '../src/index.ts';
import type { Input, Player } from '../src/index.ts';

const BASE = { ...RULES };
afterEach(() => tuneRules(BASE));

/** 1.2m 앞에 마주 선 두 사람. a 가 v 를 본다. */
function duel(): { w: World; a: Player; v: Player; run: (ticks: number, a?: Partial<Input>, v?: Partial<Input>) => void } {
  const w = new World({ mapId: 'rooftop', modeId: 'ffa_dm', seconds: 120, seed: 5, items: false });
  const a = w.addPlayer(0, 'a', 0, 'none', false, 'fighter')!, v = w.addPlayer(1, 'v', 0, 'none', false, 'fighter')!;
  for (let t = 0; t <= COUNTDOWN_TICKS; t++) w.step([EMPTY_INPUT, EMPTY_INPUT]);
  a.pos = { x: 0, y: 0, z: 0 }; v.pos = { x: 0, y: 0, z: 1.2 }; a.yaw = 0; v.yaw = Math.PI;
  a.invuln = v.invuln = 0;
  let seq = 0;
  return { w, a, v, run: (ticks, ia = {}, iv = {}) => { for (let t = 0; t < ticks; t++) w.step([{ ...EMPTY_INPUT, seq: ++seq, look: 0, ...ia }, { ...EMPTY_INPUT, seq, look: Math.PI, ...iv }]); } };
}
/** 한 틱만 누른다. */
const press = (d: ReturnType<typeof duel>, btn: number, after: number) => { d.run(1, { btn }); d.run(after); };

describe('버티기', () => {
  it('기본값에서는 강공 한 방에 넘어진다', () => {
    const d = duel();
    press(d, BTN_HEAVY, 14);
    expect(d.v.state).toBe('launched');
  });
  it('켜면 단발 강공은 휘청으로 버틴다', () => {
    tuneRules({ poise: 30 });
    const d = duel();
    press(d, BTN_HEAVY, 14);
    expect(d.v.state).toBe('hitstun');
    expect(d.v.hp).toBeLessThan(d.v.maxHp);
  });
  it('피해가 쌓이면 같은 강공에 넘어진다', () => {
    tuneRules({ poise: 30 });
    const d = duel();
    press(d, BTN_HEAVY, 14);
    d.v.poiseTaken = 25;
    d.v.poiseAt = d.w.tick;
    d.run(60);
    d.v.pos = { x: 0, y: 0, z: 1.2 };
    press(d, BTN_HEAVY, 14);
    expect(d.v.state).toBe('launched');
  });
});

describe('뛰는 중에 맞기', () => {
  const hitInAir = () => {
    const d = duel();
    d.run(1, { btn: BTN_ATTACK }, { btn: BTN_JUMP });
    d.run(7);
    return d.v.state;
  };
  it('기본값에서는 약공에도 넘어진다', () => { expect(hitInAir()).toBe('launched'); });
  it('켜면 움찔하기만 한다', () => { tuneRules({ airFlinch: true }); expect(hitInAir()).toBe('hitstun'); });
});

describe('일어나기', () => {
  const lay = () => { const d = duel(); d.v.state = 'down'; d.v.t = 0; d.run(10); return d; };
  it('기본값에서는 누워 있을 때 점프를 눌러도 그대로다', () => { const d = lay(); d.run(1, {}, { btn: BTN_JUMP }); expect(d.v.state).toBe('down'); });
  it('켜면 점프로 바로 일어나고, 일어난 뒤 잠깐 맞지 않는다', () => {
    tuneRules({ quickRiseAfter: 6, getupTicks: 14, getupInvuln: 60 });
    const d = lay();
    d.run(1, {}, { btn: BTN_JUMP });
    expect(d.v.state).toBe('getup');
    d.run(15);
    expect(d.v.state).toBe('idle');
    expect(d.v.invuln).toBeGreaterThan(40);
  });
});

describe('가까운 상대 쪽으로 돌려 주기', () => {
  /** 상대가 정면에서 60도 옆에 있을 때 약공이 맞는가. 시선을 보내지 않는다. */
  const swing = (bot: boolean) => {
    const d = duel();
    d.a.bot = bot;
    d.v.pos = { x: Math.sin(Math.PI / 3) * 1.2, y: 0, z: Math.cos(Math.PI / 3) * 1.2 };
    d.run(1, { btn: BTN_ATTACK, look: undefined });
    d.run(10, { look: undefined });
    return d.v.hp < d.v.maxHp;
  };
  it('기본값(30도)에서는 60도 옆의 상대를 놓친다', () => { expect(swing(false)).toBe(false); });
  it('넓히면 사람은 돌아서 맞히고, 봇은 그대로다', () => { tuneRules({ assistDeg: 80 }); expect(swing(false)).toBe(true); expect(swing(true)).toBe(false); });
});

describe('공격하며 걷기', () => {
  const step = () => { const d = duel(); d.v.pos.z = 8; d.run(1, { btn: BTN_ATTACK, mz: 1 }); d.run(8, { mz: 1 }); return d.a.pos.z; };
  it('기본값에서는 발이 멈춘다', () => { expect(step()).toBeLessThan(0.1); });
  it('켜면 치면서 나아간다', () => { tuneRules({ attackMove: 0.55 }); expect(step()).toBeGreaterThan(0.2); });
});

describe('반격기', () => {
  /** a 가 가드를 올린 채 v 의 약공을 막은 순간까지 간다. */
  const block = (acc: 'none' | 'greatsword' = 'none') => {
    const d = duel();
    d.a.acc = acc;
    d.run(2, { btn: BTN_GUARD });
    d.run(1, { btn: BTN_GUARD }, { btn: BTN_ATTACK });
    for (let i = 0; i < 20 && d.a.counterT === 0; i++) d.run(1, { btn: BTN_GUARD });
    expect(d.a.counterT).toBeGreaterThan(0);
    return d;
  };
  const ON = { counterMaster: true, counterWindow: 30, counterCost: 2 };

  it('기본값에서는 약공·강공 모두 같은 반격이고, 체력을 쓰지 않고, 반격하는 동안 맞는다', () => {
    for (const btn of [BTN_ATTACK, BTN_HEAVY]) {
      const d = block();
      d.run(1, { btn: BTN_GUARD | btn });
      expect(d.a.move).toBe('counter');
      expect(d.a.hp).toBe(d.a.maxHp);
      d.v.state = 'attack'; d.v.move = 'jab'; d.v.t = MOVES.jab.startup - 1; d.v.hitMask = 0;
      d.run(1, {}, {});
      expect(d.a.state).toBe('hitstun');
    }
  });
  it('켜면 약공은 빠른 반격, 강공은 그 직업·악세서리의 마무리 기술로 반격한다', () => {
    tuneRules(ON);
    let d = block();
    d.run(1, { btn: BTN_GUARD | BTN_ATTACK });
    expect(d.a.move).toBe('counter');
    d = block();
    d.run(1, { btn: BTN_GUARD | BTN_HEAVY });
    expect(d.a.move).toBe('haymaker');
    d = block('greatsword');
    d.run(1, { btn: BTN_GUARD | BTN_HEAVY });
    expect(d.a.move).toBe('gsOverhead');
  });
  it('켜면 반격하는 동안 맞지 않고, 맞히면 버티는 상대도 넘어진다', () => {
    tuneRules({ ...ON, poise: 30 });
    const d = block();
    d.run(1, { btn: BTN_GUARD | BTN_ATTACK });
    const hp = d.a.hp;
    d.v.state = 'attack'; d.v.move = 'jab'; d.v.t = MOVES.jab.startup - 1; d.v.hitMask = 0;
    d.run(1);
    expect(d.a.state).toBe('attack');
    expect(d.a.hp).toBe(hp);
    d.run(8);
    expect(d.v.state).toBe('launched');
  });
  it('켜면 체력을 조금 쓰지만 그것으로 쓰러지지는 않는다', () => {
    tuneRules(ON);
    let d = block();
    d.run(1, { btn: BTN_GUARD | BTN_ATTACK });
    expect(d.a.hp).toBe(d.a.maxHp - 2);
    d = block();
    d.a.hp = 1.5;
    d.run(1, { btn: BTN_GUARD | BTN_ATTACK });
    expect(d.a.hp).toBe(1);
  });
  it('켜면 막자마자 가드를 뗀 뒤에 눌러도 반격이고, 막지 않았으면 그냥 약공이다', () => {
    tuneRules(ON);
    const d = block();
    d.run(2);
    d.run(1, { btn: BTN_ATTACK });
    expect(d.a.move).toBe('counter');
    const bot = block();
    bot.a.bot = true;
    bot.run(2);
    bot.run(1, { btn: BTN_ATTACK });
    expect(bot.a.move).toBe('jab');
    const idle = duel();
    idle.run(4, { btn: BTN_GUARD });
    idle.run(1, { btn: BTN_GUARD | BTN_ATTACK });
    expect(idle.a.state).toBe('guard');
  });
  it('방향키를 누르고 있으면 막은 쪽이 아닌 그쪽으로 반격한다', () => {
    tuneRules(ON);
    const d = block();
    d.run(1, { btn: BTN_GUARD | BTN_ATTACK, mx: 1, look: undefined });
    expect(Math.sin(d.a.yaw)).toBeCloseTo(1);
  });
});

describe('가드를 올릴 때 돌아서기', () => {
  /** 등 뒤에 상대를 두고 가드를 올린다. */
  const turn = (bot = false) => { const d = duel(); d.a.yaw = Math.PI; d.a.bot = bot; d.run(1, { btn: BTN_GUARD, look: undefined }); return Math.cos(d.a.yaw); };
  it('기본값에서는 보던 쪽을 그대로 본다', () => { expect(turn()).toBeCloseTo(-1); });
  it('켜면 사람만 가까운 상대 쪽으로 돌아선다', () => { tuneRules({ guardFace: 2.6 }); expect(turn()).toBeCloseTo(1); expect(turn(true)).toBeCloseTo(-1); });
});

describe('파이터의 공중 공격', () => {
  const AIR = { air: { fighter: { light: 'airElbow', heavy: 'jumpKick' } } } as const;
  const leap = (btn: number, away = 1.8) => { const d = duel(); d.v.pos.z = away; d.run(1, { btn: BTN_JUMP }); d.run(11); d.run(1, { btn }); return d; };
  const until = (d: ReturnType<typeof duel>, ok: () => boolean, input: Partial<Input> = {}) => { for (let i = 0; i < 60 && !ok(); i++) d.run(1, input); return ok(); };

  it('기본값에서는 공통 공중 약공과 급강하 킥이고, 급강하 킥은 넘어뜨린다', () => {
    expect(leap(BTN_ATTACK).a.move).toBe('airAttack');
    const d = leap(BTN_HEAVY);
    expect(d.a.move).toBe('divekick');
    expect(until(d, () => d.v.hp < d.v.maxHp)).toBe(true);
    expect(d.v.state).toBe('launched');
  });
  it('켜면 강공은 공중에 멈췄다가 대각선 아래로 꽂히고, 맞은 상대는 넘어지지 않고 길게 굳는다', () => {
    tuneRules(AIR);
    const d = leap(BTN_HEAVY), y = d.a.pos.y;
    expect(d.a.move).toBe('jumpKick');
    d.run(1);
    expect(d.a.pos.y).toBeCloseTo(y, 1);
    expect(until(d, () => d.v.hp < d.v.maxHp)).toBe(true);
    expect(d.v.state).toBe('hitstun');
    expect(d.v.hitstunLeft).toBeGreaterThan(36);
    expect(d.a.vel.y).toBeGreaterThan(0);
  });
  it('맞힌 뒤 공중에서 한 번 더 치고, 내려서서 약공까지 이어진다', () => {
    tuneRules(AIR);
    const d = leap(BTN_HEAVY);
    until(d, () => d.v.hp < d.v.maxHp);
    const first = d.v.hp;
    until(d, () => d.a.vel.y < 0.5);
    d.run(1, { btn: BTN_ATTACK });
    expect(d.a.move).toBe('airElbow');
    expect(until(d, () => d.v.hp < first)).toBe(true);
    const second = d.v.hp;
    until(d, () => d.a.grounded && d.a.state === 'idle');
    d.run(1, { btn: BTN_ATTACK });
    let freed = false;
    expect(until(d, () => { freed ||= d.v.state !== 'hitstun'; return d.v.hp < second; })).toBe(true);
    expect(freed).toBe(false);
  });
  it('한 번 뛰어 두 번까지만 친다', () => {
    tuneRules(AIR);
    const d = leap(BTN_ATTACK, 9);
    d.a.pos.y = 6;
    until(d, () => d.a.state === 'fall');
    d.run(1, { btn: BTN_ATTACK });
    expect(d.a.state).toBe('jumpAttack');
    until(d, () => d.a.state === 'fall');
    d.run(1, { btn: BTN_ATTACK });
    expect(d.a.state).toBe('fall');
  });
  it('날아차기만 되풀이하면 상대가 사이에 풀려난다', () => {
    tuneRules(AIR);
    const d = duel();
    let prev = 0, hits = 0, hp = d.v.hp, free = 0;
    for (let t = 0; t < 130; t++) {
      const ready = d.a.grounded ? BTN_JUMP : d.a.pos.y > 0.45 ? BTN_HEAVY : 0;
      const btn = prev & ready ? 0 : ready;
      prev = btn;
      d.run(1, { btn });
      if (d.v.hp < hp) { hits++; hp = d.v.hp; }
      if (hits > 0 && d.v.state !== 'hitstun') free++;
    }
    expect(hits).toBeGreaterThan(3);
    expect(free).toBeGreaterThan(5);
  });
  it('다른 직업은 켜도 공통 공중 공격을 쓴다', () => {
    tuneRules(AIR);
    const d = duel();
    d.a.style = 'heavy';
    d.run(1, { btn: BTN_JUMP });
    d.run(11);
    d.run(1, { btn: BTN_HEAVY });
    expect(d.a.move).toBe('divekick');
  });
});
