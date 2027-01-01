// 필살기 때 나타나는 거대한 무기. 손에 든 무기의 모양을 그대로 키워, 가장자리가 빛나는 비치는 환영으로 그린다.
// 판 도중에 만들면 그 프레임이 끊기므로 악세서리마다 쓸 만큼 미리 만들어 두고, 매 프레임 필요한 것만 놓는다.
import * as THREE from 'three/webgpu';
import { ACCESSORY_IDS } from '@amp/shared';
import type { AccessoryId } from '@amp/shared';
import { abs, dot, float, normalView, positionLocal, positionViewDirection, pow, sin, time, userData } from 'three/tsl';
import { weaponShape } from '../actors/weapons.ts';
import type { FxLayer, Node } from '../render/fxlayer.ts';
import type { Glow } from './particles.ts';

/** 한꺼번에 보일 수 있는 개수. 적지 않은 것은 둘이다. */
const COPIES: Partial<Record<AccessoryId, number>> = { pistols: 8, dagger: 7, knuckle: 6, claw: 4, nunchaku: 4, chain: 4 };

interface Fading { acc: AccessoryId; at: THREE.Vector3; turn: THREE.Quaternion; scale: number; color: Glow; alpha: number; age: number; life: number; vel: THREE.Vector3; grow: number }

const side = new THREE.Vector3(), up = new THREE.Vector3(), frame = new THREE.Matrix4(), rolled = new THREE.Quaternion(), ALONG = new THREE.Vector3(0, 0, 1);

/** 무기 끝(+Z)이 forward 를, 무기의 위(+Y)가 above 쪽을 보게 돌린다. roll 은 무기 축 둘레로 더 돌리는 각(rad). */
export function aimed(forward: THREE.Vector3, above: THREE.Vector3, roll = 0): THREE.Quaternion {
  const ahead = forward.clone().normalize();
  side.crossVectors(above, ahead);
  if (side.lengthSq() < 1e-6) side.set(1, 0, 0);
  side.normalize();
  up.crossVectors(ahead, side);
  return new THREE.Quaternion().setFromRotationMatrix(frame.makeBasis(side, up, ahead)).multiply(rolled.setFromAxisAngle(ALONG, roll));
}

export class Phantoms {
  private readonly pool = new Map<AccessoryId, THREE.Mesh[]>();
  private readonly used = new Map<AccessoryId, number>();
  private readonly fading: Fading[] = [];

  constructor(layer: FxLayer) {
    // 마주 보는 면은 비치고 가장자리는 밝다. 무기 축을 따라 빛결이 흘러간다
    const rim = pow(float(1).sub(abs(dot(normalView, positionViewDirection))), 1.7);
    const flow = sin(positionLocal.z.mul(16).sub(time.mul(11))).mul(0.5).add(0.5);
    const tint: Node = userData('tint', 'vec3'), fade: Node = userData('fade', 'float');
    const material = layer.material({
      color: tint.mul(rim.mul(1.5).add(flow.mul(0.3)).add(0.3)),
      alpha: rim.mul(0.75).add(flow.mul(0.1)).add(0.22).clamp(0, 1).mul(fade),
      cover: float(0.4), soft: float(0.12), bias: float(0),
    });
    material.side = THREE.FrontSide;
    for (const acc of ACCESSORY_IDS) {
      const shape = weaponShape(acc);
      if (!shape) continue;
      const list = Array.from({ length: COPIES[acc] ?? 2 }, () => {
        const mesh = new THREE.Mesh(shape, material);
        mesh.userData.tint = new THREE.Vector3(1, 1, 1); mesh.userData.fade = 0;
        mesh.visible = false; mesh.frustumCulled = false;
        layer.scene.add(mesh);
        return mesh;
      });
      this.pool.set(acc, list);
    }
  }

  /** 이번 프레임에만 놓는다. at 은 쥔 자리. */
  show(acc: AccessoryId, at: THREE.Vector3, turn: THREE.Quaternion, scale: number, color: Glow, alpha: number): void {
    const n = this.used.get(acc) ?? 0, mesh = this.pool.get(acc)?.[n];
    if (!mesh || alpha <= 0.01) return;
    this.used.set(acc, n + 1);
    mesh.visible = true;
    mesh.position.copy(at); mesh.quaternion.copy(turn); mesh.scale.setScalar(scale);
    (mesh.userData.tint as THREE.Vector3).set(color[0], color[1], color[2]);
    mesh.userData.fade = Math.min(1, alpha);
  }

  /** 그 자리에 남아 life 초 동안 옅어진다. */
  leave(acc: AccessoryId, at: THREE.Vector3, turn: THREE.Quaternion, scale: number, color: Glow, alpha: number, life: number, vel?: THREE.Vector3, grow = 0): void {
    this.fading.push({ acc, at: at.clone(), turn: turn.clone(), scale, color, alpha, age: 0, life, vel: vel?.clone() ?? new THREE.Vector3(), grow });
  }

  clear(): void { this.fading.length = 0; }

  /** 로딩 직후 전부 한 번 그려 셰이더를 만들어 둔다. */
  warm(on: boolean, at: THREE.Vector3): void {
    for (const list of this.pool.values()) for (const mesh of list) { mesh.visible = on; mesh.position.copy(at); mesh.scale.setScalar(0.001); mesh.userData.fade = 0; }
  }

  /** 프레임의 맨 끝에 부른다. 이번에 쓰지 않은 것을 감춘다. */
  update(dt: number): void {
    for (let i = this.fading.length - 1; i >= 0; i--) {
      const f = this.fading[i]!;
      f.age += dt;
      if (f.age >= f.life) { this.fading.splice(i, 1); continue; }
      const k = f.age / f.life;
      f.at.addScaledVector(f.vel, dt);
      this.show(f.acc, f.at, f.turn, f.scale * (1 + f.grow * k), f.color, f.alpha * (1 - k) ** 1.5);
    }
    for (const [acc, list] of this.pool) for (let i = this.used.get(acc) ?? 0; i < list.length; i++) list[i]!.visible = false;
    this.used.clear();
  }
}
