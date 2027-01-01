// 효과 조각들. 전부 네모 판이고 한 번에 그린다. 판마다 자리·방향·크기·색·그림 칸이 다르다.
import * as THREE from 'three/webgpu';
import { attribute, positionGeometry, texture, uv, vec2 } from 'three/tsl';
import type { FxLayer } from '../render/fxlayer.ts';
import { COLS, ROWS, TILES, paintTiles } from './fxtiles.ts';
import type { Tile } from './fxtiles.ts';

/** 밝기가 1을 넘는 색(선형). */
export type Glow = readonly [number, number, number];

export interface Spawn {
  tile: Tile;
  at: THREE.Vector3;
  /** 사는 시간(초). */
  life: number;
  /** 처음과 끝의 너비(m). */
  from: number;
  to: number;
  color: Glow;
  /** 끝날 때의 색. 없으면 그대로다. */
  toColor?: Glow;
  /** 가장 진할 때의 진하기 0~1. */
  alpha?: number;
  /** 뒤를 가리는 정도. 0 빛, 1 연기. */
  cover?: number;
  /** 높이 ÷ 너비. */
  tall?: number;
  turn?: number;
  spin?: number;
  vel?: THREE.Vector3;
  /** 1초에 속도가 줄어드는 정도. */
  drag?: number;
  /** 아래로 당기는 힘(m/s²). 음수면 떠오른다. */
  fall?: number;
  /**
   * 놓이는 방향. face 는 늘 카메라를 본다. flat 은 바닥에 눕는다. along 은 너비를 axis 쪽으로 맞추고 카메라를 본다.
   * fly 는 along 과 같되 날아가는 쪽을 따른다. plane 은 너비를 axis, 높이를 side 쪽으로 놓는다.
   */
  lay?: 'face' | 'flat' | 'along' | 'fly' | 'plane';
  axis?: THREE.Vector3;
  side?: THREE.Vector3;
  /** 면에 닿기 전 옅어지는 거리(m). 작은 불똥은 작게, 연기는 크게. */
  soft?: number;
  /** 나타나는 데 쓰는 시간의 비율. 0 이면 처음부터 진하다. */
  rise?: number;
  /** 이만큼(초) 뒤에 나타난다. */
  wait?: number;
  /** 한 프레임만 보인다. 몸에 붙어 다니는 것을 매 프레임 새로 그릴 때 쓴다. */
  once?: boolean;
}

interface Puff extends Required<Omit<Spawn, 'wait'>> { age: number; depth: number }

const MAX = 900;
/** 이보다 많이 떠 있으면 새 조각을 둘에 하나만 만든다. 큰 기술이 겹칠 때의 불똥과 먼지가 줄어든다. */
const CROWD = 260;
const WHITE: Glow = [1, 1, 1];

export class Particles {
  private readonly puffs: Puff[] = [];
  private live = 0;
  private skip = false;
  private readonly geometry = new THREE.InstancedBufferGeometry();
  private readonly center = new Float32Array(MAX * 3);
  private readonly right = new Float32Array(MAX * 3);
  private readonly up = new Float32Array(MAX * 3);
  private readonly tint = new Float32Array(MAX * 4);
  private readonly misc = new Float32Array(MAX * 4);
  private readonly buffers: THREE.InstancedBufferAttribute[] = [];
  private readonly order: Puff[] = [];
  private readonly x = new THREE.Vector3();
  private readonly y = new THREE.Vector3();
  private readonly toEye = new THREE.Vector3();

  constructor(layer: FxLayer) {
    const quad = new THREE.PlaneGeometry(1, 1);
    this.geometry.index = quad.index;
    this.geometry.setAttribute('position', quad.attributes.position!);
    this.geometry.setAttribute('uv', quad.attributes.uv!);
    for (const [name, array, size] of [['aCenter', this.center, 3], ['aRight', this.right, 3], ['aUp', this.up, 3], ['aTint', this.tint, 4], ['aMisc', this.misc, 4]] as const) {
      const buffer = new THREE.InstancedBufferAttribute(array, size);
      buffer.setUsage(THREE.DynamicDrawUsage);
      this.geometry.setAttribute(name, buffer);
      this.buffers.push(buffer);
    }
    this.geometry.instanceCount = 1;
    for (let i = 0; i < MAX; i++) this.puffs.push({ tile: 'soft', at: new THREE.Vector3(), life: 0, from: 0, to: 0, color: WHITE, toColor: WHITE, alpha: 1, cover: 0, tall: 1, turn: 0, spin: 0, vel: new THREE.Vector3(), drag: 0, fall: 0, lay: 'face', axis: new THREE.Vector3(), side: new THREE.Vector3(), soft: 0.1, rise: 0, once: false, age: 0, depth: 0 });

    const misc = attribute<'vec4'>('aMisc', 'vec4'), tint = attribute<'vec4'>('aTint', 'vec4');
    // misc: 그림 칸 번호, 가리는 정도, 부드러움, 바닥에 붙은 것을 앞으로 당기는 거리
    const column = misc.x.mod(COLS), row = misc.x.div(COLS).floor();
    const cell = vec2(uv().x.add(column).div(COLS), uv().y.add(row.negate().add(ROWS - 1)).div(ROWS));
    const texel = texture(paintTiles(), cell);
    const material = layer.material({
      position: attribute<'vec3'>('aCenter', 'vec3').add(attribute<'vec3'>('aRight', 'vec3').mul(positionGeometry.x)).add(attribute<'vec3'>('aUp', 'vec3').mul(positionGeometry.y)),
      color: texel.rgb.mul(tint.rgb), alpha: texel.a.mul(tint.a), cover: misc.y, soft: misc.z, bias: misc.w,
    });
    const mesh = new THREE.Mesh(this.geometry, material);
    mesh.frustumCulled = false;
    mesh.renderOrder = 1;
    layer.scene.add(mesh);
  }

  /** 지금 살아 있는 조각 수. */
  get count(): number { return this.live; }

  spawn(s: Spawn): void {
    // 가득 차면 새로 만들지 않는다. 이미 보이는 것이 갑자기 사라지는 것보다 덜 눈에 띈다
    if (this.live >= MAX) return;
    if (this.live > CROWD && !s.once && (this.skip = !this.skip)) return;
    const p = this.puffs[this.live++]!;
    p.tile = s.tile; p.at.copy(s.at); p.life = s.life; p.from = s.from; p.to = s.to; p.color = s.color; p.toColor = s.toColor ?? s.color;
    p.alpha = s.alpha ?? 1; p.cover = s.cover ?? 0; p.tall = s.tall ?? 1; p.turn = s.turn ?? 0; p.spin = s.spin ?? 0;
    if (s.vel) p.vel.copy(s.vel); else p.vel.set(0, 0, 0);
    p.drag = s.drag ?? 0; p.fall = s.fall ?? 0; p.lay = s.lay ?? 'face';
    if (s.axis) p.axis.copy(s.axis).normalize(); else p.axis.set(1, 0, 0);
    if (s.side) p.side.copy(s.side).normalize();
    p.soft = s.soft ?? 0.12; p.rise = s.rise ?? 0; p.once = s.once ?? false; p.age = -(s.wait ?? 0);
  }

  clear(): void { this.live = 0; }

  update(dt: number, camera: THREE.Camera): void {
    const eye = camera.position, e = camera.matrixWorld.elements;
    const { x, y, toEye, order } = this;
    order.length = 0;
    for (let i = 0; i < this.live;) {
      const p = this.puffs[i]!;
      if (!p.once) p.age += dt;
      if (p.age >= p.life) {
        // 끝난 것은 맨 뒤의 산 것과 자리를 바꾼다
        this.live--;
        this.puffs[i] = this.puffs[this.live]!;
        this.puffs[this.live] = p;
        continue;
      }
      i++;
      if (p.age < 0) continue;
      p.depth = p.at.distanceToSquared(eye);
      if (p.once) { order.push(p); continue; }
      p.vel.y -= p.fall * dt;
      if (p.drag > 0) p.vel.multiplyScalar(Math.exp(-p.drag * dt));
      p.at.addScaledVector(p.vel, dt);
      order.push(p);
    }
    // 연기가 섞이므로 먼 것부터 그린다
    order.sort((a, b) => b.depth - a.depth);
    let n = 0;
    for (const p of order) {
      const k = p.age / p.life, grow = 1 - (1 - k) * (1 - k);
      const width = p.from + (p.to - p.from) * grow, height = width * p.tall, turn = p.turn + p.spin * p.age;
      const c = Math.cos(turn), s = Math.sin(turn);
      if (p.lay === 'flat') { x.set(c, 0, -s); y.set(s, 0, c); }
      else if (p.lay === 'plane') { x.copy(p.axis).multiplyScalar(c).addScaledVector(p.side, s); y.copy(p.side).multiplyScalar(c).addScaledVector(p.axis, -s); }
      else if (p.lay === 'face') { x.set(e[0]! * c + e[4]! * s, e[1]! * c + e[5]! * s, e[2]! * c + e[6]! * s); y.set(e[4]! * c - e[0]! * s, e[5]! * c - e[1]! * s, e[6]! * c - e[2]! * s); }
      else {
        if (p.lay === 'fly') x.copy(p.vel).normalize(); else x.copy(p.axis);
        y.crossVectors(toEye.copy(eye).sub(p.at), x).normalize();
      }
      const alpha = p.alpha * (p.rise > 0 && k < p.rise ? k / p.rise : 1) * (1 - Math.max(0, (k - p.rise) / (1 - p.rise)) ** 1.6);
      const i3 = n * 3, i4 = n * 4;
      this.center[i3] = p.at.x; this.center[i3 + 1] = p.at.y; this.center[i3 + 2] = p.at.z;
      this.right[i3] = x.x * width; this.right[i3 + 1] = x.y * width; this.right[i3 + 2] = x.z * width;
      this.up[i3] = y.x * height; this.up[i3 + 1] = y.y * height; this.up[i3 + 2] = y.z * height;
      for (let c3 = 0; c3 < 3; c3++) this.tint[i4 + c3] = p.color[c3]! + (p.toColor[c3]! - p.color[c3]!) * k;
      this.tint[i4 + 3] = alpha;
      this.misc[i4] = TILES.indexOf(p.tile); this.misc[i4 + 1] = p.cover; this.misc[i4 + 2] = p.soft; this.misc[i4 + 3] = p.lay === 'flat' ? 0.07 : 0;
      n++;
      if (p.once) p.age = p.life;
    }
    // 하나도 없어도 투명한 판 하나는 그린다. 처음 나오는 순간에 셰이더를 만들면 그 프레임이 끊긴다
    if (n === 0) { this.tint[3] = 0; this.misc[2] = 1; n = 1; }
    this.geometry.instanceCount = n;
    for (const buffer of this.buffers) { buffer.clearUpdateRanges(); buffer.addUpdateRange(0, n * buffer.itemSize); buffer.needsUpdate = true; }
  }
}
