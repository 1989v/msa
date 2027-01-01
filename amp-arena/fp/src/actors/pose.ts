// 뼈대를 월드 좌표 목표로 움직이는 도구. 뼈의 로컬 축이 어떻게 놓였는지 몰라도 되도록
// 회전은 전부 「월드에서 이만큼 더 돌린다」로 준다.
import * as THREE from 'three/webgpu';

export type Side = 'l' | 'r';
const FINGERS = ['index', 'middle', 'ring', 'pinky'] as const;

const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
const _q = new THREE.Quaternion(), _pq = new THREE.Quaternion(), _wq = new THREE.Quaternion();

export class Rig {
  readonly bones = new Map<string, THREE.Bone>();
  private readonly rest: { bone: THREE.Bone; q: THREE.Quaternion; p: THREE.Vector3; oldQ: THREE.Quaternion; oldP: THREE.Vector3 }[] = [];

  constructor(root: THREE.Object3D) {
    root.traverse((o) => {
      const bone = o as THREE.Bone;
      if (!bone.isBone) return;
      this.bones.set(bone.name, bone);
      this.rest.push({ bone, q: bone.quaternion.clone(), p: bone.position.clone(), oldQ: bone.quaternion.clone(), oldP: bone.position.clone() });
    });
    root.updateWorldMatrix(true, true);
  }

  /** 모든 뼈를 불러왔을 때의 선 자세로 되돌린다. 자세는 매 프레임 여기서부터 다시 만든다. */
  reset(): void {
    for (const r of this.rest) { r.bone.quaternion.copy(r.q); r.bone.position.copy(r.p); }
  }

  /** 지금 자세를 기억해 둔다. */
  keep(): void {
    for (const r of this.rest) { r.oldQ.copy(r.bone.quaternion); r.oldP.copy(r.bone.position); }
  }

  /** 기억해 둔 자세(k=0)에서 지금 자세(k=1)로 가는 중간 자세를 잡는다. */
  blend(k: number): void {
    for (const r of this.rest) { r.bone.quaternion.slerpQuaternions(r.oldQ, _q.copy(r.bone.quaternion), k); r.bone.position.lerpVectors(r.oldP, _a.copy(r.bone.position), k); }
  }

  bone(name: string): THREE.Bone {
    const bone = this.bones.get(name);
    if (!bone) throw new Error(`뼈 없음: ${name}`);
    return bone;
  }

  pos(name: string, out = new THREE.Vector3()): THREE.Vector3 { return this.bone(name).getWorldPosition(out); }

  /** 뼈를 월드 기준으로 q 만큼 더 돌린다. */
  rotateWorld(name: string, q: THREE.Quaternion): void {
    const bone = this.bone(name);
    bone.parent!.getWorldQuaternion(_pq);
    bone.getWorldQuaternion(_wq);
    bone.quaternion.copy(_pq.invert()).multiply(_q.copy(q).multiply(_wq));
    bone.updateWorldMatrix(false, true);
  }

  /** 월드 축 둘레로 도(°)만큼 돌린다. */
  turn(name: string, axis: THREE.Vector3, deg: number): void {
    this.rotateWorld(name, new THREE.Quaternion().setFromAxisAngle(_c.copy(axis).normalize(), THREE.MathUtils.degToRad(deg)));
  }

  /** 뼈 → 자식 방향이 dir 을 향하게 돌린다 (가장 짧은 회전). */
  aim(name: string, child: string, dir: THREE.Vector3): void {
    const from = this.pos(child, _a).sub(this.pos(name, _b)).normalize();
    this.rotateWorld(name, new THREE.Quaternion().setFromUnitVectors(from, _c.copy(dir).normalize()));
  }

  /** 뼈를 월드에서 옮긴다. */
  shift(name: string, delta: THREE.Vector3): void {
    const bone = this.bone(name);
    const world = bone.getWorldPosition(new THREE.Vector3()).add(delta);
    bone.position.copy(bone.parent!.worldToLocal(world));
    bone.updateWorldMatrix(false, true);
  }

  /** 두 마디 관절(어깨-팔꿈치-손목, 골반-무릎-발목)의 끝을 target 에 놓는다. pole 은 가운데 관절이 꺾이는 쪽. */
  reach(upper: string, lower: string, end: string, target: THREE.Vector3, pole: THREE.Vector3): void {
    const a = this.pos(upper), b = this.pos(lower), c = this.pos(end);
    const l1 = a.distanceTo(b), l2 = b.distanceTo(c);
    const toTarget = target.clone().sub(a);
    const d = Math.min(toTarget.length(), (l1 + l2) * 0.999);
    const axis = toTarget.normalize();
    const along = (l1 * l1 - l2 * l2 + d * d) / (2 * d);
    const height = Math.sqrt(Math.max(l1 * l1 - along * along, 0));
    const side = pole.clone().addScaledVector(axis, -pole.dot(axis)).normalize();
    const joint = a.clone().addScaledVector(axis, along).addScaledVector(side, height);
    this.aim(upper, lower, joint.clone().sub(a));
    this.aim(lower, end, a.clone().addScaledVector(axis, d).sub(joint));
  }

  /** 손바닥이 향하는 쪽 (지금 자세 기준). */
  palmNormal(side: Side): THREE.Vector3 {
    const hand = this.pos(`hand_${side}`);
    const index = this.pos(`index_01_${side}`).sub(hand), pinky = this.pos(`pinky_01_${side}`).sub(hand);
    const n = index.cross(pinky).normalize();
    return side === 'l' ? n.negate() : n;
  }

  /** 손목을 아래팔 축 둘레로 틀어 손바닥이 want 쪽을 보게 한다. */
  facePalm(side: Side, want: THREE.Vector3): void {
    const axis = this.pos(`hand_${side}`).sub(this.pos(`lowerarm_${side}`)).normalize();
    const flat = (v: THREE.Vector3) => v.clone().addScaledVector(axis, -v.dot(axis)).normalize();
    const from = flat(this.palmNormal(side)), to = flat(want);
    const angle = Math.atan2(axis.dot(from.clone().cross(to)), from.dot(to));
    this.rotateWorld(`hand_${side}`, new THREE.Quaternion().setFromAxisAngle(axis, angle));
  }

  /** 주먹을 쥔다: 벌어진 손가락을 가운뎃손가락에 나란히 모으고, 같은 축으로 말아 쥔 뒤, 엄지를 검지·중지 위로 덮는다. */
  fist(side: Side): void {
    const palm = this.palmNormal(side);
    const along = (finger: string) => {
      const d = this.pos(`${finger}_02_${side}`).sub(this.pos(`${finger}_01_${side}`));
      return d.addScaledVector(palm, -d.dot(palm)).normalize();
    };
    const middle = along('middle');
    const knuckles = middle.clone().cross(palm).normalize();
    for (const finger of FINGERS) {
      const from = along(finger);
      const spread = Math.atan2(palm.dot(from.clone().cross(middle)), from.dot(middle));
      this.rotateWorld(`${finger}_01_${side}`, new THREE.Quaternion().setFromAxisAngle(palm, spread));
      this.turn(`${finger}_01_${side}`, knuckles, 82);
      this.turn(`${finger}_02_${side}`, knuckles, 98);
      this.turn(`${finger}_03_${side}`, knuckles, 68);
    }
    // 엄지: 끝마디 관절을 말아 쥔 검지 앞 모서리에 대고, 끝마디는 검지에서 중지 쪽으로 눕힌다
    const corner = this.pos(`index_02_${side}`).addScaledVector(this.palmNormal(side), 0.016);
    this.reach(`thumb_01_${side}`, `thumb_02_${side}`, `thumb_03_${side}`, corner, middle);
    const tipNow = this.pos(`thumb_03_${side}`).sub(this.pos(`thumb_02_${side}`)).normalize();
    const across = this.pos(`middle_02_${side}`).sub(this.pos(`index_02_${side}`)).normalize();
    this.rotateWorld(`thumb_03_${side}`, new THREE.Quaternion().setFromUnitVectors(tipNow, across));
  }
}

const UP = new THREE.Vector3(0, 1, 0);
const RIGHT = new THREE.Vector3(1, 0, 0);
const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** 왼발·왼손이 앞에 나온 대기 자세. 인물은 +Z 를 보고 서 있고 왼쪽이 +X 다. 몸이 원점에 똑바로 선 상태에서 부른다. */
export function guardStance(rig: Rig): void {
  const footL = rig.pos('foot_l'), footR = rig.pos('foot_r');
  // 발바닥이 바닥에 붙어 있던 선 자세의 발 방향 — 다리를 옮긴 뒤 이 방향으로 되돌린다
  const soleL = rig.pos('ball_l').sub(footL), soleR = rig.pos('ball_r').sub(footR);
  rig.shift('pelvis', v(0, -0.07, 0.02));
  rig.turn('pelvis', UP, -24);
  rig.reach('thigh_l', 'calf_l', 'foot_l', footL.add(v(0.04, 0, 0.24)), v(0.25, 0, 1));
  rig.reach('thigh_r', 'calf_r', 'foot_r', footR.add(v(-0.10, 0, -0.26)), v(-0.5, 0, 1));
  rig.aim('foot_l', 'ball_l', soleL.applyAxisAngle(UP, THREE.MathUtils.degToRad(8)));
  rig.aim('foot_r', 'ball_r', soleR.applyAxisAngle(UP, THREE.MathUtils.degToRad(-40)));
  for (const spine of ['spine_01', 'spine_02', 'spine_03']) rig.turn(spine, RIGHT, 5);
  rig.turn('spine_03', UP, -6);
  rig.turn('neck_01', UP, 14);
  rig.turn('head', UP, 16);
  rig.turn('head', RIGHT, 7);

  const head = rig.pos('head');
  rig.turn('clavicle_l', v(0, 0, 1), 6);
  rig.turn('clavicle_r', v(0, 0, 1), -6);
  rig.reach('upperarm_l', 'lowerarm_l', 'hand_l', head.clone().add(v(0.10, -0.10, 0.34)), v(0.45, -1, -0.1));
  rig.reach('upperarm_r', 'lowerarm_r', 'hand_r', head.clone().add(v(-0.15, -0.13, 0.17)), v(-0.5, -1, -0.15));
  rig.facePalm('l', v(-1, 0, -0.35));
  rig.facePalm('r', v(1, 0, -0.35));
  rig.fist('l');
  rig.fist('r');
}

/** 1인칭으로 보이는 내 몸의 대기 자세. 두 주먹이 화면 아래쪽에 들어오게 눈 위치(eye)를 기준으로 놓는다. */
export function firstPersonGuard(rig: Rig, eye: THREE.Vector3): void {
  const footL = rig.pos('foot_l'), footR = rig.pos('foot_r');
  const soleL = rig.pos('ball_l').sub(footL), soleR = rig.pos('ball_r').sub(footR);
  rig.shift('pelvis', v(0, -0.05, 0));
  rig.reach('thigh_l', 'calf_l', 'foot_l', footL.add(v(0.03, 0, 0.16)), v(0.2, 0, 1));
  rig.reach('thigh_r', 'calf_r', 'foot_r', footR.add(v(-0.05, 0, -0.16)), v(-0.3, 0, 1));
  rig.aim('foot_l', 'ball_l', soleL);
  rig.aim('foot_r', 'ball_r', soleR.applyAxisAngle(UP, THREE.MathUtils.degToRad(-25)));
  rig.reach('upperarm_l', 'lowerarm_l', 'hand_l', eye.clone().add(v(0.16, -0.20, 0.42)), v(0.6, -1, -0.2));
  rig.reach('upperarm_r', 'lowerarm_r', 'hand_r', eye.clone().add(v(-0.19, -0.22, 0.34)), v(-0.6, -1, -0.2));
  rig.facePalm('l', v(-1, 0.1, -0.2));
  rig.facePalm('r', v(1, 0.1, -0.2));
  rig.fist('l');
  rig.fist('r');
}
