// 악세서리마다 다른 효과. 휘두르는 궤적, 맞힌 자리, 기술의 장면, 탄의 꼬리, 상대에게 걸린 상태를 여기서 정한다.
// 낱낱의 효과는 fx.ts 에 있고, 이 파일은 무엇을 언제 어디에 그릴지만 고른다.
import * as THREE from 'three/webgpu';
import { ACCESSORIES, MOVES, PROJECTILE_MOVES, RULES, STYLES, TOOL_CHAIN, canCharge, isCharged, isCounter, isSuper, ownerOf, powerFull, supportHeight } from '@amp/shared';
import type { AccessoryId, MapDef, MoveId, Player, ToolKind } from '@amp/shared';
import { MOVE_POSES } from '../../../client/src/game/poses.ts';
import type { PoseId } from '../../../client/src/game/poses.ts';
import type { Fighter } from '../actors/fighter.ts';
import type { Side } from '../actors/pose.ts';
import type { FxLayer } from '../render/fxlayer.ts';
import type { Element, Fx, HitStyle, HitView } from './fx.ts';
import type { Glow } from './particles.ts';
import { Phantoms } from './phantoms.ts';
import type { Props } from './props.ts';
import { SuperFx } from './superfx.ts';

interface Look {
  /** 이 악세서리의 빛깔. 궤적·불똥·기술이 모두 이 색을 띤다. */
  color: Glow;
  /** 센 공격이 닿은 자리와 필살기에 드러나는 기운. */
  element: Element;
  hit: HitStyle;
  /** 강공과 기술이 닿았을 때. 없으면 hit 과 같다. */
  strong?: HitStyle;
  /** 궤적을 남기는 부분: 쥔 자리에서 날 쪽으로 [밑동, 끝] (m). 없으면 주먹이나 발이 남긴다. */
  edge?: [number, number];
  hands?: Side[];
}
const LOOKS: Record<AccessoryId, Look> = {
  none: { color: [1.7, 1.4, 1.0], element: 'force', hit: 'fist', strong: 'blunt' },
  greatsword: { color: [0.3, 0.95, 2.6], element: 'earth', hit: 'slash', edge: [0.34, 1.16], hands: ['r'] },
  spear: { color: [0.2, 2.1, 1.0], element: 'wind', hit: 'pierce', edge: [1.2, 1.78], hands: ['r'] },
  pistols: { color: [2.3, 1.4, 0.4], element: 'force', hit: 'blunt', strong: 'bullet', edge: [0.02, 0.22], hands: ['r', 'l'] },
  shield: { color: [0.25, 0.8, 2.9], element: 'force', hit: 'blunt', strong: 'crush' },
  rocket: { color: [3.0, 1.1, 0.15], element: 'fire', hit: 'fire' },
  knuckle: { color: [2.7, 1.6, 0.15], element: 'thunder', hit: 'fist', strong: 'blunt' },
  chain: { color: [1.3, 1.5, 2.0], element: 'ice', hit: 'metal', edge: [0.9, 1.5], hands: ['r'] },
  claw: { color: [1.3, 0.35, 2.9], element: 'shadow', hit: 'claw', edge: [0.15, 0.47], hands: ['r', 'l'] },
  anchor: { color: [0.1, 1.5, 1.7], element: 'ice', hit: 'crush', edge: [0.42, 0.9], hands: ['r'] },
  dagger: { color: [0.75, 2.4, 0.2], element: 'shadow', hit: 'slash', edge: [0.05, 0.39], hands: ['r', 'l'] },
  chakram: { color: [0.15, 1.9, 2.8], element: 'wind', hit: 'slash', edge: [0.02, 0.4], hands: ['r'] },
  hammer: { color: [2.8, 1.35, 0.12], element: 'earth', hit: 'crush', edge: [0.52, 0.98], hands: ['r'] },
  cannon: { color: [3.0, 1.4, 0.3], element: 'fire', hit: 'fire' },
  staff: { color: [2.2, 1.9, 0.4], element: 'wind', hit: 'blunt', edge: [0.7, 1.32], hands: ['r'] },
  nunchaku: { color: [2.6, 0.5, 1.8], element: 'thunder', hit: 'blunt', edge: [0.25, 0.65], hands: ['r'] },
};
/** 주운 물건을 휘두르거나 쏠 때. */
const TOOL_LOOKS: Partial<Record<ToolKind, Look>> = {
  bat: { color: [1.8, 1.5, 1.0], element: 'force', hit: 'blunt', edge: [0.3, 0.78], hands: ['r'] },
  sledge: { color: [2.3, 1.6, 0.8], element: 'earth', hit: 'crush', edge: [0.5, 0.95], hands: ['r'] },
  pistol: { color: [2.3, 1.7, 0.8], element: 'force', hit: 'bullet' },
};

/** 바닥을 내리찍는 동작과 그 세기. 범위는 규칙의 맞는 거리에서 나온다. */
const SLAMS: Partial<Record<MoveId, number>> = { gsSlam: 1, hmDrop: 0.45, hmQuake: 0.75, hmShock: 1, anCrush: 0.45, anQuake: 0.75, anDrop: 0.85, quake: 0.9, sledgeSwing: 0.6, axeKick: 0.25, bodySlam: 0.4 };
/** 몸 둘레를 휘젓는 동작. */
const WHIRLS: ReadonlySet<MoveId> = new Set<MoveId>(['chSpin', 'chWhirl', 'ncStorm', 'spinKick', 'stVault', 'stSweep', 'spSweep']);
/** 앞으로 돌진하는 동작과 그 세기. */
const RUSHES: Partial<Record<MoveId, number>> = { spCharge: 1.5, shieldCharge: 1.3, dgBlink: 2, flyingKick: 1.2, dashGrab: 0.9, tackle: 0.7, jumpKick: 0.8, divekick: 0.7, gunRoll: 0.5 };
/** 자루 끝으로 찌르는 동작. */
const THRUSTS: ReadonlySet<MoveId> = new Set<MoveId>(['sp1', 'sp2', 'sp3', 'spCharge', 'st1', 'st3']);
/** 휘두르는 자세마다 [도는 쪽, 면이 기운 각]. 찌르거나 내리찍는 자세에는 초승달이 없다. */
const ARCS: Partial<Record<PoseId, [1 | -1, number]>> = { swing: [1, 0.55], swing2: [-1, 0.2], hook: [1, 0.15], hook2: [-1, 0.15], roundhouse: [1, -0.2], kickHigh: [1, -0.45] };
const KICK_POSES: ReadonlySet<string> = new Set(['roundhouse', 'kickHigh', 'divekick', 'flyKick', 'axeKick', 'knee', 'airAttack']);
const isKick = (move: MoveId): boolean => KICK_POSES.has(MOVE_POSES[move][1]);
/** 상태를 몸에 두르고 있는 상대는 이 시간(틱) 전부터 옅어진다. */
const ENDING = 30;

/** 효과를 그리는 데 필요한 한 사람의 지금. */
export interface Doer {
  id: number;
  p: Player;
  fighter: Fighter;
  tool: ToolKind | null;
  at: THREE.Vector3;
  yaw: number;
  /** 내 몸이고 1인칭으로 보고 있다. */
  eyes: boolean;
  attacking: boolean;
  /** 이번 프레임에 새 동작이 시작됐다. */
  fresh: boolean;
  /** 앞 프레임에서 이 동작이 지난 틱. */
  from: number;
}
interface Memory { tips: Map<string, THREE.Vector3>; slammed: boolean; turn: number; blows: number; /** 앞 프레임까지 모은 힘(틱). */ charge: number }

const V = THREE.Vector3;
const UP = new V(0, 1, 0);

export class AccFx {
  /** 힘을 다 모은 순간 불린다. */
  onCharged: (id: number) => void = () => {};
  readonly supers: SuperFx;
  private readonly phantoms: Phantoms;
  private readonly fx: Fx;
  private readonly memory = new Map<number, Memory>();
  private readonly base = new V();
  private readonly tip = new V();
  private readonly mid = new V();
  private readonly pivot = new V();

  constructor(fx: Fx, layer: FxLayer) { this.fx = fx; this.phantoms = new Phantoms(layer); this.supers = new SuperFx(fx, this.phantoms); }

  clear(): void { this.memory.clear(); this.phantoms.clear(); }

  /** 로딩 직후 환영을 전부 한 번 그려 셰이더를 만들어 둔다. */
  warm(on: boolean, at: THREE.Vector3): void { this.phantoms.warm(on, at); }

  /** 프레임의 맨 끝, 다 그린 뒤에 부른다. */
  update(dt: number): void { this.supers.update(dt); this.phantoms.update(dt); }

  private look(p: Player, tool: ToolKind | null): Look { return (tool && TOOL_LOOKS[tool]) ?? LOOKS[p.acc]; }

  /** 맞힌 자리. attacker 가 없으면(벽·폭발) 먼지만 인다. big 은 모은 강공이나 필살기에 맞았다는 뜻이다. */
  hit(attacker: Player | undefined, tool: ToolKind | null, at: THREE.Vector3, power: number, view: HitView, big = false): void {
    if (!attacker) { this.fx.impact('blunt', at, power, LOOKS.none.color, view); return; }
    const look = this.look(attacker, tool), move = attacker.move;
    const acc = ACCESSORIES[attacker.acc], style = STYLES[attacker.style], bare = attacker.acc === 'none';
    const strong = big || !!move && (attacker.state === 'special' || isCounter(attacker) || (bare ? style.heavy : acc.heavy).includes(move));
    let kind: HitStyle = strong ? look.strong ?? look.hit : look.hit;
    if (!tool && move) {
      if (attacker.acc === 'pistols') kind = PROJECTILE_MOVES[move] ? 'bullet' : 'blunt';
      // 무기를 들고도 발로 차는 동작이 있다
      else if (isKick(move) && look.hit !== 'fire') kind = 'blunt';
      else if (move === 'spSweep') kind = 'slash';
    }
    this.fx.impact(kind, at, power, look.color, view);
    if (strong) this.fx.element(look.element, at, big ? power : power * 0.45, look.color, view.size);
  }

  /** 막은 자리. 막은 쪽의 악세서리 색을 띤다. */
  block(victim: Player | undefined, at: THREE.Vector3, size: number): void {
    const acc = victim?.acc ?? 'none';
    this.fx.block(at, LOOKS[acc].color, size * (acc === 'shield' ? 1.5 : 1));
  }

  /** 한 사람의 공격 동작을 따라 궤적과 기술의 장면을 그린다. 자세가 정해진 뒤 매 프레임 부른다. */
  act(d: Doer, map: MapDef, dt: number): void {
    let memo = this.memory.get(d.id);
    if (!memo) this.memory.set(d.id, memo = { tips: new Map(), slammed: false, turn: 0, blows: 0, charge: 0 });
    const { p } = d, move = p.move;
    if (d.fresh) { memo.slammed = false; memo.blows = 0; }
    if (!d.attacking || !move) { memo.tips.clear(); memo.charge = 0; return; }
    const look = this.look(p, d.tool), m = MOVES[move], t = p.t;
    const crossed = (tick: number) => t >= tick && (d.fresh || d.from < tick);
    const active = t >= m.startup && (m.activeUntilLand || t < m.startup + m.active);
    const dir = new V(Math.sin(d.yaw), 0, Math.cos(d.yaw));
    const chest = d.at.clone().setY(d.at.y + 1.25);
    const size = d.eyes ? 0.6 : 1;

    this.swing(d, look, move, memo, dt);
    if (isSuper(move)) {
      this.supers.act({ id: d.id, p, move, at: d.at, yaw: d.yaw, eyes: d.eyes, fresh: d.fresh, from: d.from, color: look.color, element: look.element }, map, dt);
      return;
    }
    this.charge(d, look, memo, dt);
    if (isCharged(p) && crossed(m.startup) && !d.tool) {
      // 모은 힘이 터져 나간다
      const out = chest.clone().addScaledVector(dir, Math.min(1.2, m.reach * 0.7));
      this.fx.hoop(out, dir, 0.3, 2.4 * size, 0.22, look.color, 0.8);
      this.fx.element(look.element, out, 0.9, look.color, 1.2 * size);
      this.fx.halo(d.at.clone().setY(d.at.y + 0.06), 0.5, 3.2 * size, 0.26, look.color, 0.7);
    }

    if (p.state === 'special' && d.fresh) this.fx.cast(d.at, look.color, size);
    if (isCounter(p) && d.fresh) { this.fx.cast(d.at, [2.8, 2.2, 0.9], 1.2 * size); this.fx.ring(chest, 0.3, 1.6, 0.2, [3, 2.4, 1]); }
    // 센 공격은 나가기 전에 무기 끝이 번뜩인다. 보고 막거나 피할 수 있다
    if (m.effect === 'launch' && m.startup >= 12 && crossed(Math.round(m.startup * 0.3)) && !d.eyes) this.fx.glint(this.point(d, look), look.color, 0.9);

    const arc = ARCS[MOVE_POSES[move][1]];
    if (arc && crossed(m.startup) && !PROJECTILE_MOVES[move] && !isCounter(p)) {
      const kick = !d.tool && isKick(move), reach = m.reach + m.radius * 0.35;
      this.fx.sweep(d.at.clone().setY(d.at.y + (kick ? 1.15 : 1.3) - (d.eyes ? 0.25 : 0)), dir, reach, arc[0], arc[1], look.color, (kick || !look.edge ? 0.6 : 0.95) * (d.eyes ? 0.7 : 1));
    }
    const slam = SLAMS[move];
    if (slam && !memo.slammed && t >= m.startup && p.grounded) {
      memo.slammed = true;
      const radius = m.arcDeg >= 360 ? m.reach + m.radius * 0.5 : m.radius + 0.65;
      const at = d.at.clone().addScaledVector(dir, m.arcDeg >= 360 ? 0.25 : Math.min(m.reach, 1.35));
      // 옥상 끝에서 내리찍으면 바닥이 없는 쪽에는 금이 가지 않는다
      const floor = supportHeight(map, { pos: at } as unknown as Player, d.at.y + 0.5);
      if (floor > d.at.y - 0.4) this.fx.slam(at.setY(floor), radius, slam, look.color);
    }
    if (WHIRLS.has(move) && active) {
      memo.turn += dt * 15;
      this.fx.whirl(d.at, (m.reach + 0.25) * size, look.color, dt, memo.turn);
      if (p.acc === 'chain' && Math.random() < dt * 30) this.fx.sparks(d.at.clone().add(new V(Math.cos(memo.turn) * m.reach, 0.9, Math.sin(memo.turn) * m.reach)), 3, 4, [7, 4.4, 1.8], 0.8);
    }
    const rush = RUSHES[move];
    if (rush && (active || (move === 'dashGrab' && t < m.startup))) this.fx.rush(d.at, dir, look.color, dt, rush * (d.eyes ? 0.5 : 1));
    if (THRUSTS.has(move) && (crossed(m.startup) || (active && move === 'spCharge' && Math.random() < dt * 40))) this.fx.jab(this.point(d, look), dir, look.color, 1.7 * size);

    switch (move) {
      case 'rocketPunch': if (crossed(m.startup)) this.fx.muzzle(this.point(d, look), dir, 1.3); break;
      case 'cn1': case 'cnHeavy': case 'cnBarrage': if (crossed(m.startup)) this.fx.muzzle(this.hand(d, 'r', 0.3), dir, (move === 'cn1' ? 1.5 : 2.1) * size); break;
      case 'gunBurst': case 'gunRoll': if (crossed(m.startup)) for (const side of ['r', 'l'] as const) this.fx.muzzle(this.hand(d, side, 0.24), dir, 0.75 * size); break;
      case 'pistolShot': if (crossed(m.startup)) this.fx.muzzle(this.hand(d, 'r', 0.24), dir, 0.7 * size); break;
      case 'ckSpin': if (crossed(m.startup)) this.fx.halo(chest, 0.6, 3.4, 0.28, look.color, 0.9); break;
      case 'shieldCharge': case 'shieldSlam': case 'shieldBash':
        if (crossed(m.startup)) this.fx.ring(chest.clone().addScaledVector(dir, 0.7), 0.4 * size, (move === 'shieldBash' ? 1.2 : 2) * size, 0.22, [1.2, 2.4, 5], 0.9);
        if (move === 'shieldCharge' && active && Math.random() < dt * 24) this.fx.sparks(d.at.clone().addScaledVector(dir, 0.6).setY(d.at.y + 0.1), 3, 4.5, [6, 4.6, 2.4], 0.8);
        break;
      case 'knRush':
        // 팔이 보이지 않을 만큼 빠른 연타: 가슴 앞 여기저기로 주먹 줄기가 나간다
        if (active) for (let n = dt * 38 + Math.random(); n >= 1; n--) {
          const side = new V(dir.z, 0, -dir.x).multiplyScalar(memo.blows++ % 2 ? 0.24 : -0.24);
          this.fx.jab(chest.clone().add(side).addScaledVector(dir, 0.55 + Math.random() * 0.35).addScaledVector(UP, (Math.random() - 0.5) * 0.5), dir, look.color, 0.85 * size);
        }
        break;
      case 'clHook': {
        // 갈고리 줄이 뻗어 나갔다가 당겨 온다
        if (t < m.startup || t > m.startup + 12) break;
        const out = Math.min(1, (t - m.startup) / 3) * (1 - Math.max(0, (t - m.startup - 5) / 7));
        const hand = this.hand(d, 'r', 0.2), end = chest.clone().addScaledVector(dir, Math.max(0.3, m.reach * out));
        this.fx.cord(hand, end, look.color);
        if (crossed(m.startup + 3)) { this.fx.ring(end, 0.2, 1, 0.16, look.color); this.fx.sparks(end, 8, 5, [5, 3.4, 7], 0.8); }
        break;
      }
      case 'dgBlink':
        if (crossed(m.startup) || crossed(m.startup + m.active)) { this.fx.smoke(chest, 5, 0.9 * size, { color: [0.3, 0.36, 0.3], alpha: 0.5, life: 0.5, spread: 1.5 }); this.fx.ring(chest, 0.3, 1.4 * size, 0.18, look.color); }
        break;
      case 'uppercut': case 'rk3': case 'rkHeavy':
        if (crossed(m.startup)) this.fx.jab(chest.clone().addScaledVector(dir, 0.6), dir.clone().multiplyScalar(0.35).add(UP).normalize(), look.color, 1.5 * size);
        break;
      default: break;
    }
  }

  /** 강공 키를 누르고 힘을 모으는 동안. 무기 쪽으로 기운이 모여들고, 다 모이면 번쩍인 뒤 계속 일렁인다. */
  private charge(d: Doer, look: Look, memo: Memory, dt: number): void {
    const { p } = d, need = RULES.charge?.ticks ?? 1;
    if (p.charge > 0 && canCharge(p)) {
      const level = Math.min(1, p.charge / need), size = d.eyes ? 0.5 : 1;
      let at = this.point(d, look);
      // 무기를 머리 위로 들고 모으면 1인칭 화면 밖이므로 눈앞에 그린다
      if (d.eyes && at.y > d.at.y + 1.75) at = new THREE.Vector3(d.at.x + Math.sin(d.yaw) * 1.15, d.at.y + 1.3, d.at.z + Math.cos(d.yaw) * 1.15);
      this.fx.gather(at, look.color, dt, (0.55 + level * 0.5) * size, level);
      if (p.charge >= need) {
        if (memo.charge < need) { this.fx.ready(at, d.at, look.color, size); this.onCharged(d.id); }
        this.fx.aura(d.at, look.color, dt, 0.5, d.eyes ? 0.4 : 1);
        if (Math.random() < dt * 14) this.fx.element(look.element, at, 0.05, look.color, 0.35 * size);
      }
    }
    memo.charge = p.charge;
  }

  /** 늘 붙어 있는 것: 부스터의 추진기, 달아오른 주먹, 걸린 상태. 매 프레임 부른다. */
  wear(d: Doer, dt: number, time: number): void {
    const { p, at } = d;
    if (p.acc === 'rocket' && !d.tool && p.state !== 'down' && p.state !== 'dead') {
      // 평소에는 작게 타고, 주먹을 내지르는 동안 길게 뿜는다
      const m = p.move ? MOVES[p.move] : null, thrust = d.attacking && !!m && p.t < m.startup + m.active + 4;
      for (const side of ['r', 'l'] as const) {
        const mount = d.fighter.mounts[side], out = this.axis(mount, 2).negate();
        if (thrust) this.fx.jet(this.local(mount, 0, 0.062, -0.3), out, dt, d.eyes ? 0.75 : 1.15);
        else if (Math.random() < dt * 24) this.fx.sparks(this.local(mount, 0, 0.062, -0.3), 1, 1.6, [5, 3, 1.2], 0.35, out);
      }
    }
    if (p.heat > 0) {
      const level = p.heat / (RULES.traits[p.acc]?.heat?.max ?? p.heat);
      for (const side of ['r', 'l'] as const) this.fx.heat(this.local(d.fighter.mounts[side], 0, 0, 0.06), dt, level, LOOKS[p.acc].color, d.eyes ? 0.6 : 1);
    }
    // 1인칭에서 내 몸에 붙은 것은 눈앞을 가린다. 화면 표시가 대신 알려 준다
    if (d.eyes || !p.alive || p.state === 'dead') return;
    const chest = d.fighter.rig.pos('spine_03');
    // 필살기를 쓸 수 있는 상대는 몸에서 기운이 오른다
    if (powerFull(p) && p.state !== 'down') { this.fx.aura(at, LOOKS[p.acc].color, dt, 0.42, 0.4); if (Math.random() < dt * 5) this.fx.halo(at.clone().setY(at.y + 0.05), 0.5, 1.5, 0.4, LOOKS[p.acc].color, 0.35); }
    if (p.burn > 0) this.fx.burning(at, dt, Math.min(1, p.burn / ENDING + 0.35));
    if (p.slow > 0) this.fx.shackle(at, dt, time * 2, false);
    if (p.bound > 0) this.fx.shackle(at, dt, time * 0.8, true);
    if (p.open > 0) this.fx.opening(chest.add(new V(Math.sin(d.yaw), 0, Math.cos(d.yaw)).multiplyScalar(0.25)), 0.5 + 0.5 * Math.sin(time * 14), LOOKS.claw.color);
  }

  /** 날아가는 탄의 꼬리와, 탄이 사라진 자리. eye 는 1인칭일 때의 눈 자리다. */
  shots(props: Props, dt: number, eye: THREE.Vector3 | null): void {
    for (const shot of props.flying()) {
      const big = shot.move === 'ultCannon' ? 1.8 : shot.boost ? 1.5 : 1;
      if (shot.kind === 'ghost') this.supers.fly(shot, LOOKS[ownerOf(shot.move)?.acc ?? 'none'].color, dt);
      // 눈앞을 막 떠난 총알의 꼬리는 화면을 가로막는 큰 번쩍임이 된다
      else if (shot.kind === 'bullet' && eye && shot.at.distanceTo(eye) < 2) continue;
      else if (shot.kind === 'shell') this.fx.wake(shot.at, shot.dir, dt, big);
      else if (shot.kind === 'fist') this.fx.wake(shot.at, shot.dir, dt, 0.9);
      else {
        const side = this.mid.set(shot.dir.z, 0, -shot.dir.x), half = (shot.kind === 'disc' ? 0.12 : 0.018) * big;
        const color = shot.kind === 'disc' ? LOOKS.chakram.color : ([4.2, 2.8, 1.2] as const);
        this.fx.trails.feed(`shot:${shot.id}`, this.base.copy(shot.at).addScaledVector(side, -half), this.tip.copy(shot.at).addScaledVector(side, half), color, shot.kind === 'disc' ? 0.6 : 0.9, shot.kind === 'disc' ? 0.2 : 0.09);
      }
    }
    for (const shot of props.landed()) {
      if (shot.kind === 'ghost') this.supers.land(shot, LOOKS[ownerOf(shot.move)?.acc ?? 'none'].color);
      else if (shot.kind === 'shell') this.fx.explosion(shot.at, (shot.spent ? 0.8 : 1.35) * (shot.move === 'ultCannon' ? 1.5 : shot.boost ? 1.25 : 1));
      else if (shot.kind === 'fist') this.fx.explosion(shot.at, 0.9);
      else if (!shot.spent) { this.fx.sparks(shot.at, shot.kind === 'disc' ? 12 : 7, 5, [7, 4.6, 2.2], 0.8, shot.dir.clone().negate()); this.fx.smoke(shot.at, 1, 0.3, { alpha: 0.35, life: 0.4 }); }
    }
  }

  // ── 자리 ──

  private local(mount: THREE.Object3D, x: number, y: number, z: number): THREE.Vector3 { return mount.localToWorld(new V(x, y, z)); }
  private axis(mount: THREE.Object3D, column: number): THREE.Vector3 { return new V().setFromMatrixColumn(mount.matrixWorld, column).normalize(); }
  private hand(d: Doer, side: Side, ahead: number): THREE.Vector3 { return this.local(d.fighter.mounts[side], 0, 0.02, ahead); }
  /** 무기 끝. 맨손이면 앞으로 더 나가 있는 주먹이다. */
  private point(d: Doer, look: Look): THREE.Vector3 {
    const rope = d.fighter.mounts.r.children[0]?.userData.rope as { tip: THREE.Vector3 } | undefined;
    if (rope) return rope.tip.clone();
    if (look.edge) return this.local(d.fighter.mounts[look.hands?.[0] ?? 'r'], 0, 0, look.edge[1]);
    const ahead = new V(Math.sin(d.yaw), 0, Math.cos(d.yaw)), r = this.hand(d, 'r', 0.08), l = this.hand(d, 'l', 0.08);
    return r.dot(ahead) >= l.dot(ahead) ? r : l;
  }

  /** 휘두르는 부분이 지나간 자리를 적는다. 빠르게 움직인 만큼만 진하게 남는다. */
  private swing(d: Doer, look: Look, move: MoveId, memo: Memory, dt: number): void {
    if (dt <= 0) return; // 타격 순간 판이 멈춰 있다
    const { rig, mounts } = d.fighter, { base, tip } = this;
    const mark = (key: string, slow: number, fast: number, life: number) => {
      const last = memo.tips.get(key);
      // 몸이 옮겨 간 만큼은 빼고 잰다. 그래야 달리는 것만으로 궤적이 생기지 않는다
      const rel = tip.clone().sub(d.at);
      const speed = last ? rel.distanceTo(last) / Math.max(dt, 0.004) : 0;
      memo.tips.set(key, rel);
      const alpha = THREE.MathUtils.smoothstep(speed, slow, fast) * (d.eyes ? 0.6 : 0.95);
      this.fx.trails.feed(`${d.id}:${key}`, base, tip, look.color, alpha, life, this.pivot.copy(d.at).addScaledVector(UP, key.startsWith('foot') ? 0.95 : 1.35));
    };
    const kick = !d.tool && isKick(move);
    if (kick) {
      for (const side of ['r', 'l'] as const) {
        rig.pos(`calf_${side}`, base).lerp(rig.pos(`foot_${side}`, this.mid), 0.45);
        rig.pos(`ball_${side}`, tip);
        mark(`foot_${side}`, 5, 13, 0.16);
      }
    }
    if (look.edge && !PROJECTILE_MOVES[move]) {
      for (const side of look.hands!) {
        const mount = mounts[side], rope = mount.children[0]?.userData.rope as { tip: THREE.Vector3 } | undefined;
        if (rope) { mount.getWorldPosition(base).lerp(rope.tip, 0.55); tip.copy(rope.tip); }
        else { base.copy(this.local(mount, 0, 0, look.edge[0])); tip.copy(this.local(mount, 0, 0, look.edge[1])); }
        mark(`hand_${side}`, 5, 15, 0.17);
      }
    } else if (!kick && !PROJECTILE_MOVES[move]) {
      // 주먹은 팔이 뻗는 쪽으로 움직이므로 위아래로 선 띠를 남긴다
      const half = d.p.acc === 'shield' ? 0.34 : d.p.acc === 'rocket' ? 0.11 : 0.075;
      for (const side of (d.p.acc === 'shield' ? ['l'] : ['r', 'l']) as Side[]) {
        mounts[side].getWorldPosition(this.mid);
        base.copy(this.mid).setY(this.mid.y - half); tip.copy(this.mid).setY(this.mid.y + half);
        mark(`hand_${side}`, 3.5, 9, 0.13);
      }
    }
  }
}
