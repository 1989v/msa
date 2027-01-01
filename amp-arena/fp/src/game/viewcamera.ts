// 1인칭 카메라. 눈 위치와 시선을 받아 놓고, 속도감을 내는 움직임을 더한다:
// 달릴 때 넓어지는 시야각, 걸음 출렁임, 옆걸음 기울임, 착지 때 내려앉기, 타격 흔들림.
import * as THREE from 'three/webgpu';
import { feel } from './feel.ts';

export interface ViewState {
  eye: THREE.Vector3;
  yaw: number;
  /** 고개가 젖혀진 각. 넘어졌을 때만 0 이 아니다. */
  pitch: number;
  /** 수평 속도(m/s). */
  speed: number;
  /** 최고 달리기 속도에 대한 비율 0~1. */
  runAmount: number;
  onGround: boolean;
  /** 옆걸음 -1~1. */
  strafe: number;
  /** 동작에 따라 고개가 움직이는 각(rad): 끄덕임(+가 위), 돌림(+가 왼쪽), 기울임. */
  lean: { pitch: number; yaw: number; roll: number };
  /** 기본 시야각을 바꿔 쓸 때(뒤에서 보는 시점). */
  fov?: number;
}

export class ViewCamera {
  private fovNow = feel.fov;
  private kick = 0;
  private shakeAmount = 0;
  private dip = 0;
  private stride = 0;
  private rollNow = 0;
  private time = 0;
  private zoom = 0;
  private readonly knock = { pitch: 0, yaw: 0, roll: 0 };
  readonly camera: THREE.PerspectiveCamera;

  constructor(camera: THREE.PerspectiveCamera) {
    this.camera = camera;
    camera.rotation.order = 'YXZ';
  }

  /** 순간적으로 시야각을 넓힌다 (대시 공격, 강타). amount 1 이 feel.fovKick 전부. */
  punch(amount = 1): void { this.kick = Math.max(this.kick, amount); }
  /** 화면을 흔든다. amount 1 이 feel.shake 전부. */
  shake(amount = 1): void { this.shakeAmount = Math.max(this.shakeAmount, amount); }
  /** 내 공격이 닿았다: 시야를 순간 조인다. amount 1 이 feel.hitZoom 전부. */
  impact(amount = 1): void { this.zoom = Math.max(this.zoom, amount); }
  /** 맞았다: 고개가 밀렸다가 돌아온다(도). */
  jolt(pitch: number, yaw: number, roll: number): void { this.knock.pitch += pitch; this.knock.yaw += yaw; this.knock.roll += roll; }
  /** 착지. impact 는 떨어진 속도(m/s). */
  land(impact: number): void { this.dip = Math.min(1, impact / 9); }

  update(dt: number, view: ViewState): void {
    const camera = this.camera;
    const ease = (rate: number) => 1 - Math.exp(-rate * dt);
    this.time += dt;

    const wantFov = (view.fov ?? feel.fov) + feel.fovRun * view.runAmount + feel.fovKick * this.kick;
    this.fovNow += (wantFov - this.fovNow) * ease(12);
    this.kick *= Math.exp(-7 * dt);
    const fov = this.fovNow - feel.hitZoom * this.zoom;
    this.zoom *= Math.exp(-16 * dt);
    if (Math.abs(camera.fov - fov) > 0.01) { camera.fov = fov; camera.updateProjectionMatrix(); }

    // 걸음: 속도에 비례해 빨라지는 출렁임. 공중에서는 멈춘다
    if (view.onGround && view.speed > 0.5) this.stride += dt * (5.5 + view.speed * 1.35);
    const bobScale = view.onGround ? Math.min(1, view.speed / 4) : 0;
    const bobY = Math.sin(this.stride * 2) * feel.bob * bobScale;
    const bobX = Math.cos(this.stride) * feel.bob * 0.6 * bobScale;
    this.dip *= Math.exp(-9 * dt);

    camera.position.copy(view.eye);
    camera.position.y += bobY - this.dip * feel.landDip;
    // 옆으로 흔들리는 몫은 시선의 오른쪽 방향으로 준다
    camera.position.x += -Math.cos(view.yaw) * bobX;
    camera.position.z += Math.sin(view.yaw) * bobX;

    this.rollNow += (-view.strafe * THREE.MathUtils.degToRad(feel.roll) * Math.min(1, view.speed / 4) - this.rollNow) * ease(9);
    const shake = THREE.MathUtils.degToRad(feel.shake) * this.shakeAmount;
    this.shakeAmount *= Math.exp(-11 * dt);
    // three 카메라는 -z 를 본다. 시뮬의 정면 (sin yaw, cos yaw) 에 맞추려면 반 바퀴를 더한다
    const knock = this.knock, deg = THREE.MathUtils.degToRad(1), back = Math.exp(-9 * dt);
    camera.rotation.set(
      view.pitch + view.lean.pitch + knock.pitch * deg + shake * Math.sin(this.time * 61 + 1.3),
      view.yaw + Math.PI + view.lean.yaw + knock.yaw * deg + shake * Math.sin(this.time * 53),
      this.rollNow + view.lean.roll + knock.roll * deg + shake * 0.6 * Math.sin(this.time * 47 + 0.7),
    );
    knock.pitch *= back; knock.yaw *= back; knock.roll *= back;
  }
}
