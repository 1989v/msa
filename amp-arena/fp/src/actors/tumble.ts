// 맞고 날아가 눕고, 다시 일어나거나 구르는 온몸 동작. 표(reacts.ts)의 칸을 이어 지금 시각의 자세를 만든다.
import * as THREE from 'three/webgpu';
import { ROLL_TICKS, RULES } from '@amp/shared';
import type { PState } from '@amp/shared';
import type { Side } from './pose.ts';
import { REACTS } from './reacts.ts';
import type { ReactFrame } from './reacts.ts';

/** 이 상태에서는 온몸을 표의 동작으로 움직인다. */
export const TUMBLING: ReadonlySet<PState> = new Set<PState>(['launched', 'thrown', 'down', 'dead', 'getup', 'roll']);
/** 맞고 떠서 등이 바닥 쪽을 볼 때까지(틱). */
const FLY_TICKS = 20;
/** 누운 동안 몸이 낮아지는 높이(m). 떠 있을 때는 이만큼만 낮추고, 바닥에 닿으면 표의 높이로 눕는다. */
const SINK = 0.45;
/** 구르기는 누운 데서 시작하므로, 뛰어드는 앞부분은 건너뛴다. */
const ROLL_FROM = 0.3;
/** 누워 있다가 팔꿈치를 짚고 상체를 드는 데까지가 일어나는 동작의 앞 이만큼이다. */
const PROP = 0.22, PROP_TICKS = 12;

const v = () => new THREE.Vector3();
export class Tumble {
  /** 골반이 선 자세에서 옮겨 간 거리 ÷ 다리 길이. 높이에는 sink(m)를 따로 더한다. */
  readonly pelvis = v();
  readonly spine = v();
  /** 골반이 앞으로 기운 각(도). */
  tilt = 0;
  sink = 0;
  readonly legs: Record<Side, [THREE.Vector3, THREE.Vector3, THREE.Vector3]> = { l: [v(), v(), v()], r: [v(), v(), v()] };
  readonly arms: Record<Side, [THREE.Vector3, THREE.Vector3]> = { l: [v(), v()], r: [v(), v()] };

  /** 지금 상태의 자세를 채운다. t 는 그 상태에서 지난 틱, stood 는 서 있다가 바로 쓰러졌는가. */
  pose(state: PState, t: number, stood: boolean): void {
    this.sink = 0;
    if (state === 'launched' || state === 'thrown' || (state === 'dead' && stood && t < FLY_TICKS)) {
      const x = Math.min(1, t / FLY_TICKS);
      this.read(REACTS.fly, x);
      this.sink = -(state === 'dead' ? 0.92 : SINK) * THREE.MathUtils.smoothstep(x, 0.2, 1);
    } else if (state === 'roll') {
      this.read(REACTS.roll, ROLL_FROM + (1 - ROLL_FROM) * Math.min(1, t / ROLL_TICKS));
    } else if (state === 'getup') {
      const x = Math.min(1, t / RULES.getupTicks);
      this.read(REACTS.rise, PROP + (1 - PROP) * x);
    } else {
      const left = RULES.downTicks - t;
      this.read(REACTS.rise, state === 'down' ? PROP * THREE.MathUtils.clamp(1 - left / PROP_TICKS, 0, 1) : 0);
    }
  }

  private read(frames: readonly ReactFrame[], x: number): void {
    const at = x * (frames.length - 1), i = Math.min(Math.floor(at), frames.length - 2), k = at - i, a = frames[i]!, b = frames[i + 1]!;
    const mix = (out: THREE.Vector3, p: readonly [number, number, number], q: readonly [number, number, number]) => out.set(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k);
    mix(this.pelvis, a.pelvis, b.pelvis);
    mix(this.spine, a.spine, b.spine).normalize();
    this.tilt = a.tilt + (b.tilt - a.tilt) * k;
    for (const side of ['l', 'r'] as Side[]) {
      for (let j = 0; j < 3; j++) mix(this.legs[side][j]!, a.legs[side][j]!, b.legs[side][j]!);
      for (let j = 0; j < 2; j++) mix(this.arms[side][j]!, a.arms[side][j]!, b.arms[side][j]!);
    }
  }
}
