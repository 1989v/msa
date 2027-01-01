// 타격·폭발·기술을 알리는 효과. 피나 상처는 그리지 않는다 — 번쩍임, 불똥, 먼지, 연기, 불, 충격 고리만 쓴다.
// 여기에는 낱낱의 효과만 있고, 어느 악세서리가 무엇을 쓰는지는 accfx.ts 가 정한다.
import * as THREE from 'three/webgpu';
import { BODY_LAYER } from '../render/pipeline.ts';
import type { FxLayer } from '../render/fxlayer.ts';
import { Particles } from './particles.ts';
import type { Glow } from './particles.ts';
import type { Tile } from './fxtiles.ts';
import { Trails } from './trails.ts';

/** 닿은 자리의 모양. 무엇으로 쳤는지가 여기서 갈린다. */
export type HitStyle = 'fist' | 'blunt' | 'crush' | 'slash' | 'claw' | 'pierce' | 'metal' | 'fire' | 'bullet';
/** 악세서리가 띠는 기운. 센 공격이 닿은 자리와 필살기에 드러난다. */
export type Element = 'fire' | 'ice' | 'thunder' | 'wind' | 'earth' | 'shadow' | 'force';
/** 닿은 자리를 그릴 때 아는 것. right·up 은 화면의 오른쪽·위, size 는 크기 배율이다(코앞에서 터지는 것을 그대로 그리면 화면을 덮는다). */
export interface HitView { dir: THREE.Vector3; right: THREE.Vector3; up: THREE.Vector3; size: number }

const SMOKES: Tile[] = ['smoke1', 'smoke2', 'smoke3'], FLAMES: Tile[] = ['flame1', 'flame2', 'flame3'];
const pick = <T>(list: readonly T[]): T => list[Math.floor(Math.random() * list.length)]!;
const rand = (from: number, to: number): number => from + Math.random() * (to - from);
const V = THREE.Vector3;
const around = (flat = 0.5): THREE.Vector3 => new V(Math.random() - 0.5, (Math.random() - 0.5) * flat * 2, Math.random() - 0.5).normalize();
const times = (c: Glow, k: number): Glow => [c[0] * k, c[1] * k, c[2] * k];

/** 콘크리트 먼지, 화약 연기, 불이 식은 연기. */
const DUST: Glow = [0.62, 0.56, 0.49], SMOKE: Glow = [0.34, 0.32, 0.31], SOOT: Glow = [0.07, 0.065, 0.06];
const HOT: Glow = [6.5, 3.1, 0.8], COOL: Glow = [2.6, 0.6, 0.1], WHITE: Glow = [2.6, 2.5, 2.3];
const LIGHTS = 2;
const UP = new THREE.Vector3(0, 1, 0);

export class Fx {
  /** 효과가 내는 빛. 벽과 사람을 실제로 비춘다. */
  readonly group = new THREE.Group();
  readonly trails: Trails;
  private readonly bits: Particles;
  private readonly lamps: { light: THREE.PointLight; age: number; life: number; power: number }[] = [];

  constructor(layer: FxLayer) {
    this.trails = new Trails(layer);
    this.bits = new Particles(layer);
    for (let i = 0; i < LIGHTS; i++) {
      // 개수는 처음부터 정해 둔다. 판 도중에 빛이 늘면 모든 재질의 셰이더를 다시 만든다
      const light = new THREE.PointLight(0xffffff, 0, 9, 1.8);
      light.layers.enable(BODY_LAYER);
      this.group.add(light);
      this.lamps.push({ light, age: 1, life: 1, power: 0 });
    }
  }

  get count(): number { return this.bits.count; }

  clear(): void { this.bits.clear(); this.trails.clear(); for (const lamp of this.lamps) { lamp.age = lamp.life; lamp.light.intensity = 0; } }

  /** 잠깐 둘레를 비춘다. */
  light(at: THREE.Vector3, color: Glow, power: number, life: number): void {
    const lamp = this.lamps.reduce((a, b) => (a.power * (1 - a.age / a.life) <= b.power * (1 - b.age / b.life) ? a : b));
    lamp.light.position.copy(at); lamp.age = 0; lamp.life = life; lamp.power = power;
    const top = Math.max(...color);
    lamp.light.color.setRGB(color[0] / top, color[1] / top, color[2] / top);
  }

  // ── 낱낱의 것 ──

  /** 튀는 불똥. dir 쪽으로 더 많이 튄다. */
  sparks(at: THREE.Vector3, count: number, speed: number, color: Glow, size = 1, dir?: THREE.Vector3): void {
    for (let i = 0; i < count; i++) {
      const vel = around(0.8);
      if (dir) vel.addScaledVector(dir, 0.9).normalize();
      vel.multiplyScalar(speed * rand(0.35, 1.15) * (0.55 + size * 0.45));
      const length = rand(0.14, 0.34) * size;
      this.bits.spawn({ tile: 'streak', at, life: rand(0.16, 0.42), from: length, to: length * 0.3, color, toColor: times(color, 0.28), tall: 0.11, vel, drag: 2.6, fall: 11, lay: 'fly', soft: 0.02 });
    }
  }

  /** 천천히 떠오르는 불티. */
  embers(at: THREE.Vector3, count: number, spread: number, size = 1): void {
    for (let i = 0; i < count; i++) {
      this.bits.spawn({ tile: 'ember', at: at.clone().addScaledVector(around(), spread * Math.random()), life: rand(0.5, 1.2), from: rand(0.02, 0.05) * size, to: 0.01, color: HOT, toColor: COOL, vel: around().multiplyScalar(rand(0.4, 1.8)).setY(rand(0.6, 2.4)), drag: 1.5, fall: -0.4, soft: 0.02 });
    }
  }

  smoke(at: THREE.Vector3, count: number, size: number, o: { color?: Glow; alpha?: number; life?: number; vel?: THREE.Vector3; spread?: number; lift?: number } = {}): void {
    for (let i = 0; i < count; i++) {
      const vel = around().multiplyScalar((o.spread ?? 1) * rand(0.3, 1));
      if (o.vel) vel.add(o.vel);
      this.bits.spawn({ tile: pick(SMOKES), at, life: (o.life ?? 0.9) * rand(0.7, 1.25), from: size * 0.35, to: size * rand(0.9, 1.3), color: o.color ?? SMOKE, alpha: o.alpha ?? 0.5, cover: 1, turn: rand(0, 6.28), spin: rand(-0.9, 0.9), vel, drag: 2.8, fall: -(o.lift ?? 0.7), soft: 0.35, rise: 0.08 });
    }
  }

  /** 불덩이: 타오르다 검은 연기로 식는다. */
  fireball(at: THREE.Vector3, size: number, count = 9): void {
    for (let i = 0; i < count; i++) {
      const vel = around().multiplyScalar(size * rand(0.8, 2.6));
      this.bits.spawn({ tile: pick(SMOKES), at, life: rand(0.22, 0.42), from: size * 0.35, to: size * rand(0.8, 1.2), color: [4.6, 1.9, 0.42], toColor: [1.1, 0.16, 0.02], alpha: 0.9, cover: 0.7, turn: rand(0, 6.28), spin: rand(-2, 2), vel, drag: 4, fall: -2, soft: 0.25 });
    }
    for (let i = 0; i < count * 0.7; i++) this.bits.spawn({ tile: pick(SMOKES), at, wait: rand(0.1, 0.22), life: rand(0.8, 1.5), from: size * 0.5, to: size * rand(1.1, 1.7), color: [0.16, 0.14, 0.13], toColor: SMOKE, alpha: 0.5, cover: 1, turn: rand(0, 6.28), spin: rand(-0.6, 0.6), vel: around().multiplyScalar(size * 1.1), drag: 2, fall: -1.2, soft: 0.4, rise: 0.2 });
  }

  /** 얇은 고리 하나. 카메라를 본다. */
  ring(at: THREE.Vector3, from: number, to: number, life: number, color: Glow, alpha = 0.9): void {
    this.bits.spawn({ tile: 'ring', at, life, from, to, color, alpha, soft: 0.1 });
  }

  /** 가로로 누운 고리. 몸 둘레로 퍼진다. */
  halo(at: THREE.Vector3, from: number, to: number, life: number, color: Glow, alpha = 0.9): void {
    this.bits.spawn({ tile: 'shock', at, life, from, to, color, alpha, lay: 'flat', soft: 0.08, turn: rand(0, 6.28) });
  }

  /** 날이나 무기 끝이 번뜩인다. 센 공격이 나온다는 신호다. */
  glint(at: THREE.Vector3, color: Glow, size: number): void {
    this.bits.spawn({ tile: 'star', at, life: 0.2, from: size * 0.3, to: size, color: times(color, 2.4), turn: 0.3, spin: 2, soft: 0.02 });
  }

  // ── 타격 ──

  /** 닿은 자리. strength 0~1: 약공 0.4, 강타 1. */
  impact(style: HitStyle, at: THREE.Vector3, strength: number, color: Glow, view: HitView): void {
    const { dir, right, up, size } = view, s = size * (0.7 + strength * 0.6), a = rand(0, 6.28);
    const across = (turn: number) => new V().addScaledVector(right, Math.cos(turn)).addScaledVector(up, Math.sin(turn));
    // 어느 무기든 닿은 순간은 하얗게 번쩍인다
    this.bits.spawn({ tile: 'soft', at, life: 0.09, from: 0.35 * s, to: 0.7 * s, color: WHITE, alpha: 0.5 });
    const cut = (turn: number, length: number, tall: number, wait = 0) => this.bits.spawn({ tile: 'slash', at, wait, life: 0.17 + strength * 0.07, from: length * 0.55 * s, to: length * s, color: times(color, 1.7), toColor: color, tall, lay: 'along', axis: across(turn), soft: 0.03 });
    switch (style) {
      case 'slash':
        cut(a, 2, 0.34);
        cut(a + rand(0.5, 0.9), 1.25, 0.26, 0.03);
        this.sparks(at, 8 + Math.round(strength * 12), 6.5, [6, 4.6, 2.6], size, across(a));
        break;
      case 'claw': {
        const turn = -0.75 + rand(-0.2, 0.2) * 2;
        this.bits.spawn({ tile: 'claws', at, life: 0.24 + strength * 0.08, from: 0.75 * s, to: 1.2 * s, color: times(color, 1.7), toColor: color, tall: 0.8, lay: 'along', axis: across(turn), soft: 0.03 });
        this.sparks(at, 6 + Math.round(strength * 8), 5.5, [5.5, 5, 3.6], size, across(turn));
        break;
      }
      case 'pierce':
        // 찌른 쪽으로 꿰뚫고 나가는 줄기
        this.bits.spawn({ tile: 'streak', at: at.clone().addScaledVector(dir, 0.35 * size), life: 0.16, from: 1.1 * s, to: 2.3 * s, color: times(color, 2), toColor: color, tall: 0.16, lay: 'along', axis: dir, soft: 0.02 });
        this.bits.spawn({ tile: 'burst', at, life: 0.13, from: 0.4 * s, to: 0.95 * s, color: times(color, 1.6), toColor: color, turn: a });
        this.sparks(at, 8 + Math.round(strength * 8), 7, times(color, 2.6), size, dir);
        break;
      case 'crush':
        this.bits.spawn({ tile: 'burst', at, life: 0.18, from: 0.8 * s, to: 1.7 * s, color: times(color, 1.7), toColor: color, turn: a });
        this.ring(at, 0.3 * s, 1.7 * s, 0.2, color, 0.55);
        this.sparks(at, 8 + Math.round(strength * 10), 7, HOT, size, dir);
        this.smoke(at, 5, 0.8 * s, { color: DUST, alpha: 0.42, life: 0.55, spread: 2.4, vel: dir.clone().multiplyScalar(1.4) });
        break;
      case 'metal':
        // 쇠사슬이 훑고 지나가며 튀는 불똥
        this.sparks(at, 16 + Math.round(strength * 16), 8, HOT, size);
        this.bits.spawn({ tile: 'star', at, life: 0.1, from: 0.4 * s, to: 0.8 * s, color: HOT, turn: a });
        cut(a, 1.3, 0.24);
        break;
      case 'fire':
        this.fireball(at, 0.34 * s + 0.12, 5 + Math.round(strength * 4));
        this.ring(at, 0.25 * s, 1.2 * s, 0.18, [3, 1.1, 0.25], 0.5);
        this.sparks(at, 8 + Math.round(strength * 10), 6.5, HOT, size);
        this.embers(at, 6, 0.3, size);
        this.light(at, HOT, 12 + strength * 26, 0.22);
        break;
      case 'bullet':
        this.bits.spawn({ tile: 'star', at, life: 0.08, from: 0.25 * s, to: 0.5 * s, color: times(color, 3), turn: a });
        this.sparks(at, 9, 6.5, HOT, size * 0.8, dir);
        this.smoke(at, 2, 0.35 * size, { alpha: 0.35, life: 0.4, spread: 0.8 });
        break;
      case 'blunt':
        this.bits.spawn({ tile: 'burst', at, life: 0.15, from: 0.55 * s, to: 1.2 * s, color: times(color, 1.6), toColor: color, turn: a });
        this.ring(at, 0.2 * s, (0.8 + strength * 0.5) * s, 0.16, color, 0.45);
        this.sparks(at, 7 + Math.round(strength * 8), 5.5, times(color, 2.4), size);
        break;
      default:
        this.bits.spawn({ tile: 'burst', at, life: 0.11 + strength * 0.05, from: 0.45 * s, to: 1 * s, color: times(color, 1.6), toColor: color, turn: a });
        this.sparks(at, 5 + Math.round(strength * 7), 4.8, times(color, 2.4), size);
        if (strength > 0.55) this.ring(at, 0.2 * s, 1 * s, 0.15, color, 0.45);
    }
    if (style !== 'fire' && style !== 'crush') this.smoke(at, 1 + Math.round(strength * 2), 0.45 * s, { color: DUST, alpha: 0.28, life: 0.4, spread: 1.4 });
  }

  /** 막았을 때: 막은 물건에서 불똥이 튀고 얇은 고리가 퍼진다. */
  block(at: THREE.Vector3, color: Glow, size = 1): void {
    this.ring(at, 0.2 * size, 1.05 * size, 0.18, times(color, 1.8), 0.85);
    this.bits.spawn({ tile: 'soft', at, life: 0.08, from: 0.3 * size, to: 0.6 * size, color: times(color, 2), alpha: 0.6 });
    this.sparks(at, 9, 5, [6, 5, 3.4], size);
  }

  // ── 바닥과 바람 ──

  /** 발밑 먼지 (착지, 급정지, 넘어짐). */
  dustAt(at: THREE.Vector3, amount: number): void {
    for (let i = 0; i < Math.round(3 + amount * 5); i++) {
      const a = rand(0, 6.28);
      this.bits.spawn({ tile: pick(SMOKES), at: at.clone().setY(at.y + 0.12), life: rand(0.45, 0.85), from: 0.2, to: 0.6 + amount * 0.6, color: DUST, alpha: 0.34, cover: 1, turn: a, spin: rand(-1, 1), vel: new V(Math.cos(a), 0.18, Math.sin(a)).multiplyScalar(rand(0.8, 1.2 + 1.6 * amount)), drag: 3.2, soft: 0.3, rise: 0.1 });
    }
  }

  /** 바닥을 내리찍었다: 금이 가고, 충격이 바닥을 타고 퍼지고, 먼지와 조각이 솟는다. radius 는 맞는 범위(m). */
  slam(at: THREE.Vector3, radius: number, power: number, color: Glow): void {
    const floor = at.clone().setY(at.y + 0.03), turn = rand(0, 6.28);
    this.bits.spawn({ tile: 'crack', at: floor, life: 1.5 + power, from: radius * 1.5, to: radius * 1.7, color: SOOT, alpha: 0.9, cover: 1, lay: 'flat', turn, soft: 0.03 });
    // 금 사이로 잠깐 빛이 샌다
    this.bits.spawn({ tile: 'crack', at: floor.clone().setY(at.y + 0.035), life: 0.26, from: radius * 1.5, to: radius * 1.55, color: times(color, 0.4), alpha: 0.6, lay: 'flat', turn, soft: 0.03 });
    this.halo(floor, radius * 0.5, radius * 2.15, 0.26, times(color, 0.6), 0.7);
    this.halo(floor.clone().setY(at.y + 0.25), radius * 0.3, radius * 1.6, 0.24, color, 0.25);
    this.bits.spawn({ tile: 'soft', at: at.clone().setY(at.y + 0.3), life: 0.13, from: radius * 0.7, to: radius * 1.5, color, alpha: 0.5, soft: 0.5 });
    const n = Math.round(16 + power * 14);
    for (let i = 0; i < n; i++) {
      const a = (i / n) * 6.28 + rand(-0.15, 0.15), out = new V(Math.cos(a), 0, Math.sin(a));
      this.bits.spawn({ tile: pick(SMOKES), at: at.clone().addScaledVector(out, radius * 0.45).setY(at.y + 0.15), life: rand(0.5, 1), from: 0.45, to: rand(1.2, 2.1) * (0.6 + power * 0.5), color: DUST, alpha: 0.6, cover: 1, turn: a, spin: rand(-1, 1), vel: out.clone().multiplyScalar(radius * rand(0.9, 2.2)).setY(rand(0.2, 1.1)), drag: 3.2, soft: 0.35, rise: 0.06 });
    }
    for (let i = 0; i < 8 + power * 10; i++) {
      const vel = around().multiplyScalar(rand(1.2, 3.4)).setY(rand(2.4, 5.6) * (0.6 + power * 0.5));
      this.bits.spawn({ tile: 'chunk', at: at.clone().add(new V(rand(-0.5, 0.5) * radius, 0.1, rand(-0.5, 0.5) * radius)), life: rand(0.5, 0.95), from: rand(0.05, 0.15), to: 0.05, color: [0.42, 0.4, 0.38], cover: 1, turn: rand(0, 6.28), spin: rand(-14, 14), vel, fall: 12, soft: 0.02 });
    }
    this.light(at.clone().setY(at.y + 0.7), color, 8 + power * 22, 0.25);
  }

  /** 몸 둘레를 도는 바람. 도는 기술을 쓰는 동안 매 프레임 부른다. */
  whirl(at: THREE.Vector3, radius: number, color: Glow, dt: number, turn: number): void {
    for (let n = dt * 20 + Math.random(); n >= 1; n--) {
      this.bits.spawn({ tile: 'arc', at: at.clone().setY(at.y + rand(0.55, 1.35)), life: rand(0.16, 0.28), from: radius * 1.9, to: radius * rand(2, 2.5), color: times(color, rand(0.6, 1.3)), alpha: rand(0.25, 0.6), cover: 0.15, lay: 'flat', turn: turn + rand(0, 6.28), spin: 15, soft: 0.04 });
    }
    for (let n = dt * 26 + Math.random(); n >= 1; n--) {
      const a = rand(0, 6.28), out = new V(Math.cos(a), 0, Math.sin(a));
      this.bits.spawn({ tile: pick(SMOKES), at: at.clone().addScaledVector(out, radius * 0.8).setY(at.y + 0.12), life: rand(0.35, 0.6), from: 0.2, to: 0.7, color: DUST, alpha: 0.3, cover: 1, turn: a, vel: new V(-out.z, 0.15, out.x).multiplyScalar(3.2).addScaledVector(out, 1), drag: 3, soft: 0.3 });
    }
  }

  /** 앞으로 돌진한다: 몸을 스치는 바람결과 발밑 먼지. 매 프레임 부른다. */
  rush(at: THREE.Vector3, dir: THREE.Vector3, color: Glow, dt: number, power = 1): void {
    const side = new V(dir.z, 0, -dir.x);
    for (let n = dt * 70 * power + Math.random(); n >= 1; n--) {
      const spot = at.clone().addScaledVector(side, rand(-0.6, 0.6)).addScaledVector(dir, rand(-0.9, 0.5)).setY(at.y + rand(0.25, 1.7));
      const line = Math.random() < 0.6;
      this.bits.spawn({ tile: line ? 'streak' : 'wind', at: spot, life: rand(0.1, 0.22), from: rand(0.9, 1.6), to: rand(1.6, 2.8), color: times(color, line ? rand(0.9, 1.8) : 0.7), alpha: rand(0.35, 0.8), cover: 0.1, tall: line ? 0.022 : 0.3, lay: 'along', axis: dir, vel: dir.clone().multiplyScalar(-3), soft: 0.05 });
    }
    for (let n = dt * 24 + Math.random(); n >= 1; n--) this.smoke(at.clone().setY(at.y + 0.12), 1, 0.7, { color: DUST, alpha: 0.32, life: 0.5, vel: dir.clone().multiplyScalar(-1.5), lift: 0.3 });
  }

  /** 기술을 쓰기 시작할 때: 발밑 먼지가 밀려나고 악세서리 빛깔의 불티가 몸을 타고 오른다. */
  cast(at: THREE.Vector3, color: Glow, size = 1): void {
    this.dustAt(at, 0.6);
    this.bits.spawn({ tile: 'soft', at: at.clone().setY(at.y + 1), life: 0.16, from: 0.5 * size, to: 1.6 * size, color, alpha: 0.4 });
    for (let i = 0; i < 16; i++) {
      const a = rand(0, 6.28), out = new V(Math.cos(a), 0, Math.sin(a));
      this.bits.spawn({ tile: 'streak', at: at.clone().addScaledVector(out, rand(0.3, 0.6)).setY(at.y + rand(0.1, 1.2)), life: rand(0.18, 0.4), from: rand(0.1, 0.26) * size, to: 0.05, color: times(color, 1.8), toColor: color, tall: 0.14, vel: out.multiplyScalar(rand(0.2, 1)).setY(rand(2, 5)), drag: 2, lay: 'fly', soft: 0.02 });
    }
  }

  /** 두 점을 잇는 팽팽한 줄. 매 프레임 부른다. */
  cord(from: THREE.Vector3, to: THREE.Vector3, color: Glow): void {
    const line = to.clone().sub(from), length = line.length();
    if (length < 0.05) return;
    const at = from.clone().addScaledVector(line, 0.5);
    this.bits.spawn({ tile: 'streak', at, once: true, life: 1, from: length, to: length, color: times(color, 2.4), tall: 0.16 / length, lay: 'along', axis: line, soft: 0.02 });
    for (let i = 0; i < Math.floor(length / 0.14); i++) this.bits.spawn({ tile: 'ember', at: from.clone().addScaledVector(line, (i * 0.14) / length), once: true, life: 1, from: 0.055, to: 0.055, color: [0.75, 0.72, 0.85], cover: 1, soft: 0.02 });
    this.bits.spawn({ tile: 'claws', at: to, once: true, life: 1, from: 0.5, to: 0.5, color: times(color, 2.2), tall: 0.8, turn: -0.75, soft: 0.02 });
  }

  /**
   * 크게 휘두른 초승달. radius 는 닿는 거리(m), side 1 이면 오른쪽에서 왼쪽으로 -1 이면 반대로 돈다.
   * tilt 는 도는 면이 기운 각(rad)이다. 오른쪽에서 왼쪽으로 내려 벨 때 양수다.
   */
  sweep(at: THREE.Vector3, dir: THREE.Vector3, radius: number, side: 1 | -1, tilt: number, color: Glow, alpha = 1): void {
    const left = new V(dir.z, 0, -dir.x);
    // 그림은 오른쪽(x)이 앞이다. 높이 축의 부호를 바꾸면 도는 쪽이 뒤집힌다
    const across = left.clone().multiplyScalar(Math.cos(tilt)).add(new V(0, -Math.sin(tilt), 0)).multiplyScalar(-side);
    this.bits.spawn({ tile: 'crescent', at, life: 0.15, from: radius * 1.85, to: radius * 2.15, color: times(color, 1.1), toColor: times(color, 0.6), alpha: alpha * 0.85, cover: 0.25, lay: 'plane', axis: dir, side: across, turn: 0.9, spin: -9, soft: 0.05 });
  }

  /** 앞으로 내지르는 주먹 하나의 잔상. */
  jab(at: THREE.Vector3, dir: THREE.Vector3, color: Glow, size: number): void {
    this.bits.spawn({ tile: 'streak', at, life: 0.1, from: 0.5 * size, to: 1.0 * size, color: times(color, 1.6), toColor: color, tall: 0.24, lay: 'along', axis: dir, soft: 0.03, vel: dir.clone().multiplyScalar(3.5) });
    this.ring(at.clone().addScaledVector(dir, 0.35), 0.1 * size, 0.42 * size, 0.1, color, 0.5);
  }

  // ── 기운 ──

  /** 두 점을 잇는 번개 한 줄기. */
  bolt(from: THREE.Vector3, to: THREE.Vector3, color: Glow, width = 0.5, life = 0.12): void {
    const line = to.clone().sub(from), length = line.length();
    if (length < 0.05) return;
    this.bits.spawn({ tile: 'bolt', at: from.clone().addScaledVector(line, 0.5), life, from: length * 1.06, to: length * 1.06, color: times(color, 2.2), toColor: color, tall: (width / length) * (Math.random() < 0.5 ? 1 : -1), lay: 'along', axis: line, soft: 0.03 });
  }

  /** 하늘에서 내리꽂히는 벼락. */
  strike(at: THREE.Vector3, color: Glow, size = 1): void {
    for (let i = 0; i < 3; i++) this.bolt(at.clone().add(new V(rand(-0.9, 0.9), 7.5, rand(-0.9, 0.9))), at, color, rand(1.6, 2.6) * size, rand(0.12, 0.26));
    for (let i = 0; i < 5; i++) { const a = rand(0, 6.28); this.bolt(at.clone().setY(at.y + 0.08), at.clone().add(new V(Math.cos(a) * 1.7 * size, 0.1, Math.sin(a) * 1.7 * size)), color, 0.6 * size, rand(0.1, 0.22)); }
    this.bits.spawn({ tile: 'star', at: at.clone().setY(at.y + 0.4), life: 0.16, from: 1.2 * size, to: 2.6 * size, color: times(color, 1.6) });
    this.halo(at.clone().setY(at.y + 0.06), 0.6 * size, 3.2 * size, 0.24, color, 0.7);
    this.sparks(at.clone().setY(at.y + 0.2), 18, 8, times(color, 2.4), 1.1);
    this.light(at.clone().setY(at.y + 1.2), color, 60 * size, 0.3);
  }

  /** 튀는 얼음 조각. */
  shards(at: THREE.Vector3, count: number, speed: number, color: Glow, size = 1): void {
    for (let i = 0; i < count; i++) {
      const vel = around(0.9).multiplyScalar(speed * rand(0.4, 1.1)), length = rand(0.12, 0.34) * size;
      this.bits.spawn({ tile: 'shard', at, life: rand(0.3, 0.6), from: length, to: length * 0.5, color: [color[0] * 0.5 + 0.7, color[1] * 0.5 + 0.7, color[2] * 0.5 + 0.7], alpha: 0.95, cover: 0.6, tall: 0.42, vel, drag: 1.6, fall: 9, lay: 'fly', soft: 0.02 });
    }
    this.smoke(at, 2, 0.8 * size, { color: [0.7, 0.86, 1], alpha: 0.28, life: 0.7, spread: 1.2 });
  }

  /** 그 악세서리의 기운이 터진다. 센 공격이 닿은 자리에 명중 모양 위로 겹친다. */
  element(kind: Element, at: THREE.Vector3, power: number, color: Glow, size = 1): void {
    const s = size * (0.6 + power * 0.7);
    switch (kind) {
      case 'fire': this.embers(at, 8 + Math.round(power * 10), 0.4 * s, 1.2 * size); this.fireball(at, 0.35 * s, 4); break;
      case 'ice':
        this.shards(at, 8 + Math.round(power * 10), 4.6, color, s);
        this.bits.spawn({ tile: 'burst', at, life: 0.2, from: 0.5 * s, to: 1.3 * s, color: [1.4, 2.1, 2.8], toColor: [0.5, 1.1, 1.8], turn: rand(0, 6.28) });
        break;
      case 'thunder':
        for (let i = 0; i < 3 + Math.round(power * 4); i++) this.bolt(at, at.clone().addScaledVector(around(1), rand(0.5, 1.2) * s), color, 0.34 * s, rand(0.07, 0.18));
        this.light(at, color, (10 + power * 18) * Math.min(1, size) ** 2, 0.14);
        break;
      case 'wind':
        for (let i = 0; i < 3; i++) this.bits.spawn({ tile: 'arc', at, life: rand(0.18, 0.3), from: 0.5 * s, to: rand(1.3, 2) * s, color: times(color, 0.9), alpha: 0.6, cover: 0.1, turn: rand(0, 6.28), spin: 14, lay: 'plane', axis: around(1), side: around(1), soft: 0.05 });
        break;
      case 'earth':
        for (let i = 0; i < 6 + power * 8; i++) this.bits.spawn({ tile: 'chunk', at, life: rand(0.4, 0.8), from: rand(0.05, 0.13) * s, to: 0.04, color: [0.42, 0.4, 0.38], cover: 1, turn: rand(0, 6.28), spin: rand(-14, 14), vel: around().multiplyScalar(rand(1.5, 4)).setY(rand(1.5, 4.5)), fall: 14, soft: 0.02 });
        this.smoke(at, 4, 0.9 * s, { color: DUST, alpha: 0.4, life: 0.6, spread: 2.2 });
        break;
      case 'shadow':
        this.smoke(at, 4, 0.9 * s, { color: [0.16, 0.13, 0.22], alpha: 0.55, life: 0.5, spread: 2 });
        for (let i = 0; i < 3; i++) this.bits.spawn({ tile: 'slash', at: at.clone().addScaledVector(around(), 0.2 * s), wait: i * 0.03, life: 0.16, from: 0.7 * s, to: 1.5 * s, color: times(color, 1.4), toColor: color, tall: 0.14, lay: 'along', axis: around(1), soft: 0.03 });
        break;
      default: this.ring(at, 0.3 * s, 1.9 * s, 0.2, color, 0.6); this.bits.spawn({ tile: 'star', at, life: 0.13, from: 0.5 * s, to: 1.3 * s, color: times(color, 1.5), turn: rand(0, 1.5) });
    }
  }

  /** 둘레의 기운이 한 점으로 모여든다. 매 프레임 부른다. level 0~1 이 커질수록 빠르고 진하다. */
  gather(at: THREE.Vector3, color: Glow, dt: number, radius: number, level: number): void {
    for (let n = dt * (30 + level * 70) + Math.random(); n >= 1; n--) {
      const out = around(1), life = rand(0.14, 0.26);
      this.bits.spawn({ tile: 'streak', at: at.clone().addScaledVector(out, radius), life, from: rand(0.14, 0.34) * radius, to: 0.05 * radius, color: times(color, 1 + level * 1.4), tall: 0.09, vel: out.multiplyScalar(-radius / life), lay: 'fly', rise: 0.3, soft: 0.02 });
    }
    const size = radius * (0.25 + level * 0.45);
    this.bits.spawn({ tile: 'soft', at, once: true, life: 1, from: size, to: size, color, alpha: 0.25 + level * 0.45, soft: 0.05 });
  }

  /** 다 모았다: 무기가 번쩍이고 고리가 퍼진다. */
  ready(at: THREE.Vector3, feet: THREE.Vector3, color: Glow, size = 1): void {
    this.bits.spawn({ tile: 'star', at, life: 0.28, from: 0.5 * size, to: 1.7 * size, color: times(color, 2), turn: 0.3, spin: 1.5, soft: 0.02 });
    this.ring(at, 0.2 * size, 1.5 * size, 0.24, times(color, 1.3), 0.8);
    this.halo(feet.clone().setY(feet.y + 0.06), 0.5, 2.4 * size, 0.28, color, 0.7);
    this.light(at, color, 16 * size, 0.2);
  }

  /** 떨어질 자리를 바닥에 알린다. 매 프레임 부른다. level 0~1. */
  target(at: THREE.Vector3, radius: number, level: number, color: Glow, time: number): void {
    const size = radius * 2 * (1.25 - level * 0.25);
    this.bits.spawn({ tile: 'target', at: at.clone().setY(at.y + 0.04), once: true, life: 1, from: size, to: size, color: times(color, 0.35 + level * 0.35), alpha: 0.25 + level * 0.35, lay: 'flat', turn: time * 1.6, soft: 0.03 });
  }

  /** 몸에서 솟는 기운 기둥. 매 프레임 부른다. */
  aura(at: THREE.Vector3, color: Glow, dt: number, radius: number, power: number): void {
    for (let n = dt * 44 * power + Math.random(); n >= 1; n--) {
      const a = rand(0, 6.28), r = radius * rand(0.7, 1.1), length = rand(0.35, 0.9) * (0.6 + power * 0.4);
      this.bits.spawn({ tile: 'streak', at: new V(at.x + Math.cos(a) * r, at.y + rand(0, 0.6), at.z + Math.sin(a) * r), life: rand(0.25, 0.5), from: length, to: length * 0.5, color: times(color, rand(0.8, 1.6)), alpha: 0.75, tall: 0.07, lay: 'along', axis: UP, vel: new V(0, rand(2.2, 4.4) * (0.6 + power * 0.4), 0), rise: 0.2, soft: 0.05 });
    }
  }

  /** 위로 갈수록 벌어지는 회오리. 매 프레임 부른다. */
  funnel(at: THREE.Vector3, radius: number, height: number, color: Glow, dt: number, turn: number): void {
    for (let n = dt * 75 + Math.random(); n >= 1; n--) {
      const k = Math.random(), r = radius * (0.35 + k * 0.75);
      this.bits.spawn({ tile: 'arc', at: at.clone().setY(at.y + 0.1 + k * height), life: rand(0.16, 0.3), from: r * 1.9, to: r * 2.2, color: times(color, rand(0.5, 1)), alpha: rand(0.25, 0.55), cover: 0.25, lay: 'flat', turn: turn + rand(0, 6.28), spin: -13, soft: 0.1 });
    }
    for (let n = dt * 40 + Math.random(); n >= 1; n--) {
      const a = rand(0, 6.28), out = new V(Math.cos(a), 0, Math.sin(a));
      this.bits.spawn({ tile: pick(SMOKES), at: at.clone().addScaledVector(out, radius * 0.9).setY(at.y + 0.15), life: rand(0.5, 0.9), from: 0.4, to: 1.3, color: DUST, alpha: 0.34, cover: 1, turn: a, vel: new V(-out.z * 5 - out.x * 1.8, rand(1.5, 4), out.x * 5 - out.z * 1.8), drag: 1, soft: 0.3 });
    }
  }

  /** 세 줄 발톱 자국. turn 은 화면에서 기운 각. */
  rake(at: THREE.Vector3, size: number, turn: number, color: Glow, life = 0.24): void {
    this.bits.spawn({ tile: 'claws', at, life, from: size * 0.7, to: size, color: times(color, 1.5), toColor: color, tall: 0.8, turn, soft: 0.05 });
  }

  /** 허공을 가른 자국 하나. */
  cut(at: THREE.Vector3, axis: THREE.Vector3, size: number, color: Glow, life = 0.18): void {
    this.bits.spawn({ tile: 'slash', at, life, from: size * 0.5, to: size, color: times(color, 1.5), toColor: color, tall: 0.16, lay: 'along', axis, soft: 0.04 });
  }

  /** 나아가는 쪽에 수직으로 선 바람 고리. */
  hoop(at: THREE.Vector3, dir: THREE.Vector3, from: number, to: number, life: number, color: Glow, alpha = 0.7): void {
    this.bits.spawn({ tile: 'ring', at, life, from, to, color, alpha, lay: 'plane', axis: new V(dir.z, 0, -dir.x), side: UP, soft: 0.05 });
  }

  // ── 불과 화약 ──

  /** 드럼통·폭탄·포탄. radius 는 피해 반경(m). */
  explosion(at: THREE.Vector3, radius: number): void {
    this.bits.spawn({ tile: 'soft', at, life: 0.13, from: radius * 0.8, to: radius * 1.7, color: [4.5, 3.4, 2], alpha: 0.8, soft: 0.6 });
    this.ring(at, radius * 0.4, radius * 2.4, 0.22, [1.6, 1.3, 1], 0.4);
    this.halo(at.clone().setY(Math.max(at.y - radius * 0.25, at.y - 0.45)), radius * 0.5, radius * 2.6, 0.3, [1.2, 0.9, 0.6], 0.5);
    this.fireball(at, radius * 0.62, 12);
    this.sparks(at, 26, 5 + radius * 3.4, HOT, 1.3);
    this.embers(at, 16, radius * 0.5);
    this.smoke(at, 6, radius * 1.1, { color: [0.2, 0.18, 0.17], alpha: 0.5, life: 1.5, spread: radius * 0.9, lift: 1.1 });
    this.light(at, HOT, 18 + radius * 34, 0.4);
  }

  /** 총구와 포구가 뿜는 불. power 는 권총 0.5, 포 1.6. */
  muzzle(at: THREE.Vector3, dir: THREE.Vector3, power: number): void {
    const length = 0.5 * power;
    for (const turn of [0, 1]) this.bits.spawn({ tile: 'muzzle', at: at.clone().addScaledVector(dir, length * (0.42 - turn * 0.1)), life: 0.07, from: length, to: length * 1.35, color: turn ? WHITE : HOT, toColor: COOL, tall: turn ? 0.5 : 0.9, lay: 'along', axis: dir, soft: 0.02 });
    this.bits.spawn({ tile: 'star', at, life: 0.06, from: 0.35 * power, to: 0.75 * power, color: HOT, turn: rand(0, 1.5), soft: 0.02 });
    this.sparks(at, Math.round(4 + power * 6), 6, HOT, 0.6 + power * 0.3, dir);
    this.smoke(at, Math.round(1 + power * 3), 0.38 * power + 0.1, { alpha: 0.4, life: 0.7, vel: dir.clone().multiplyScalar(1.6 * power), spread: 0.5 });
    this.light(at, HOT, 18 * power, 0.09);
  }

  /** 추진기가 뿜는 불길. 매 프레임 부른다. dir 은 뿜는 쪽. */
  jet(at: THREE.Vector3, dir: THREE.Vector3, dt: number, power: number): void {
    this.bits.spawn({ tile: 'streak', at: at.clone().addScaledVector(dir, 0.16 * power), life: 0.045, from: 0.34 * power, to: 0.5 * power, color: [4, 5.4, 8], tall: 0.3, lay: 'along', axis: dir.clone().negate(), soft: 0.01 });
    for (let n = dt * 90 + Math.random(); n >= 1; n--) {
      this.bits.spawn({ tile: pick(SMOKES), at: at.clone().addScaledVector(dir, rand(0, 0.2)), life: rand(0.09, 0.2), from: 0.07 * power, to: 0.24 * power, color: [8, 3.6, 0.9], toColor: [1.8, 0.3, 0.05], alpha: 0.9, cover: 0.3, turn: rand(0, 6.28), vel: dir.clone().multiplyScalar(rand(2.5, 5)).add(around().multiplyScalar(0.4)), drag: 4, soft: 0.03 });
    }
    if (Math.random() < dt * 22) this.smoke(at.clone().addScaledVector(dir, 0.3), 1, 0.45 * power, { alpha: 0.28, life: 0.6, vel: dir.clone().multiplyScalar(1.5) });
  }

  /** 날아가는 포탄·로켓 뒤에 남는 연기와 불. 매 프레임 부른다. */
  wake(at: THREE.Vector3, dir: THREE.Vector3, dt: number, power: number): void {
    const tail = at.clone().addScaledVector(dir, -0.28 * power);
    for (let n = dt * 110 + Math.random(); n >= 1; n--) {
      const spot = tail.clone().addScaledVector(dir, -rand(0, 0.25));
      this.bits.spawn({ tile: pick(SMOKES), at: spot, life: rand(0.1, 0.2), from: 0.2 * power, to: 0.34 * power, color: [8, 3.4, 0.8], toColor: [1.6, 0.25, 0.04], alpha: 0.85, cover: 0.3, turn: rand(0, 6.28), vel: dir.clone().multiplyScalar(-1.5), soft: 0.05 });
    }
    for (let n = dt * 46 + Math.random(); n >= 1; n--) this.smoke(tail.clone().addScaledVector(dir, -rand(0.2, 0.5)), 1, 0.55 * power, { alpha: 0.36, life: 1, spread: 0.3, lift: 0.3 });
  }

  /** 소화기가 뿜는 하얀 가루. 매 프레임 부른다. */
  powder(at: THREE.Vector3, dir: THREE.Vector3, dt: number): void {
    for (let n = dt * 60 + Math.random(); n >= 1; n--) {
      const vel = dir.clone().multiplyScalar(rand(7, 10)).add(new V(rand(-1, 1), rand(-0.4, 1), rand(-1, 1)).multiplyScalar(1.1));
      this.bits.spawn({ tile: pick(SMOKES), at, life: rand(0.5, 0.9), from: 0.12, to: rand(1, 1.4), color: [1.1, 1.12, 1.16], alpha: 0.55, cover: 1, turn: rand(0, 6.28), spin: rand(-1, 1), vel, drag: 4, soft: 0.3 });
    }
  }

  private flame(at: THREE.Vector3, size: number, life: number, vel?: THREE.Vector3): void {
    this.bits.spawn({ tile: pick(FLAMES), at, life, from: size * 0.75, to: size, color: [4.2, 3.4, 2.8], toColor: [2.6, 1.3, 0.8], alpha: 0.9, cover: 0.35, tall: 1.5, turn: rand(-0.16, 0.16), vel: vel ?? new V(0, 0.5, 0), soft: 0.12, rise: 0.2 });
  }

  /** 바닥의 불. 매 프레임 부른다. */
  flames(at: THREE.Vector3, radius: number, dt: number): void {
    for (let n = dt * 62 + Math.random(); n >= 1; n--) {
      const a = rand(0, 6.28), r = Math.sqrt(Math.random());
      // 가운데가 가장 높이 타오른다
      const size = rand(0.5, 0.95) * (1.2 - r * 0.6);
      this.flame(new V(at.x + Math.cos(a) * r * radius, at.y + size * 0.62, at.z + Math.sin(a) * r * radius), size, rand(0.28, 0.5));
    }
    if (Math.random() < dt * 9) this.smoke(at.clone().setY(at.y + 1.1), 1, 1.1, { color: [0.15, 0.14, 0.13], alpha: 0.3, life: 1.3, lift: 1.4 });
    if (Math.random() < dt * 16) this.embers(at.clone().setY(at.y + 0.5), 1, radius);
  }

  /** 몸에 붙은 불. 매 프레임 부른다. at 은 발밑. */
  burning(at: THREE.Vector3, dt: number, size = 1): void {
    for (let n = dt * 34 + Math.random(); n >= 1; n--) {
      const spot = new V(at.x + rand(-0.26, 0.26), at.y + rand(0.35, 1.55), at.z + rand(-0.26, 0.26));
      this.flame(spot, rand(0.24, 0.5) * size, rand(0.2, 0.36), new V(0, 1.1, 0));
    }
    if (Math.random() < dt * 10) this.smoke(at.clone().setY(at.y + 1.8), 1, 0.7 * size, { color: [0.15, 0.14, 0.13], alpha: 0.32, life: 0.9, lift: 1.6 });
    if (Math.random() < dt * 14) this.embers(at.clone().setY(at.y + 1.1), 1, 0.3, size);
  }

  /** 섬광탄. */
  blaze(at: THREE.Vector3): void {
    this.bits.spawn({ tile: 'soft', at, life: 0.24, from: 3, to: 8, color: [8, 8.4, 9], soft: 0.5 });
    this.bits.spawn({ tile: 'star', at, life: 0.2, from: 2.5, to: 5, color: [7, 7.4, 8], soft: 0.3 });
    this.ring(at, 0.6, 7, 0.3, [3, 3.2, 3.6], 0.7);
    this.sparks(at, 24, 10, [7, 7, 7], 1.2);
    this.smoke(at, 5, 1.4, { color: [0.8, 0.8, 0.82], alpha: 0.4, life: 1.2, spread: 2 });
    this.light(at, [1, 1, 1], 260, 0.3);
  }

  // ── 걸린 상태 ──

  /** 발목을 감은 사슬. heavy 면 바닥에 묶인 것이라 더 굵고 가라앉아 있다. 매 프레임 부른다. */
  shackle(at: THREE.Vector3, dt: number, turn: number, heavy: boolean): void {
    const metal: Glow = heavy ? [0.34, 0.5, 0.55] : [0.85, 0.85, 0.88];
    for (const [height, size, spin] of heavy ? [[0.1, 1.15, 1], [0.3, 0.95, -1.3]] as const : [[0.28, 0.85, 1.6]] as const) {
      this.bits.spawn({ tile: 'chain', at: at.clone().setY(at.y + height), once: true, life: 1, from: size, to: size, color: metal, alpha: 1, cover: 1, lay: 'flat', turn: turn * spin, soft: 0.02 });
    }
    if (Math.random() < dt * 7) this.sparks(at.clone().setY(at.y + 0.1), 2, 1.8, HOT, 0.5);
    if (heavy && Math.random() < dt * 8) this.smoke(at.clone().setY(at.y + 0.1), 1, 0.6, { color: DUST, alpha: 0.28, life: 0.5, lift: 0.2 });
  }

  /** 벌어진 빈틈: 가슴에 남은 세 줄 자국이 깜빡인다. 매 프레임 부른다. */
  opening(at: THREE.Vector3, pulse: number, color: Glow, size = 1): void {
    this.bits.spawn({ tile: 'claws', at, once: true, life: 1, from: 0.55 * size, to: 0.55 * size, color: times(color, 1.4 + pulse * 1.6), alpha: 0.5 + pulse * 0.5, tall: 0.8, turn: -0.75, soft: 0.01 });
  }

  /** 달아오른 주먹. 매 프레임 부른다. level 0~1. */
  heat(at: THREE.Vector3, dt: number, level: number, color: Glow, size = 1): void {
    this.bits.spawn({ tile: 'soft', at, once: true, life: 1, from: (0.2 + level * 0.3) * size, to: (0.2 + level * 0.3) * size, color: times(color, 0.8 + level * 2), alpha: 0.35 + level * 0.5, soft: 0.03 });
    if (Math.random() < dt * 30 * level) this.bits.spawn({ tile: 'ember', at: at.clone().addScaledVector(around(), 0.07), life: rand(0.2, 0.45), from: 0.04 * size, to: 0.01, color: times(color, 3), vel: new V(rand(-0.3, 0.3), rand(0.6, 1.4), rand(-0.3, 0.3)), soft: 0.01 });
  }

  /** held 는 타격 순간 판이 멈춰 있다는 뜻이다. 궤적도 그동안 거의 사라지지 않고 남는다. */
  update(dt: number, camera: THREE.Camera, held: boolean): void {
    this.trails.update(held ? dt * 0.2 : dt);
    this.bits.update(dt, camera);
    for (const lamp of this.lamps) {
      lamp.age = Math.min(lamp.life, lamp.age + dt);
      lamp.light.intensity = lamp.power * (1 - lamp.age / lamp.life) ** 2;
    }
  }
}
