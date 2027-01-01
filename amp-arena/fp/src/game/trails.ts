// 휘두른 자리에 남는 궤적. 무기의 밑동과 끝이 지나간 자리를 프레임마다 적어 두고 그 사이를 띠로 잇는다.
// 한 번 휘두르는 데 다섯 프레임도 안 걸리므로, 적어 둔 자리 사이를 곡선으로 나눠 그려야 각지지 않는다.
import * as THREE from 'three/webgpu';
import { attribute, float, pow, smoothstep, texture, vec2 } from 'three/tsl';
import type { FxLayer } from '../render/fxlayer.ts';
import type { Glow } from './particles.ts';

const MAX_TRAILS = 40, SAMPLES = 14, SPLIT = 8;
const ROWS_PER_TRAIL = (SAMPLES - 1) * SPLIT + 1;

interface Sample { base: THREE.Vector3; tip: THREE.Vector3; pivot: THREE.Vector3; turns: boolean; age: number; alpha: number }
interface Trail { key: string; samples: Sample[]; count: number; life: number; color: Glow; fed: boolean }

/** 날이 공기를 가른 결. 가로로 긴 줄무늬라 띠가 한 장의 색종이처럼 보이지 않는다. */
function grain(): THREE.DataTexture {
  const size = 128, data = new Uint8Array(size * 4);
  let level = 0.7;
  for (let i = 0; i < size; i++) {
    level += (Math.random() - 0.5) * 0.5;
    level = Math.min(1, Math.max(0.28, level));
    data[i * 4] = data[i * 4 + 1] = data[i * 4 + 2] = Math.round(level * 255); data[i * 4 + 3] = 255;
  }
  const map = new THREE.DataTexture(data, 1, size);
  map.magFilter = map.minFilter = THREE.LinearFilter;
  map.needsUpdate = true;
  return map;
}

/** 네 점을 지나는 곡선에서 b 와 c 사이 t 의 자리. */
function curve(a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, d: THREE.Vector3, t: number, out: THREE.Vector3): THREE.Vector3 {
  const t2 = t * t, t3 = t2 * t;
  const wa = -0.5 * t3 + t2 - 0.5 * t, wb = 1.5 * t3 - 2.5 * t2 + 1, wc = -1.5 * t3 + 2 * t2 + 0.5 * t, wd = 0.5 * t3 - 0.5 * t2;
  return out.set(a.x * wa + b.x * wb + c.x * wc + d.x * wd, a.y * wa + b.y * wb + c.y * wc + d.y * wd, a.z * wa + b.z * wb + c.z * wc + d.z * wd);
}

const from = new THREE.Vector3(), to = new THREE.Vector3(), turn = new THREE.Quaternion(), none = new THREE.Quaternion();
/** pivot 둘레를 도는 점이 a 에서 b 까지 가는 길의 t 자리. 한 프레임에 크게 휘둘러도 직선으로 질러가지 않고 호를 그린다. */
function swingBetween(a: THREE.Vector3, aPivot: THREE.Vector3, b: THREE.Vector3, bPivot: THREE.Vector3, t: number, out: THREE.Vector3): THREE.Vector3 {
  from.copy(a).sub(aPivot); to.copy(b).sub(bPivot);
  const la = from.length(), lb = to.length();
  from.divideScalar(la || 1); to.divideScalar(lb || 1);
  turn.setFromUnitVectors(from, to);
  return out.copy(from).applyQuaternion(none.identity().slerp(turn, t)).multiplyScalar(la + (lb - la) * t)
    .add(from.copy(aPivot).lerp(bPivot, t));
}

export class Trails {
  private readonly trails: Trail[] = [];
  private readonly geometry = new THREE.BufferGeometry();
  private readonly position = new Float32Array(MAX_TRAILS * ROWS_PER_TRAIL * 2 * 3);
  private readonly tint = new Float32Array(MAX_TRAILS * ROWS_PER_TRAIL * 2 * 4);
  /** 띠에서의 자리(0 밑동 ~ 1 끝), 지난 시간의 비율(0~1). */
  private readonly place = new Float32Array(MAX_TRAILS * ROWS_PER_TRAIL * 2 * 2);
  private readonly buffers: THREE.BufferAttribute[] = [];
  private readonly base = new THREE.Vector3();
  private readonly tip = new THREE.Vector3();

  constructor(layer: FxLayer) {
    for (const [name, array, size] of [['position', this.position, 3], ['aTint', this.tint, 4], ['aPlace', this.place, 2]] as const) {
      const buffer = new THREE.BufferAttribute(array, size);
      buffer.setUsage(THREE.DynamicDrawUsage);
      this.geometry.setAttribute(name, buffer);
      this.buffers.push(buffer);
    }
    const index: number[] = [];
    for (let t = 0; t < MAX_TRAILS; t++) {
      for (let r = 0; r < ROWS_PER_TRAIL - 1; r++) { const at = (t * ROWS_PER_TRAIL + r) * 2; index.push(at, at + 1, at + 2, at + 2, at + 1, at + 3); }
    }
    this.geometry.setIndex(index);
    for (let i = 0; i < MAX_TRAILS; i++) this.trails.push({ key: '', samples: Array.from({ length: SAMPLES }, () => ({ base: new THREE.Vector3(), tip: new THREE.Vector3(), pivot: new THREE.Vector3(), turns: false, age: 0, alpha: 0 })), count: 0, life: 0.2, color: [1, 1, 1], fed: false });

    const tint = attribute<'vec4'>('aTint', 'vec4'), place = attribute<'vec2'>('aPlace', 'vec2');
    const across = place.x, gone = place.y;
    // 끝 쪽이 진하고, 날이 지나간 가장자리에 밝은 선이 선다. 오래될수록 밑동부터 사라진다
    const body = smoothstep(gone.mul(0.7), float(1), across).mul(smoothstep(float(1), float(0.97), across));
    const edge = smoothstep(float(0.84), float(0.95), across).mul(smoothstep(float(1), float(0.965), across));
    const streaks = texture(grain(), vec2(0.5, across)).r;
    const fade = pow(gone.oneMinus().clamp(0, 1), float(1.5));
    const material = layer.material({
      color: tint.rgb.mul(edge.mul(0.9).add(0.8)), alpha: body.mul(0.62).mul(streaks).add(edge.mul(0.75)).mul(fade).mul(tint.a).clamp(0, 1),
      // 빛처럼 더하기만 하면 밝은 하늘 앞에서 안 보인다. 뒤를 조금 가린다
      cover: float(0.3), soft: float(0.05), bias: float(0.02),
    });
    const mesh = new THREE.Mesh(this.geometry, material);
    mesh.frustumCulled = false;
    layer.scene.add(mesh);
  }

  /** 이번 프레임에 무기가 지나는 자리를 적는다. 같은 key 로 이어 부르면 한 띠가 된다. alpha 는 이 자리의 진하기, life 는 남아 있는 시간(초). pivot 을 주면 그 둘레를 도는 것으로 본다(어깨). */
  feed(key: string, base: THREE.Vector3, tip: THREE.Vector3, color: Glow, alpha: number, life: number, pivot?: THREE.Vector3): void {
    const trail = this.trails.find((t) => t.key === key && t.count > 0) ?? this.trails.find((t) => t.count === 0);
    if (!trail) return;
    if (trail.count === 0) trail.key = key;
    trail.color = color; trail.life = life; trail.fed = true;
    // 맨 앞이 가장 새것이다
    const last = trail.samples.pop()!;
    last.base.copy(base); last.tip.copy(tip); last.age = 0; last.alpha = alpha; last.turns = !!pivot; if (pivot) last.pivot.copy(pivot);
    trail.samples.unshift(last);
    trail.count = Math.min(SAMPLES, trail.count + 1);
  }

  clear(): void { for (const trail of this.trails) trail.count = 0; }

  update(dt: number): void {
    let slot = 0;
    for (const trail of this.trails) {
      if (trail.count === 0) continue;
      for (let i = trail.fed ? 1 : 0; i < trail.count; i++) trail.samples[i]!.age += dt;
      trail.fed = false;
      while (trail.count > 0 && trail.samples[trail.count - 1]!.age >= trail.life) trail.count--;
      if (trail.count < 2) { if (trail.count === 1 && trail.samples[0]!.age > dt * 1.5) trail.count = 0; continue; }
      this.lay(trail, slot++);
    }
    // 아무것도 없어도 한 번은 그려 셰이더를 만들어 둔다
    if (slot === 0) { this.tint.fill(0, 0, ROWS_PER_TRAIL * 8); this.position.fill(0, 0, ROWS_PER_TRAIL * 6); slot = 1; }
    this.geometry.setDrawRange(0, slot * (ROWS_PER_TRAIL - 1) * 6);
    for (const buffer of this.buffers) { buffer.clearUpdateRanges(); buffer.addUpdateRange(0, slot * ROWS_PER_TRAIL * 2 * buffer.itemSize); buffer.needsUpdate = true; }
  }

  private lay(trail: Trail, slot: number): void {
    const { samples, count, color } = trail, last = count - 1;
    for (let r = 0; r < ROWS_PER_TRAIL; r++) {
      const at = Math.min(r / SPLIT, last), i = Math.min(Math.floor(at), last - 1), t = at - i;
      const a = samples[Math.max(0, i - 1)]!, b = samples[i]!, c = samples[i + 1]!, d = samples[Math.min(last, i + 2)]!;
      if (b.turns && c.turns) { swingBetween(b.base, b.pivot, c.base, c.pivot, t, this.base); swingBetween(b.tip, b.pivot, c.tip, c.pivot, t, this.tip); }
      else { curve(a.base, b.base, c.base, d.base, t, this.base); curve(a.tip, b.tip, c.tip, d.tip, t, this.tip); }
      const alpha = b.alpha + (c.alpha - b.alpha) * t;
      const gone = Math.min(1, (b.age + (c.age - b.age) * t) / trail.life);
      for (let side = 0; side < 2; side++) {
        const v = (slot * ROWS_PER_TRAIL + r) * 2 + side, p = side === 0 ? this.base : this.tip;
        this.position[v * 3] = p.x; this.position[v * 3 + 1] = p.y; this.position[v * 3 + 2] = p.z;
        this.tint[v * 4] = color[0]; this.tint[v * 4 + 1] = color[1]; this.tint[v * 4 + 2] = color[2]; this.tint[v * 4 + 3] = alpha;
        this.place[v * 2] = side; this.place[v * 2 + 1] = gone;
      }
    }
  }
}
