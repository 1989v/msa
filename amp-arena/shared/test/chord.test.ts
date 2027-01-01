// 두 키를 같이 눌러 막는 조작 (RULES.chordTicks): 먼저 닿은 키의 공격이 이미 시작됐어도 곧바로 거두고 막는다.
import { afterEach, describe, expect, it } from 'vitest';
import * as C from '../src/constants.ts';
import { BTN_ATTACK, BTN_GUARD, BTN_HEAVY, BTN_JUMP, BTN_SPECIAL, type Input } from '../src/input.ts';
import { MOVES } from '../src/moves.ts';
import { RULES, tuneRules } from '../src/rules.ts';
import { World } from '../src/world.ts';

const base = { ...RULES };
afterEach(() => tuneRules(base));
const inp = (btn = 0): Input => ({ seq: 0, mx: 0, mz: 0, btn });
function setup(gap = 8) {
  const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 4 });
  const a = w.addPlayer(0, 'A', 0, 'none', false), b = w.addPlayer(1, 'B', 1, 'none', false);
  for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
  w.items = [];
  a.pos.x = a.pos.z = 0; a.yaw = 0; b.pos.x = 0; b.pos.z = gap; a.vel.x = a.vel.z = b.vel.x = b.vel.z = 0;
  return { w, a, b };
}
const run = (w: World, btn: number, ticks: number) => { for (let i = 0; i < ticks; i++) w.step([inp(btn), inp()]); };

describe('방금 시작한 공격 거두기', () => {
  it('강공이 나간 지 4틱 뒤에 가드를 올리면 공격을 거두고 막는다', () => {
    tuneRules({ chordTicks: 7 });
    const { w, a, b } = setup(1.2);
    w.step([inp(BTN_HEAVY), inp()]);
    expect(a.state).toBe('attack');
    run(w, 0, 3);
    w.step([inp(BTN_GUARD), inp()]);
    expect(a.state).toBe('guard');
    run(w, BTN_GUARD, 30);
    expect(b.hp).toBe(b.maxHp);
  });

  it('점프와 기술로도 바로 넘어간다', () => {
    tuneRules({ chordTicks: 7 });
    for (const [btn, state] of [[BTN_JUMP, 'jump'], [BTN_SPECIAL, 'special']] as const) {
      const { w, a } = setup();
      w.step([inp(BTN_ATTACK), inp()]);
      w.step([inp(btn), inp()]);
      expect(a.state).toBe(state);
    }
  });

  it('쓰지 못하는 기술로는 거두지 않는다', () => {
    tuneRules({ chordTicks: 7 });
    const { w, a } = setup();
    a.cooldown = 100;
    w.step([inp(BTN_ATTACK), inp()]);
    w.step([inp(BTN_SPECIAL), inp()]);
    expect(a.state).toBe('attack');
  });

  it('시간이 지났거나 이미 맞힌 공격은 거두지 못한다', () => {
    tuneRules({ chordTicks: 7 });
    const late = setup();
    late.w.step([inp(BTN_HEAVY), inp()]);
    run(late.w, 0, 7);
    late.w.step([inp(BTN_GUARD), inp()]);
    expect(late.a.state).toBe('attack');
    const hit = setup(1.2);
    hit.w.step([inp(BTN_ATTACK), inp()]);
    run(hit.w, 0, MOVES.jab.startup);
    expect(hit.a.hitMask).not.toBe(0);
    tuneRules({ chordTicks: 20 });
    hit.w.step([inp(BTN_GUARD), inp()]);
    expect(hit.a.state).toBe('attack');
  });

  it('기본 규칙에서는 시작한 공격이 끝까지 나간다', () => {
    const { w, a } = setup();
    w.step([inp(BTN_HEAVY), inp()]);
    w.step([inp(BTN_GUARD), inp()]);
    expect(a.state).toBe('attack');
  });
});
