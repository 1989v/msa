// 시선을 따로 보내는 입력(1인칭): 보는 쪽이 정면이고, 걷는 쪽과는 따로 논다.
// 같은 장면을 시선이 있는 입력과 없는 입력으로 돌려 차이를 본다 — 규칙이 무동작이면 두 결과가 같아져 실패한다.
import { describe, it, expect } from 'vitest';
import { World } from '../src/world.ts';
import * as C from '../src/constants.ts';
import { BTN_ATTACK, BTN_JUMP, BTN_SPECIAL, sanitizeInput, type Input } from '../src/input.ts';
import type { StyleId } from '../src/styles.ts';

const inp = (mx = 0, mz = 0, btn = 0, look?: number): Input => (look === undefined ? { seq: 0, mx, mz, btn } : { seq: 0, mx, mz, btn, look });

function world(styleA: StyleId = 'fighter') {
  const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 7, items: false });
  const a = w.addPlayer(0, 'A', 0, 'none', false, styleA);
  const b = w.addPlayer(1, 'B', 1, 'none', false);
  for (let i = 0; i < C.COUNTDOWN_TICKS; i++) w.step([]);
  return { w, a, b };
}

function place(w: World, id: number, x: number, z: number, yaw = 0) {
  const p = w.players[id]!;
  p.pos.x = x; p.pos.z = z; p.pos.y = 0; p.yaw = yaw; p.vel.x = p.vel.y = p.vel.z = 0; p.grounded = true;
}

function run(w: World, a: (tick: number) => Input, b: (tick: number) => Input, n: number) {
  const ev = [];
  for (let i = 0; i < n; i++) ev.push(...w.step([a(i), b(i)]));
  return ev;
}

const still = () => inp();

describe('시선 입력', () => {
  it('보는 쪽을 본 채 뒤로 걷는다', () => {
    const look = world(), plain = world();
    for (const s of [look, plain]) { place(s.w, 0, 0, 0, 0); place(s.w, 1, 12, 12); }
    run(look.w, () => inp(0, -1, 0, 0), still, 20);
    run(plain.w, () => inp(0, -1), still, 20);
    expect(look.a.pos.z).toBeLessThan(-0.8);
    expect(look.a.yaw).toBeCloseTo(0, 5);
    expect(Math.abs(plain.a.yaw)).toBeCloseTo(Math.PI, 5); // 시선이 없으면 걷는 쪽으로 돌아선다
  });

  it('옆으로 걸으며 때려도 주먹은 보는 쪽으로 나간다', () => {
    const hits = (withLook: boolean) => {
      const { w } = world();
      place(w, 0, 0, 0, 0); place(w, 1, 0, 1.2, Math.PI);
      const ev = run(w, (i) => inp(1, 0, i < 2 ? BTN_ATTACK : 0, withLook ? 0 : undefined), still, 14);
      return ev.filter((e) => e.t === 'hit' && e.v === 1).length;
    };
    expect(hits(true)).toBe(1);
    expect(hits(false)).toBe(0); // 시선이 없으면 옆으로 돌아서서 헛친다
  });

  it('공격할 때 가까운 상대 쪽으로 돌려 주지 않는다', () => {
    const yawAfter = (withLook: boolean) => {
      const { w, a } = world();
      const off = (25 * Math.PI) / 180;
      place(w, 0, 0, 0, 0); place(w, 1, Math.sin(off) * 1.5, Math.cos(off) * 1.5, Math.PI);
      run(w, (i) => inp(0, 0, i < 2 ? BTN_ATTACK : 0, withLook ? 0 : undefined), still, 3);
      return a.yaw;
    };
    expect(yawAfter(true)).toBeCloseTo(0, 5);
    expect(yawAfter(false)).toBeCloseTo((25 * Math.PI) / 180, 2);
  });

  it('맞아도 보는 쪽이 돌아가지 않는다', () => {
    const victimYaw = (withLook: boolean) => {
      const { w, b } = world();
      place(w, 0, 0, 0, 0); place(w, 1, 0, 1.2, Math.PI / 2);
      const ev = run(w, (i) => inp(0, 0, i < 2 ? BTN_ATTACK : 0), () => inp(0, 0, 0, withLook ? Math.PI / 2 : undefined), 12);
      expect(ev.some((e) => e.t === 'hit' && e.v === 1)).toBe(true);
      return b.yaw;
    };
    expect(victimYaw(true)).toBeCloseTo(Math.PI / 2, 5);
    expect(Math.abs(victimYaw(false))).toBeCloseTo(Math.PI, 2); // 시선이 없으면 때린 쪽으로 돌아선다
  });

  it('공중 대시는 걷는 쪽으로 나가고 보는 쪽은 그대로다', () => {
    const { w, a } = world('speedster');
    place(w, 0, 0, 0, 0); place(w, 1, 12, 12);
    // 뛰어오른 뒤 왼쪽(+x)으로 대시
    run(w, (i) => inp(0, 0, i === 0 ? BTN_JUMP : 0, 0), still, 6);
    expect(a.grounded).toBe(false);
    run(w, (i) => inp(1, 0, i === 0 ? BTN_SPECIAL : 0, 0), still, 1);
    expect(a.vel.x).toBeGreaterThan(8);
    expect(Math.abs(a.vel.z)).toBeLessThan(1);
    expect(a.yaw).toBeCloseTo(0, 5);
  });

  it('입력 검증은 시선 각을 -π~π 로 접고, 숫자가 아니면 버린다', () => {
    expect(sanitizeInput({ seq: 1, mx: 0, mz: 0, btn: 0, look: Math.PI * 2.5 })!.look).toBeCloseTo(Math.PI / 2, 5);
    expect(sanitizeInput({ seq: 1, mx: 0, mz: 0, btn: 0, look: 'x' })).toEqual({ seq: 1, mx: 0, mz: 0, btn: 0 });
    expect('look' in sanitizeInput({ seq: 1, mx: 0, mz: 0, btn: 0 })!).toBe(false);
  });
});
