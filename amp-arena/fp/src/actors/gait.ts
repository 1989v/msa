// 걸음. 시간이 아니라 실제로 움직인 거리로 돌린다 — 그래야 디딘 발이 바닥에 붙어 있다.
// 빠르기에 따라 걷기·조깅·전력질주를 섞고, 방향을 틀면 몸을 안쪽으로 기울인다.
// 보는 쪽과 가는 쪽이 다르면 다리만 가는 쪽으로 돌리고, 뒤로 갈 때는 걸음을 거꾸로 돌린다.
import * as THREE from 'three/webgpu';
import type { Side } from './pose.ts';
import { GAITS } from './gaits.ts';
import type { Gait, GaitFrame } from './gaits.ts';

/**
 * 보폭에 곱하는 값. 원본은 한 걸음이 2.7m 인 큰 걸음이라 발이 드물게 닿는다.
 * 줄이면 같은 빠르기에서 발을 더 자주 놀려 빨라 보인다.
 */
const STRIDE = 0.7;
/** 몸이 위아래로 출렁이는 정도와 발을 드는 높이에 곱하는 값. */
const BOUNCE = 0.55, RISE = 0.9;
/** 걷기·조깅·전력질주가 제 모습으로 나오는 빠르기(m/s). 그 사이는 섞는다. */
const PACE = { walk: 1, jog: 5.3, sprint: 7 };
/** 방향을 틀 때 기우는 정도(rad ÷ (rad/s × m/s))와 한계(rad). */
const BANK = 0.011, BANK_MAX = 0.3;

export interface Step {
  pelvis: THREE.Vector3;
  spine: THREE.Vector3;
  hips: number;
  chest: number;
  /** [발목 자리(m), 무릎이 나가는 쪽, 발끝 방향]. 인물 기준: x 왼쪽, y 위, z 앞. */
  legs: Record<Side, [THREE.Vector3, THREE.Vector3, THREE.Vector3]>;
  /** [목에서 본 손목 자리 ÷ 팔 길이, 팔꿈치가 나가는 쪽]. */
  arms: Record<Side, [THREE.Vector3, THREE.Vector3]>;
}
const v = () => new THREE.Vector3();
const blank = (): Step => ({ pelvis: v(), spine: v(), hips: 0, chest: 0, legs: { l: [v(), v(), v()], r: [v(), v(), v()] }, arms: { l: [v(), v()], r: [v(), v()] } });

export class Walk {
  /** 지금 빠르기(m/s). 움직인 거리에서 잰다. */
  speed = 0;
  /** 몸을 옆으로 기울이는 각(rad). + 가 왼쪽. */
  bank = 0;
  /** 다리가 향하는 쪽이 몸이 보는 쪽에서 돌아간 각(rad). + 가 왼쪽. */
  course = 0;
  /** 뒤로 걷는 중인가. */
  backward = false;
  readonly step = blank();
  /** 한 바퀴에서 지금 어디인가 0~1. 0 은 왼발이 닿는 순간, 0.5 는 오른발이 닿는 순간이다. */
  private phase = 0;
  private readonly last = new THREE.Vector3();
  private lastYaw = 0;
  private known = false;
  private dx = 0;
  private dz = 0;
  private readonly leg: number;

  constructor(leg: number) { this.leg = leg; }

  /** 이번 프레임에 옮겨 간 만큼 걸음을 진행하고 step 을 채운다. */
  advance(dt: number, at: THREE.Vector3, yaw: number): void {
    let moved = this.known ? Math.hypot(at.x - this.last.x, at.z - this.last.z) : 0;
    this.dx = at.x - this.last.x; this.dz = at.z - this.last.z;
    if (moved > 1.5) moved = 0; // 자리를 옮긴 것(되살아남)은 걸음이 아니다
    const turned = this.known ? Math.atan2(Math.sin(yaw - this.lastYaw), Math.cos(yaw - this.lastYaw)) : 0;
    this.last.copy(at); this.lastYaw = yaw; this.known = true;
    if (dt <= 0) return;
    this.speed += (moved / dt - this.speed) * (1 - Math.exp(-14 * dt));
    // 가는 쪽이 보는 쪽에서 돌아간 각. 옆을 넘어서면 뒷걸음으로 친다
    const dx = this.dx, dz = this.dz;
    let course = 0;
    if (this.speed > 0.6 && moved > 1e-4) {
      course = Math.atan2(dx * Math.cos(yaw) - dz * Math.sin(yaw), dx * Math.sin(yaw) + dz * Math.cos(yaw));
      this.backward = Math.abs(course) > (this.backward ? 1.6 : 1.95);
      if (this.backward) course -= Math.sign(course) * Math.PI;
    } else this.backward = false;
    this.course += (course - this.course) * (1 - Math.exp(-12 * dt));
    const bank = THREE.MathUtils.clamp((turned / dt) * this.speed * BANK, -BANK_MAX, BANK_MAX);
    this.bank += (bank - this.bank) * (1 - Math.exp(-9 * dt));

    const { walk, jog, sprint } = PACE, s = this.speed;
    const mix: [Gait, number][] = s < jog
      ? [[GAITS.walk, 1 - ramp(walk, jog, s)], [GAITS.jog, ramp(walk, jog, s)]]
      : [[GAITS.jog, 1 - ramp(jog, sprint, s)], [GAITS.sprint, ramp(jog, sprint, s)]];
    // 보폭은 조깅부터 줄인다. 걷기는 원래 걸음이 짧다
    const strideOf = (g: Gait) => (g === GAITS.walk ? 1 : STRIDE);
    const travel = mix.reduce((sum, [g, w]) => sum + g.travel * strideOf(g) * w, 0) * this.leg;
    this.phase = (((this.phase + (this.backward ? -moved : moved) / travel) % 1) + 1) % 1;

    const out = this.step;
    out.pelvis.set(0, 0, 0); out.spine.set(0, 0, 0); out.hips = out.chest = 0;
    for (const side of ['l', 'r'] as Side[]) { for (const x of out.legs[side]) x.set(0, 0, 0); for (const x of out.arms[side]) x.set(0, 0, 0); }
    for (const [gait, w] of mix) {
      const n = gait.frames.length, x = this.phase * n, i = Math.floor(x) % n;
      this.add(gait.frames[i]!, w * (1 - (x - Math.floor(x))), strideOf(gait));
      this.add(gait.frames[(i + 1) % n]!, w * (x - Math.floor(x)), strideOf(gait));
    }
    for (const side of ['l', 'r'] as Side[]) {
      out.legs[side][0].multiplyScalar(this.leg);
      out.legs[side][1].normalize(); out.legs[side][2].normalize(); out.arms[side][1].normalize();
    }
    out.pelvis.multiplyScalar(this.leg); out.spine.normalize();
  }

  private add(f: GaitFrame, w: number, stride: number): void {
    if (w <= 0) return;
    const out = this.step;
    const plus = (to: THREE.Vector3, [x, y, z]: readonly [number, number, number], sy = 1, sz = 1) => to.set(to.x + x * w, to.y + y * w * sy, to.z + z * w * sz);
    plus(out.pelvis, f.pelvis, stride < 1 ? BOUNCE : 1);
    plus(out.spine, f.spine);
    out.hips += f.hips * w; out.chest += f.chest * w;
    for (const side of ['l', 'r'] as Side[]) {
      plus(out.legs[side][0], f.legs[side][0], RISE, stride); plus(out.legs[side][1], f.legs[side][1]); plus(out.legs[side][2], f.legs[side][2]);
      plus(out.arms[side][0], f.arms[side][0]); plus(out.arms[side][1], f.arms[side][1]);
    }
  }
}

const ramp = (a: number, b: number, x: number) => THREE.MathUtils.clamp((x - a) / (b - a), 0, 1);
