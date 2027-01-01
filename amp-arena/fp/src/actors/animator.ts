// 시뮬의 상태를 인물의 자세로 옮긴다. 자세 표는 기존 아레나의 것(client/src/game/poses.ts)을 그대로 쓴다 —
// 옆에서 본 관절 각으로 적힌 표라, 각을 손·발의 목표 위치로 바꾼 뒤 실제 뼈대를 그 위치에 맞춘다.
// 표에 없는 것 둘을 여기서 더한다: 쓰지 않는 손은 턱 앞에 올려 두고, 뻗는 팔 쪽 어깨를 앞으로 튼다.
// 맞아서 휘청이는 몸은 밀리는 쪽으로 꺾고(reel), 날아가 눕고 일어나는 몸은 사람 동작에서 옮긴 표(tumble.ts)를 쓴다.
import * as THREE from 'three/webgpu';
import { MOVES, wrapAngle } from '@amp/shared';
import type { MoveId, PState } from '@amp/shared';
import { MOVE_POSES, POSES, lerpPose, targetPose } from '../../../client/src/game/poses.ts';
import type { Pose, PoseId } from '../../../client/src/game/poses.ts';
import type { Fighter } from './fighter.ts';
import { Walk } from './gait.ts';
import type { Side } from './pose.ts';
import { newViewPose, viewPose } from './viewmoves.ts';
import { TUMBLING, Tumble } from './tumble.ts';
import { settle } from './weapons.ts';
import type { ViewPose } from './viewmoves.ts';

export interface ActorState {
  state: PState;
  /** 지금 상태에서 지난 틱. */
  t: number;
  move: MoveId | null;
  speed: number;
  grounded: boolean;
  holding: boolean;
  /** 이 동작에 표와 다른 [준비, 타격] 자세를 쓴다 (직업마다 다른 반격기). */
  poses?: readonly [PoseId, PoseId];
  /** 긴 무기를 들었는가. 1인칭에서 쉬는 손의 자리가 달라진다. */
  long?: boolean;
  /** 맞아서 밀리는 쪽. 몸이 보는 쪽 기준으로 x 왼쪽, z 앞이고 길이는 1이다. 없으면 뒤로 밀린 것으로 본다. */
  shove?: { x: number; z: number };
  /** 경직이 풀릴 때까지 남은 틱. */
  left?: number;
}

/**
 * 1인칭 몸에 주는 시선. 두 손은 눈과 시선을 기준으로 놓는다.
 * eye 는 여기서 채워 돌려준다: 발밑에서 height 만큼 위이고, 몸을 숙이거나 내밀면 그만큼 앞으로 간다 —
 * 눈이 제자리에 있으면 숙인 몸의 목과 가슴이 화면 아래로 들어온다.
 */
export interface View {
  eye: THREE.Vector3;
  dir: THREE.Vector3;
  height: number;
  /** 동작에 따라 고개가 움직이는 각(rad). 여기서 채워 돌려준다: 끄덕임(+가 위), 돌림(+가 왼쪽), 기울임. */
  cam: { pitch: number; yaw: number; roll: number };
}

const ATTACKING: ReadonlySet<PState> = new Set<PState>(['attack', 'dashAttack', 'jumpAttack', 'special']);
/** 쓰지 않는 손을 턱 앞에 올려 두는 상태. 나머지는 표의 팔 각을 그대로 따른다. */
const HANDS_UP: ReadonlySet<PState> = new Set<PState>(['idle', 'walk', 'guard', 'attack', 'dashAttack', 'special', 'grabTry']);
/** 밖에서 볼 때 손 자리를 가슴 앞에서부터 잡는 상태. 맞으면 거기서 벌어지고, 비틀거리면 처지고, 잡히면 상대 손목을 붙든다. */
const LOOSE_HANDS: ReadonlySet<PState> = new Set<PState>(['hitstun', 'stun', 'held']);
/** 1인칭에서 두 손을 화면 기준 자리(viewmoves)에 놓는 상태. */
const VIEW_HANDS: ReadonlySet<PState> = new Set<PState>([...HANDS_UP, 'jumpAttack', 'grabbing', 'throw', 'hitstun', 'stun', 'launched', 'thrown', 'held', 'down', 'dead', 'getup', 'roll', 'jump', 'fall', 'land']);
/** 몸을 가누지 못하는 상태. 1인칭에서는 몸을 눕히거나 돌리지 않고 선 몸을 눈높이만큼 내린다 — 돌리면 팔다리가 눈앞을 지나간다. */
const LIMP: ReadonlySet<PState> = new Set<PState>(['launched', 'thrown', 'held', 'down', 'dead', 'getup', 'roll']);
const NO_WALK = { legs: 0, arms: 0 };
/** 선 자세에서 골반과 목을 잇는 선이 앞으로 기운 각(도). */
const SPINE_REST = 4;
/** 등을 대고 누웠을 때 표의 골반 높이에 더하는 몸 두께(m). */
const BACK = 0.09;
const FINGERS = ['thumb', 'index', 'middle', 'ring', 'pinky'];
const UP = new THREE.Vector3(0, 1, 0);
const rad = THREE.MathUtils.degToRad;
const smooth = (a: number, b: number, x: number) => THREE.MathUtils.smoothstep(x, a, b);

/**
 * 밖에서 보는 몸에만 쓰는 자세. 기존 아레나의 표에서 서 있는 자세, 점프, 내리꽂는 발차기를 바꾼다.
 * 서 있을 때는 다리를 앞뒤로 벌리고 무릎을 굽혀 언제든 칠 수 있게 서고, 내리꽂는 발은 앞아래로 뻗는다.
 */
const STANCE: Pose = { lean: 7, head: 2, nearArm: [12, 25], farArm: [-8, 20], nearLeg: [-13, -24], farLeg: [30, -32], lift: -0.075, lying: 0, spin: 0, reach: 0 };
const DIVE: Pose = { lean: -14, head: 14, nearArm: [-50, 35], farArm: [55, 60], nearLeg: [46, 0], farLeg: [78, -128], lift: 0.05, lying: 0, spin: 0, reach: 0.1 };
// 뛰어오를 때는 한 무릎을 당기고 팔로 균형을 잡는다. 표의 자세는 두 팔을 머리 위로 곧게 든다
const LEAP: Pose = { lean: 9, head: 2, nearArm: [-42, 70], farArm: [48, 75], nearLeg: [82, -100], farLeg: [6, -62], lift: 0.02, lying: 0, spin: 0, reach: 0 };
const DROP: Pose = { lean: 6, head: 8, nearArm: [28, 62], farArm: [44, 70], nearLeg: [42, -58], farLeg: [12, -48], lift: 0, lying: 0, spin: 0, reach: 0 };
const TUCK: Pose = { lean: 16, head: 4, nearArm: [-30, 60], farArm: [40, 80], nearLeg: [95, -120], farLeg: [70, -125], lift: 0.05, lying: 0, spin: 0, reach: 0 };
/** 맞은 순간 몸통이 밀리는 쪽으로 꺾이는 각(도), 몸통이 틀어지는 각(도), 고개가 더 젖혀지는 각(도), 골반이 밀리는 거리(m). */
const REEL = { lean: 36, side: 24, twist: 20, head: 26, slide: 0.12 };

/** 휘청이는 정도. 몸통과 고개는 맞는 순간 가장 크게 꺾이고 고개가 먼저 돌아온다. */
interface Reel { body: number; head: number; x: number; z: number }
function reeling(s: ActorState): Reel | null {
  if (s.state !== 'hitstun') return null;
  // 경직이 길면 조금 꺾인 채로 버티다가 풀리기 직전에 바로 선다
  const hold = smooth(0, 9, s.left ?? 0);
  return { body: Math.max(Math.exp(-s.t / 9), 0.34 * hold), head: Math.max(Math.exp(-s.t / 5), 0.2 * hold), x: s.shove?.x ?? 0, z: s.shove?.z ?? -1 };
}

function outsidePose(s: ActorState, base: Pose): Pose {
  const reel = reeling(s);
  if (reel) return { ...STANCE, lean: STANCE.lean + REEL.lean * reel.z * reel.body, head: STANCE.head - REEL.head * reel.z * reel.head, lift: STANCE.lift - 0.04 * reel.body, reach: REEL.slide * reel.z * reel.body };
  if (s.state === 'stun') return { ...STANCE, lean: 9 + Math.sin(s.t * 0.11) * 7, head: -26, lift: STANCE.lift - 0.03 };
  if (s.state === 'held') return { ...STANCE, lean: -8, head: 14, nearLeg: [16, -46], farLeg: [28, -58], lift: 0.12 };
  if (s.state === 'jumpAttack' && s.move === 'divekick') return DIVE;
  // 날아차기는 공중에 잠깐 웅크렸다가 다리를 뻗는다
  if (s.state === 'jumpAttack' && s.move === 'jumpKick') return s.t < MOVES.jumpKick.startup - 1 ? TUCK : DIVE;
  if (s.state === 'jump' && !s.holding) return LEAP;
  if (s.state === 'fall' && !s.holding) return DROP;
  if (s.state === 'land' && !s.holding) return lerpPose(POSES.land, STANCE, (s.t - 3) / 6);
  // 가볍게 위아래로 뛰는 발놀림
  if (s.state === 'idle' && !s.holding) return { ...STANCE, lift: STANCE.lift + Math.abs(Math.sin(s.t * 0.14)) * 0.028, lean: STANCE.lean + Math.sin(s.t * 0.14) * 1.2 };
  return base;
}

export class Animator {
  private pose: Pose | null = null;
  private readonly fists: { bone: THREE.Bone; q: THREE.Quaternion }[] = [];
  private readonly limb: Record<string, number> = {};
  private readonly sole: Record<Side, THREE.Vector3>;
  private readonly model: THREE.Object3D;
  private readonly fwd = new THREE.Vector3();
  private readonly left = new THREE.Vector3();
  private readonly fighter: Fighter;
  private readonly want = newViewPose();
  private readonly seen = newViewPose();
  private snapNext = false;
  private readonly walk: Walk;
  private readonly tumble = new Tumble();
  private readonly leg: number;
  private readonly arm: number;
  /** 앞 프레임에 온몸을 표의 동작으로 움직였는가. 바뀌는 순간의 자세에서 fade 초에 걸쳐 넘어간다. */
  private tumbled = false;
  private stood = true;
  private fade = 0;
  private fadeFor = 1;
  private readonly from = { at: new THREE.Vector3(), tip: 0, turn: 0 };
  /** 날아가는 동안 등이 밀리는 쪽을 보게 돌린 각(rad). */
  private turn = 0;
  private lastState: PState = 'idle';
  private lastT = 0;
  /** 연달아 맞을 때 몸통이 트는 쪽. 한 대마다 바뀐다. */
  private twistSide = 1;
  /** 다리와 윗몸이 걸음을 따르는 정도 0~1. 움직이며 칠 때는 다리만 걷는다. */
  private legs = 0;
  private arms = 0;
  /** 쉬는 손을 올린 정도 0~1. 서 있을 때는 가슴 앞, 치거나 막을 때는 턱 앞이다. */
  private raised = 0;
  /** 선 자세에서 바닥부터 발목까지, 바닥부터 발볼까지의 높이(m). */
  private readonly heel: number;
  private readonly tread: number;

  /** 다음 프레임에는 부드럽게 넘기지 않고 목표 자세를 바로 잡는다 (맞은 순간). */
  snap(): void { this.snapNext = true; }

  constructor(fighter: Fighter) {
    this.fighter = fighter;
    const rig = fighter.rig;
    this.model = fighter.group.children[0]!;
    const span = (a: string, b: string) => rig.pos(a).distanceTo(rig.pos(b));
    for (const s of ['l', 'r'] as Side[]) {
      this.limb[`arm1_${s}`] = span(`upperarm_${s}`, `lowerarm_${s}`);
      this.limb[`arm2_${s}`] = span(`lowerarm_${s}`, `hand_${s}`);
      this.limb[`leg1_${s}`] = span(`thigh_${s}`, `calf_${s}`);
      this.limb[`leg2_${s}`] = span(`calf_${s}`, `foot_${s}`);
    }
    this.leg = this.limb.leg1_l! + this.limb.leg2_l!;
    this.arm = this.limb.arm1_l! + this.limb.arm2_l!;
    this.walk = new Walk(this.leg);
    this.heel = rig.pos('foot_l').y;
    this.tread = rig.pos('ball_l').y;
    // 선 자세의 발바닥 방향 (인물 기준). 다리를 옮긴 뒤 발을 이 방향으로 되돌려 바닥에 붙인다
    this.sole = { l: rig.pos('ball_l').sub(rig.pos('foot_l')), r: rig.pos('ball_r').sub(rig.pos('foot_r')) };
    // 주먹 쥔 손가락은 손목 기준 회전이라 한 번 만들어 두고 매 프레임 복사한다
    rig.fist('l');
    rig.fist('r');
    for (const s of ['l', 'r']) {
      for (const finger of FINGERS) {
        for (const joint of ['01', '02', '03']) {
          const bone = rig.bone(`${finger}_${joint}_${s}`);
          this.fists.push({ bone, q: bone.quaternion.clone() });
        }
      }
    }
    rig.reset();
  }

  /** 각(도, 똑바로 아래가 0, 앞이 양수) → 방향. */
  private aimed(deg: number, out: THREE.Vector3): THREE.Vector3 {
    const a = rad(deg);
    return out.copy(UP).multiplyScalar(-Math.cos(a)).addScaledVector(this.fwd, Math.sin(a));
  }

  /** 걸음을 진행하고, 다리와 윗몸이 걸음을 얼마나 따르는지 돌려준다. */
  private stride(dt: number, s: ActorState, yaw: number): { legs: number; arms: number } {
    this.walk.advance(dt, this.fighter.group.position, yaw);
    const moving = s.grounded ? smooth(0.4, 1.4, this.walk.speed) : 0;
    const walking = s.state === 'walk' || s.state === 'run';
    // 움직이며 치는 동안에도 다리는 걷는다. 발로 차는 동작은 빼고
    const punching = s.state === 'attack' && POSES[(s.poses ?? MOVE_POSES[s.move ?? 'jab'])[1]].nearLeg[0] < 60;
    const k = 1 - Math.exp(-(s.grounded ? 16 : 30) * dt);
    this.legs += ((walking || punching ? moving : 0) - this.legs) * k;
    // 상대를 보며 옆이나 뒤로 걸을 때는 팔을 흔들지 않고 손을 올려 둔다
    const ahead = this.walk.backward ? 0 : 1 - smooth(0.5, 1, Math.abs(this.walk.course));
    this.arms += ((walking && !s.holding ? moving * ahead : 0) - this.arms) * k;
    if (this.legs < 0.01) this.legs = 0;
    if (this.arms < 0.01) this.arms = 0;
    return { legs: this.legs, arms: this.arms };
  }

  /** 자세를 만드는 방법이 바뀌는 순간, 지금 몸을 기억해 두고 seconds 에 걸쳐 새 자세로 넘어간다. */
  private crossfade(seconds: number): void {
    this.fighter.rig.keep();
    this.from.at.copy(this.model.position); this.from.tip = this.model.rotation.x; this.from.turn = this.model.rotation.y;
    this.fade = this.fadeFor = seconds;
  }

  private finishFade(dt: number): void {
    if (this.fade <= 0) return;
    this.fade -= dt;
    const k = smooth(0, 1, 1 - Math.max(0, this.fade) / this.fadeFor);
    this.fighter.rig.blend(k);
    this.model.position.lerpVectors(this.from.at, this.model.position.clone(), k);
    // 구르다 만 각은 이어받지 않는다. 한 바퀴를 되감는 것처럼 보인다
    if (Math.abs(this.from.tip) < 1) this.model.rotation.x = THREE.MathUtils.lerp(this.from.tip, this.model.rotation.x, k);
    this.model.rotation.y = THREE.MathUtils.lerp(this.from.turn, this.model.rotation.y, k);
    this.fighter.group.updateWorldMatrix(true, true);
  }

  /** 온몸을 표의 동작으로 움직인다: 날아가고, 눕고, 일어난다. */
  private fall(dt: number, s: ActorState): void {
    const { rig, group } = this.fighter, f = this.tumble;
    f.pose(s.state, s.t, this.stood);
    // 표의 동작은 뒤로 넘어간다. 옆이나 뒤에서 맞았으면 몸을 돌려 등이 밀리는 쪽을 보게 한다
    const upright = s.state === 'getup' || s.state === 'roll';
    const want = upright ? 0 : Math.atan2(-(s.shove?.x ?? 0), -(s.shove?.z ?? -1));
    this.turn += wrapAngle(want - this.turn) * (1 - Math.exp(-(upright ? 12 : 26) * dt));
    rig.reset();
    for (const fist of this.fists) fist.bone.quaternion.copy(fist.q);
    const yaw = group.rotation.y + this.turn, ground = group.position.y;
    const fwd = this.fwd.set(Math.sin(yaw), 0, Math.cos(yaw)), left = this.left.set(Math.cos(yaw), 0, -Math.sin(yaw));
    const turned = (p: THREE.Vector3) => new THREE.Vector3().addScaledVector(left, p.x).addScaledVector(UP, p.y).addScaledVector(fwd, p.z);
    // 누우면 골반 뼈가 등 두께만큼 바닥에서 떠 있다
    const lift = f.sink + BACK * smooth(35, 85, Math.abs(wrapAngle(rad(f.tilt))) * 57.3);
    this.model.rotation.set(0, this.turn, 0);
    this.model.position.set(0, 0, 0).addScaledVector(UP, f.pelvis.y * this.leg + lift);
    this.model.position.x = (f.pelvis.x * Math.cos(this.turn) + f.pelvis.z * Math.sin(this.turn)) * this.leg;
    this.model.position.z = (f.pelvis.z * Math.cos(this.turn) - f.pelvis.x * Math.sin(this.turn)) * this.leg;
    group.updateWorldMatrix(true, true);
    rig.turn('pelvis', left, f.tilt);
    // 등을 굽혀 골반에서 목까지의 방향을 맞춘다
    for (let i = 0; i < 3; i++) {
      const now = rig.pos('neck_01').sub(rig.pos('pelvis'));
      const bend = THREE.MathUtils.radToDeg(wrapAngle(Math.atan2(f.spine.z, f.spine.y) - Math.atan2(now.dot(fwd), now.y)));
      for (const spine of ['spine_01', 'spine_02', 'spine_03']) rig.turn(spine, left, bend / 2.4);
    }
    const neck = rig.pos('neck_01');
    for (const side of ['l', 'r'] as Side[]) {
      const [wrist, elbow] = f.arms[side];
      const hand = turned(wrist).multiplyScalar(this.arm).add(neck);
      hand.y = Math.max(hand.y, ground + 0.06);
      rig.reach(`upperarm_${side}`, `lowerarm_${side}`, `hand_${side}`, hand, turned(elbow));
      const [ankle, knee, toe] = f.legs[side];
      const foot = turned(ankle).multiplyScalar(this.leg).add(group.position);
      foot.y = Math.max(foot.y + this.heel + lift, ground + 0.07);
      rig.reach(`thigh_${side}`, `calf_${side}`, `foot_${side}`, foot, turned(knee));
      rig.aim(`foot_${side}`, `ball_${side}`, turned(toe));
    }
    // 누운 머리는 뒤통수가 바닥에 묻히지 않게 턱을 당긴다
    rig.turn('head', left, 16 * smooth(40, 90, s.state === 'roll' ? 0 : -f.tilt));
    this.pose = null;
  }

  update(dt: number, s: ActorState, view?: View): void {
    const { rig, group } = this.fighter;
    if (s.state === 'hitstun' && (this.lastState !== 'hitstun' || s.t < this.lastT)) this.twistSide = -this.twistSide;
    const tumbling = !view && TUMBLING.has(s.state);
    if (tumbling && s.state === 'dead' && this.lastState !== 'dead') this.stood = !TUMBLING.has(this.lastState);
    if (tumbling !== this.tumbled) this.crossfade(tumbling ? 0.07 : 0.14);
    else if (tumbling && s.state !== this.lastState) this.crossfade(s.state === 'down' ? 0.1 : 0.14);
    this.tumbled = tumbling;
    this.lastState = s.state; this.lastT = s.t;
    if (tumbling) {
      this.fall(dt, s);
      this.finishFade(dt);
      settle(this.fighter, group.rotation.y, dt);
      return;
    }
    this.turn = 0;
    this.model.rotation.y = 0;
    const limp = !!view && LIMP.has(s.state);
    const table = limp ? targetPose('idle', s.t, null, 0, true) : targetPose(s.state, s.t, s.move, s.speed, s.grounded, s.holding, s.poses);
    const target = view ? table : outsidePose(s, table);
    const reel = view ? null : reeling(s);
    const attacking = ATTACKING.has(s.state);
    let k = 1 - Math.exp(-22 * dt);
    let striking = false;
    if (attacking) {
      const m = MOVES[s.move ?? 'jab'];
      // 타격이 닿는 구간에는 뻗은 자세를 그대로 보여 준다
      striking = s.t >= m.startup && s.t < m.startup + m.active;
      k = striking ? 1 : Math.min(1, k * 3);
    }
    if (this.snapNext) { k = 1; this.snapNext = false; }
    // 1인칭: 두 손·차는 발·고개의 자리
    let seen: ViewPose | null = null;
    if (view) {
      const want = viewPose(s.state, s.t, s.move, s.holding, s.long === true, this.want, s.poses);
      const kk = striking ? 1 : 1 - Math.exp(-38 * dt);
      seen = this.seen;
      for (let i = 0; i < 3; i++) { seen.r[i]! += (want.r[i]! - seen.r[i]!) * kk; seen.l[i]! += (want.l[i]! - seen.l[i]!) * kk; }
      // 발은 차기 시작할 때 엉뚱한 데서 날아오지 않게 자리를 바로 잡는다
      if (seen.kick < 0.02) seen.foot = [...want.foot];
      else for (let i = 0; i < 3; i++) seen.foot[i]! += (want.foot[i]! - seen.foot[i]!) * kk;
      seen.kick += (want.kick - seen.kick) * kk;
      seen.pitch += (want.pitch - seen.pitch) * kk; seen.yaw += (want.yaw - seen.yaw) * kk; seen.roll += (want.roll - seen.roll) * kk;
      seen.push += (want.push - seen.push) * kk;
    }
    const pose = this.pose ? lerpPose(this.pose, target, k) : target;
    pose.spin = target.spin;
    this.pose = pose;

    rig.reset();
    for (const f of this.fists) f.bone.quaternion.copy(f.q);
    const lying = pose.lying > 45;
    // 1인칭 몸은 눈높이가 내려간 만큼 같이 내린다. 그대로 두면 카메라가 가슴 안에 들어간다
    const sink = view ? view.height - this.fighter.eye.y : 0;
    const yaw = group.rotation.y;
    const { legs, arms } = view ? NO_WALK : this.stride(dt, s, yaw);
    const step = this.walk.step;
    // 도는 동안에는 골반이 안쪽으로, 발이 바깥쪽으로 나간다
    const tilt = this.walk.bank * legs;
    const mix = THREE.MathUtils.lerp;
    this.model.position.set(mix(0, step.pelvis.x, legs) + tilt * 0.4, mix(pose.lift, step.pelvis.y, legs) + (lying ? 0.05 : 0) + sink, lying ? -0.2 : mix(pose.reach, step.pelvis.z, legs * arms));
    if (reel) this.model.position.x += REEL.slide * reel.x * reel.body;
    this.model.rotation.x = 0;
    group.updateWorldMatrix(true, true);

    const fwd = this.fwd.set(Math.sin(yaw), 0, Math.cos(yaw));
    const left = this.left.set(Math.cos(yaw), 0, -Math.sin(yaw));
    const ground = group.position.y;
    // 1인칭에서 발을 쓰는 동안에는 몸을 숙이지 않는다. 숙이면 눈이 골반보다 한참 앞으로 나가 다리가 화면에 들어오지 못한다
    const leanDeg = seen ? pose.lean * (1 - seen.kick) : mix(pose.lean, THREE.MathUtils.radToDeg(Math.atan2(step.spine.z, step.spine.y)) - SPINE_REST, arms);
    if (view) {
      const lean = rad(leanDeg);
      view.eye.copy(group.position).addScaledVector(UP, view.height + pose.lift - (1 - Math.cos(lean)) * 0.7)
        .addScaledVector(fwd, 0.09 + Math.sin(lean) * 0.7 + (lying ? 0 : pose.reach) + (seen?.push ?? 0));
      view.cam.pitch = rad(seen?.pitch ?? 0); view.cam.yaw = rad(seen?.yaw ?? 0); view.cam.roll = rad(seen?.roll ?? 0);
    }

    // 팔이 얼마나 뻗었나 (0~1): 위팔이 앞으로 들리고 팔꿈치가 펴졌을 때 1
    const reachOf = (arm: readonly [number, number]) => smooth(35, 75, pose.lean + arm[0]) * (1 - smooth(30, 100, Math.abs(arm[1])));
    const loose = !view && LOOSE_HANDS.has(s.state);
    const handsUp = HANDS_UP.has(s.state) || loose;
    const viewHands = !!seen && VIEW_HANDS.has(s.state);
    // 1인칭은 손이 앞으로 나간 거리로 뻗은 정도를 잰다
    const extR = viewHands ? smooth(0.45, 0.9, seen!.r[2]) : handsUp ? reachOf(pose.nearArm) : 0;
    const extL = viewHands ? smooth(0.45, 0.9, seen!.l[2]) : handsUp ? reachOf(pose.farArm) : 0;
    this.raised += ((attacking || s.state === 'guard' || s.state === 'grabTry' ? 1 : 0) - this.raised) * (1 - Math.exp(-26 * dt));

    // 몸통: 앞으로 숙이고, 뻗는 팔 쪽 어깨를 앞으로 튼다
    // 골반은 가는 쪽으로 반쯤 돌고, 허리가 그만큼 되돌려 가슴은 보는 쪽에 남는다
    const course = this.walk.course * legs, hipTurn = THREE.MathUtils.radToDeg(course) * 0.55;
    if (legs > 0) { rig.turn('pelvis', UP, step.hips * legs + hipTurn); rig.turn('spine_01', UP, -hipTurn); }
    // 왼쪽으로 기우는 각(도)
    const sway = THREE.MathUtils.radToDeg(tilt + Math.atan2(step.spine.x, step.spine.y) * arms);
    for (const spine of ['spine_01', 'spine_02', 'spine_03']) {
      rig.turn(spine, left, leanDeg / 3);
      if (legs > 0) rig.turn(spine, fwd, -sway / 3);
      if (reel) rig.turn(spine, fwd, (-REEL.side * reel.x * reel.body) / 3);
      else if (loose && s.state === 'stun') rig.turn(spine, fwd, Math.cos(s.t * 0.11) * 2.2);
    }
    const twist = (extR - extL) * 24 + (step.chest - step.hips) * arms + (reel ? REEL.twist * this.twistSide * reel.body : 0);
    rig.turn('spine_02', UP, twist / 2);
    rig.turn('spine_03', UP, twist / 2);
    if (!view) {
      rig.turn('neck_01', UP, -twist * 0.5);
      rig.turn('head', UP, -twist * 0.5);
      rig.turn('head', left, mix(-pose.head * 0.5, -leanDeg * 0.55, arms));
      if (legs > 0) rig.turn('head', fwd, sway * 0.6);
    }

    const head = rig.pos('head');
    const neck = rig.pos('neck_01');
    /** 인물 기준 자리(x 왼쪽, y 위, z 앞)를 월드 방향으로 옮긴다. */
    const turned = (p: THREE.Vector3) => new THREE.Vector3().addScaledVector(left, p.x).addScaledVector(UP, p.y).addScaledVector(fwd, p.z);
    /** 다리의 자리는 가는 쪽을 앞으로 친다. */
    const strideTurned = (p: THREE.Vector3) => turned(p).applyAxisAngle(UP, course);
    // 고개가 움직인 뒤의 화면 방향. 손과 발의 자리는 이 방향을 기준으로 놓아야 화면에서 적은 자리에 보인다
    let viewDir: THREE.Vector3 | null = null, viewRight: THREE.Vector3 | null = null, viewUp: THREE.Vector3 | null = null;
    if (view) {
      const y = Math.atan2(view.dir.x, view.dir.z) + view.cam.yaw, p = Math.asin(THREE.MathUtils.clamp(view.dir.y, -1, 1)) + view.cam.pitch;
      viewDir = new THREE.Vector3(Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p));
      viewRight = new THREE.Vector3().crossVectors(viewDir, UP).normalize();
      viewUp = new THREE.Vector3().crossVectors(viewRight, viewDir);
    }
    const spotAt = (spot: readonly number[]) => view!.eye.clone().addScaledVector(viewRight!, spot[0]!).addScaledVector(viewUp!, spot[1]!).addScaledVector(viewDir!, spot[2]!);
    const a = new THREE.Vector3(), b = new THREE.Vector3();
    const both: [Side, readonly [number, number], number][] = [['r', pose.nearArm, extR], ['l', pose.farArm, extL]];
    for (const [side, arm, ext] of both) {
      const out = side === 'l' ? 1 : -1; // 몸 바깥쪽이 왼쪽(+)인가
      const shoulder = rig.pos(`upperarm_${side}`);
      const elbowDir = this.aimed(pose.lean + arm[0], a).clone();
      const wrist = shoulder.clone().addScaledVector(elbowDir, this.limb[`arm1_${side}`]!)
        .addScaledVector(this.aimed(pose.lean + arm[0] + arm[1], b), this.limb[`arm2_${side}`]!);
      const pole = elbowDir.clone().addScaledVector(left, out * 0.25);
      let hand = wrist;
      if (viewHands) {
        // 1인칭: 화면 기준으로 적어 둔 자리에 손을 놓는다. 팔꿈치는 아래 바깥으로 꺾인다
        hand = spotAt(side === 'r' ? seen!.r : seen!.l);
        pole.set(0, 0, 0).addScaledVector(left, out * 0.5).addScaledVector(UP, -1).addScaledVector(fwd, -0.15);
        // 팔꿈치로 칠 때는 팔뚝이 눈앞을 가로지른다
        if (s.move === 'airElbow' && s.state === 'jumpAttack' && side === 'r') pole.set(0, 0, 0).addScaledVector(left, out).addScaledVector(UP, 0.15);
      } else if (handsUp && !view) {
        // 뻗는 주먹은 몸 가운데 선으로 모은다. 서 있을 때 손까지 턱 앞에 두면 뒤에서 보기에 머리를 감싼 것 같고 든 것도 가린다
        const guard = s.state === 'guard' ? 0.08 : 0;
        const rest = head.clone().addScaledVector(left, out * (0.11 - guard * 0.4)).addScaledVector(UP, -0.11 + guard).addScaledVector(fwd, (side === 'l' ? 0.31 : 0.19) - guard);
        const strike = wrist.clone().addScaledVector(left, -left.dot(wrist.clone().sub(head)) * 0.75);
        const low = (1 - this.raised) * (1 - ext);
        rest.addScaledVector(left, out * 0.13 * low).addScaledVector(UP, -(side === 'l' ? 0.2 : 0.27) * low).addScaledVector(fwd, 0.05 * low);
        if (loose) {
          const open = s.state === 'held' ? { out: -0.1, up: 0.2, on: 0.12 } : s.state === 'stun' ? { out: 0.05, up: -0.36, on: -0.12 } : null;
          if (open) rest.addScaledVector(left, out * open.out).addScaledVector(UP, open.up).addScaledVector(fwd, open.on);
          // 몸통이 밀려나는 동안 두 손은 제자리에 남으려고 해서, 몸에서 보면 밀리는 반대쪽으로 벌어진다
          if (reel) rest.addScaledVector(left, (out * 0.17 - reel.x * 0.16) * reel.body).addScaledVector(UP, (side === 'l' ? -0.02 : -0.1) * reel.body).addScaledVector(fwd, -reel.z * 0.2 * reel.body);
        }
        hand = rest.lerp(strike, ext);
        pole.lerp(new THREE.Vector3().addScaledVector(left, out * 0.5).addScaledVector(UP, -1).addScaledVector(fwd, -0.15), 1 - ext);
      }
      if (arms > 0) {
        const [wrist2, elbow] = step.arms[side];
        hand = hand.clone().lerp(turned(wrist2).multiplyScalar(this.limb[`arm1_${side}`]! + this.limb[`arm2_${side}`]!).add(neck), arms);
        pole.normalize().lerp(turned(elbow), arms);
      }
      rig.reach(`upperarm_${side}`, `lowerarm_${side}`, `hand_${side}`, hand, pole);
      if (handsUp || viewHands || arms > 0.5) rig.facePalm(side, ext > 0.5 ? new THREE.Vector3(0, -1, 0) : left.clone().multiplyScalar(-out).addScaledVector(fwd, -0.3));
    }

    const feet: [Side, readonly [number, number]][] = [['r', pose.nearLeg], ['l', pose.farLeg]];
    for (const [side, leg] of feet) {
      const out = side === 'l' ? 1 : -1;
      const hip = rig.pos(`thigh_${side}`);
      const ankle = hip.clone().addScaledVector(this.aimed(leg[0], a), this.limb[`leg1_${side}`]!)
        .addScaledVector(this.aimed(leg[0] + leg[1], b), this.limb[`leg2_${side}`]!);
      // 1인칭: 차는 발은 화면에 들어오는 자리로 옮긴다. 자세 표대로면 다리가 화면 아래로 벗어난다
      const kick = seen && side === 'r' ? seen.kick : 0;
      if (kick > 0.01) ankle.lerp(spotAt(seen!.foot), kick);
      const floor = ground + 0.07;
      const lifted = ankle.y - floor;
      if (lifted < 0 && kick < 0.3) ankle.y = floor;
      const knee = fwd.clone().addScaledVector(left, out * 0.18);
      if (kick > 0.01) knee.lerp(new THREE.Vector3().addScaledVector(fwd, 0.5).addScaledVector(UP, 0.9).addScaledVector(left, out * 0.35), kick);
      const [stepAnkle, stepKnee, stepToe] = step.legs[side];
      const toe = strideTurned(stepToe), length = this.sole[side].length();
      if (legs > 0) {
        const at = strideTurned(stepAnkle).add(group.position).addScaledVector(left, -tilt * 0.4);
        // 발목은 적힌 높이에 두되 발볼이 바닥 아래로 들어가지 않게 한다
        at.y = Math.max(at.y + this.heel, ground + this.tread - toe.y * length);
        ankle.lerp(at, legs);
        knee.normalize().lerp(strideTurned(stepKnee), legs);
      }
      rig.reach(`thigh_${side}`, `calf_${side}`, `foot_${side}`, ankle, knee);
      // 발: 바닥 가까이에서는 발바닥을 바닥에 붙이고, 높이 들린 발(차기)은 정강이를 따라 편다
      const flat = this.sole[side].clone().applyAxisAngle(UP, yaw);
      const shin = kick > 0.01 ? rig.pos(`foot_${side}`).sub(rig.pos(`calf_${side}`)).normalize() : this.aimed(leg[0] + leg[1], b).clone();
      const point = flat.clone().normalize().lerp(shin, Math.max(smooth(0.25, 0.6, lifted) * 0.7, kick * 0.55));
      rig.aim(`foot_${side}`, `ball_${side}`, legs > 0 ? point.normalize().lerp(toe, legs) : point);
      if (legs > 0) {
        // 뒤꿈치를 든 채 디딘 발은 발가락이 바닥에 남아 꺾인다
        const low = legs * (1 - smooth(0.02, 0.1, rig.pos(`ball_${side}`).y - ground - this.tread));
        const bend = THREE.MathUtils.radToDeg(Math.asin(THREE.MathUtils.clamp(flat.y / length, -1, 1)) - Math.asin(THREE.MathUtils.clamp(toe.y, -1, 1)));
        if (low > 0 && bend > 0) rig.turn(`ball_${side}`, left, -bend * low);
      }
    }

    // 눕힘은 뒤로 넘어가는 쪽, 구르기는 앞으로 도는 쪽이다
    this.model.rotation.x = rad(pose.spin - pose.lying);
    this.finishFade(dt);
    settle(this.fighter, yaw, dt);
  }
}
