// 필살기의 장면. 악세서리마다 거대한 무기가 나타나 무엇을 하는지, 언제 어디에 떨어지는지를 그린다.
// 맞는 자리와 때는 규칙(shared/moves.ts)이 정하고, 여기서는 그 값을 읽어 그림을 맞춘다.
import * as THREE from 'three/webgpu';
import { MOVES, PROJECTILE_MOVES, supportHeight } from '@amp/shared';
import type { AccessoryId, MapDef, MoveId, Player } from '@amp/shared';
import type { Element, Fx } from './fx.ts';
import type { Glow } from './particles.ts';
import { aimed } from './phantoms.ts';
import type { Phantoms } from './phantoms.ts';
import type { Flying, Landed } from './props.ts';

const V = THREE.Vector3;
const UP = new V(0, 1, 0), DOWN = new V(0, -1, 0);
const { smoothstep, clamp, degToRad } = THREE.MathUtils;
const rand = (from: number, to: number): number => from + Math.random() * (to - from);

/** 한 사람의 필살기를 그리는 데 필요한 지금. */
export interface SuperScene {
  id: number;
  p: Player;
  move: MoveId;
  at: THREE.Vector3;
  yaw: number;
  /** 내 몸이고 1인칭으로 보고 있다. */
  eyes: boolean;
  fresh: boolean;
  /** 앞 프레임에서 이 동작이 지난 틱. */
  from: number;
  color: Glow;
  element: Element;
}

/** 땅에 떨어지는 필살기: 맞는 자리까지의 거리와 반경(m). 준비하는 동안 바닥에 표시한다. */
const landing = (move: MoveId): { ahead: number; radius: number } => ({ ahead: MOVES[move].reach, radius: MOVES[move].radius });

export class SuperFx {
  /** 땅이 울릴 때 불린다. 화면을 흔드는 데 쓴다. */
  onQuake: (at: THREE.Vector3, power: number) => void = () => {};
  private readonly fx: Fx;
  private readonly ghosts: Phantoms;
  private time = 0;

  constructor(fx: Fx, ghosts: Phantoms) { this.fx = fx; this.ghosts = ghosts; }

  update(dt: number): void { this.time += dt; }

  act(s: SuperScene, map: MapDef, dt: number): void {
    // 사슬의 쇠 빛과 맨손의 옅은 빛은 크게 그리면 하얗기만 하다. 얼음 빛과 불씨 빛으로 바꾼다
    const { fx, ghosts } = this, { p, move, at } = s, color: Glow = move === 'ultChain' ? [0.45, 1.15, 2.5] : move === 'ultBare' ? [2.9, 1.2, 0.3] : s.color, m = MOVES[move], t = p.t, acc = p.acc;
    const dir = new V(Math.sin(s.yaw), 0, Math.cos(s.yaw)), left = new V(dir.z, 0, -dir.x);
    const spot = (ahead: number, height: number, aside = 0) => at.clone().addScaledVector(dir, ahead).addScaledVector(left, aside).setY(at.y + height);
    const crossed = (tick: number) => t >= tick && (s.fresh || s.from < tick);
    const end = m.startup + m.active, last = end - m.finisher;
    const windup = clamp(t / m.startup, 0, 1), rising = smoothstep(windup, 0.05, 0.5), striking = t >= m.startup && t < end;
    const size = s.eyes ? 0.65 : 1, chest = spot(0, 1.25), turn = this.time;
    /** 몰아치는 기술이 지난 틱 수를 every 로 나눈 나머지가 0 이 되는 순간마다. */
    const beat = (every: number) => { if (!striking) return false; const now = Math.floor((t - m.startup) / every), before = s.fresh || s.from < m.startup ? -1 : Math.floor((s.from - m.startup) / every); return now !== before; };
    const shown = (fall = 10) => rising * (t < end ? 1 : Math.max(0, 1 - (t - end) / fall));

    if (s.fresh) {
      fx.cast(at, color, 1.5 * size);
      fx.halo(spot(0, 0.06), 0.6, 4.6 * size, 0.4, color, 0.8);
      fx.light(chest, color, 34, 0.5);
    }
    if (t < m.startup) {
      fx.gather(chest, color, dt, 1.9 * size, windup * (s.eyes ? 0.4 : 1));
      fx.aura(at, color, dt, 0.55, 1.2 + windup * 1.6);
      if (s.element === 'thunder' && Math.random() < dt * 22) fx.bolt(spot(rand(-0.5, 0.5), 0.1, rand(-0.6, 0.6)), spot(rand(-0.5, 0.5), rand(1, 2), rand(-0.6, 0.6)), color, 0.3, 0.1);
      if (s.element === 'ice' && Math.random() < dt * 24) fx.shards(spot(rand(-0.8, 0.8), 0.2, rand(-0.8, 0.8)), 1, 2, color, 0.7);
      if (s.element === 'fire' && Math.random() < dt * 34) fx.embers(spot(0, 0.3), 1, 0.9, 1.4);
    }

    /** 땅을 내리친다. 옥상 끝이라 바닥이 없으면 금이 가지 않는다. */
    const quake = (ahead: number, radius: number, power: number) => {
      const hit = spot(ahead, 0), floor = supportHeight(map, { pos: hit } as unknown as Player, at.y + 0.5);
      if (floor > at.y - 0.4) fx.slam(hit.setY(floor), radius, power, color);
      this.onQuake(hit, power);
    };
    /** 무기를 등 뒤에서 앞으로 내리친다. lift 는 세운 각(도), tip 은 무기 길이(m), lean 은 내려오는 길이 오른쪽으로 누운 각(rad). 내리친 뒤에는 그 자리에 남아 옅어진다. */
    const chop = (weapon: AccessoryId, scale: number, pivot: THREE.Vector3, lift: number, tip: number, roll: number, lean = 0) => {
      const above = UP.clone().multiplyScalar(Math.cos(lean)).addScaledVector(left, -Math.sin(lean));
      const fall = clamp((t - (m.startup - 7)) / 7, 0, 1), angle = degToRad(lift + 12 * rising * (1 - fall) - (lift + 12) * fall * fall);
      const ahead = dir.clone().multiplyScalar(Math.cos(angle)).addScaledVector(above, Math.sin(angle));
      const pose = aimed(ahead, above.clone().multiplyScalar(Math.cos(angle)).addScaledVector(dir, -Math.sin(angle)), roll), big = scale * (0.7 + 0.3 * rising);
      if (t < m.startup) {
        ghosts.show(weapon, pivot, pose, big, color, rising);
        if (fall > 0) fx.trails.feed(`${s.id}:ult`, pivot.clone().addScaledVector(ahead, tip * 0.35), pivot.clone().addScaledVector(ahead, tip), color, 1, 0.22, pivot);
      } else if (crossed(m.startup)) {
        fx.trails.feed(`${s.id}:ult`, pivot.clone().addScaledVector(dir, tip * 0.35), pivot.clone().addScaledVector(dir, tip), color, 1, 0.22, pivot);
        ghosts.leave(weapon, pivot, pose, scale, color, 1, 0.55);
      }
    };

    switch (move) {
      case 'ultGreatsword': {
        const { ahead, radius } = landing(move);
        if (t < m.startup) fx.target(spot(ahead, 0), radius, windup, color, turn);
        chop('greatsword', 4, spot(0.1, 0.75, -0.25), 96, 4.6, 1.1, 0.75);
        if (crossed(m.startup)) {
          quake(ahead, radius, 1.15);
          // 날이 닿은 줄을 따라 바닥이 갈라진다
          for (let i = 0; i < 7; i++) { const line = spot(0.9 + i * 0.6, 0.15, rand(-0.1, 0.1)); fx.element('earth', line, 0.5, color, 0.9); fx.sparks(line, 5, 6, [5, 3.4, 1.6], 1, UP); }
          fx.cut(spot(ahead, 1.1), dir, 6.4, color, 0.26);
        }
        break;
      }
      case 'ultHammer': {
        const radius = m.radius;
        if (t < m.startup) fx.target(spot(0, 0), radius, windup, color, turn);
        chop('hammer', 3.6, spot(-1.6, 0.55, 0.95), 108, 3.1, 0);
        if (crossed(m.startup)) {
          quake(0.5, radius, 1.5);
          fx.halo(spot(0.4, 0.1), radius * 0.4, radius * 3.2, 0.42, color, 0.45);
          for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.28; fx.element('earth', at.clone().add(new V(Math.cos(a) * radius * 0.75, 0.15, Math.sin(a) * radius * 0.75)), 0.6, color, 1.1); }
        }
        break;
      }
      case 'ultAnchor': {
        const { ahead, radius } = landing(move), fall = clamp((t - (m.startup - 7)) / 7, 0, 1), scale = 3.3;
        const hook = spot(ahead, 2.5 + 2.3 * (1 - fall * fall) + 4 * (1 - rising)), pose = aimed(DOWN, dir), chain = aimed(UP, dir);
        if (t < m.startup) {
          fx.target(spot(ahead, 0), radius, windup, color, turn);
          ghosts.show('anchor', hook, pose, scale, color, rising);
          ghosts.show('chain', hook, chain, 4, color, rising * 0.7);
        } else if (crossed(m.startup)) {
          const ground = spot(ahead, 2.5);
          ghosts.leave('anchor', ground, pose, scale, color, 1, 0.8);
          ghosts.leave('chain', ground, chain, 4, color, 0.7, 0.5);
          quake(ahead, radius, 1.35);
          fx.shards(spot(ahead, 0.4), 26, 7, color, 1.5);
          for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.28; fx.shards(spot(ahead, 0.15).add(new V(Math.cos(a) * radius * 0.8, 0, Math.sin(a) * radius * 0.8)), 3, 4, color, 1.3); }
        }
        break;
      }
      case 'ultChain': {
        const spin = (t / 60) * 21, alpha = shown(), reach = 1.95 * (0.4 + 0.6 * rising);
        for (const half of [0, Math.PI]) {
          const ahead = new V(Math.cos(spin + half), 0, Math.sin(spin + half)), grip = spot(0, 1.05 + Math.sin(spin * 0.5 + half) * 0.25);
          ghosts.show('chain', grip, aimed(ahead, UP), reach, color, alpha);
          if (striking) {
            const tip = grip.clone().addScaledVector(ahead, m.radius);
            fx.trails.feed(`${s.id}:ult${half ? 1 : 0}`, grip.clone().addScaledVector(ahead, m.radius * 0.5), tip, color, 0.42 * size, 0.2, grip);
            if (Math.random() < dt * 40) fx.shards(tip, 2, 3.5, color, 0.9);
          }
        }
        if (striking) fx.whirl(at, m.radius * 0.85, color, dt, spin);
        if (crossed(last)) { fx.halo(spot(0, 0.3), 1, m.radius * 2.6, 0.3, color, 0.9); for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.28; fx.shards(at.clone().add(new V(Math.cos(a) * 2.2, 0.5, Math.sin(a) * 2.2)), 4, 5, color, 1.3); } this.onQuake(at, 0.8); }
        break;
      }
      case 'ultStaff': {
        const spin = (t / 60) * 25, alpha = shown(), scale = 2.2, ahead = new V(Math.cos(spin), 0, Math.sin(spin));
        ghosts.show('staff', spot(0, 1.55).addScaledVector(ahead, -0.35 * scale), aimed(ahead, UP), scale, color, alpha);
        ghosts.show('staff', spot(0, 2.7).addScaledVector(ahead, 0.35 * scale * 0.7), aimed(ahead.clone().negate(), UP), scale * 0.7, color, alpha * 0.6);
        if (striking) {
          fx.funnel(at, m.radius * 0.85 * size, 3.6, color, dt, spin);
          for (const way of [1, -1]) { const hub = spot(0, 1.55); fx.trails.feed(`${s.id}:ult${way}`, hub.clone().addScaledVector(ahead, way * 1), hub.clone().addScaledVector(ahead, way * 2), color, 0.7 * size, 0.2, hub); }
        }
        if (crossed(last)) { fx.halo(spot(0, 0.2), 1, m.radius * 2.9, 0.32, color, 1); fx.halo(spot(0, 1.2), 0.8, m.radius * 2.4, 0.26, color, 0.6); for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.28; fx.element('wind', at.clone().add(new V(Math.cos(a) * 1.7, 1, Math.sin(a) * 1.7)), 1, color, 1.2); } fx.dustAt(at, 1.6); this.onQuake(at, 0.9); }
        break;
      }
      case 'ultNunchaku': {
        const spin = (t / 60) * 30, alpha = shown();
        for (const way of [1, -1]) {
          const ahead = dir.clone().multiplyScalar(Math.cos(spin * way)).addScaledVector(UP, Math.sin(spin * way)), hub = spot(0.25, 1.35, way * 0.75);
          ghosts.show('nunchaku', hub, aimed(ahead, left), 2.3, color, alpha);
          if (striking) fx.trails.feed(`${s.id}:ult${way}`, hub.clone().addScaledVector(ahead, 0.7), hub.clone().addScaledVector(ahead, 1.5), color, 0.8 * size, 0.18, hub);
        }
        if (beat(3)) { const a = rand(0, 6.28), r = m.radius + 0.3; fx.bolt(spot(0, 1.3), at.clone().add(new V(Math.cos(a) * r, rand(0.1, 1.9), Math.sin(a) * r)), color, 0.7, 0.13); }
        if (beat(6)) fx.halo(spot(0, 0.1), 0.6, m.radius * 2.3, 0.2, color, 0.5);
        if (crossed(last)) { const away = s.eyes ? 1.1 : 0; for (const aside of [-1, 1]) fx.strike(spot(1.1 + away, 0, aside * (0.9 + away)), color, 0.9 * size); fx.strike(spot(1.5 + away, 0), color, 1.3 * size); this.onQuake(at, 1); }
        break;
      }
      case 'ultKnuckle': case 'ultBare': {
        const fists = move === 'ultKnuckle', pace = 11, count = 5;
        if (t < m.startup && fists) for (const way of [1, -1]) ghosts.show('knuckle', spot(-0.35, 1.7, way * 1.15), aimed(dir, UP), s.eyes ? 4 : 9, color, rising * (s.eyes ? 0.6 : 1));
        if (striking && t < last) {
          for (let i = 0; i < count; i++) {
            const k = ((t - m.startup) / pace + i / count) % 1, aside = (i % 2 ? 1 : -1) * (0.22 + (i % 3) * 0.16), height = 1.05 + ((i * 7) % 5) * 0.16;
            if (fists) ghosts.show('knuckle', spot(0.25 + k * 1.9, height, aside * 1.5), aimed(dir, UP), s.eyes ? 3.2 : 8.5, color, Math.sin(Math.PI * k) * (s.eyes ? 0.55 : 1.1));
          }
          for (let n = dt * 46 + Math.random(); n >= 1; n--) fx.jab(spot(rand(0.6, 1.3), rand(0.9, 1.7), rand(-0.5, 0.5)), dir, color, (fists ? 1.1 : 1.5) * size);
          if (fists ? beat(5) : beat(6)) { fx.hoop(spot(1.5, 1.3), dir, 0.4, 1.8 * size, 0.16, color, 0.6); if (fists) fx.element('thunder', spot(1.5, rand(1, 1.6), rand(-0.4, 0.4)), 0.5, color, size); }
        }
        if (crossed(last)) {
          if (fists) ghosts.leave('knuckle', spot(s.eyes ? 1.8 : 0.7, 1.25), aimed(dir, UP), s.eyes ? 9 : 17, color, 1.1, 0.45, dir.clone().multiplyScalar(5), 0.25);
          fx.hoop(spot(1.3, 1.3), dir, 0.5, 3.6 * size, 0.26, color, 1); fx.hoop(spot(2.1, 1.3), dir, 0.4, 2.6 * size, 0.3, color, 0.8);
          fx.element(fists ? 'thunder' : 'force', spot(1.5, 1.3), 1, color, 1.6 * size); fx.sparks(spot(1.3, 1.3), 30, 9, [7, 4.8, 2], 1.3, dir);
          if (fists) fx.strike(spot(1.8, 0), color, 1); else quake(1, 1.3, 0.7);
          this.onQuake(at, 1);
        }
        break;
      }
      case 'ultClaw': {
        if (t < m.startup) for (const way of [1, -1]) ghosts.show('claw', spot(0.1, 1.9, way * 0.9), aimed(dir.clone().addScaledVector(UP, 0.9), UP), 4.4, color, rising);
        if (striking && t < last) {
          fx.rush(at, dir, color, dt, 0.9 * size);
          const k = ((t - m.startup) % 6) / 6, way = Math.floor((t - m.startup) / 6) % 2 ? 1 : -1, angle = degToRad(75 - 125 * k);
          const ahead = dir.clone().multiplyScalar(Math.cos(angle)).addScaledVector(UP, Math.sin(angle)).addScaledVector(left, way * (0.55 - k));
          ghosts.show('claw', spot(0.35, 1.4, way * 0.35), aimed(ahead, UP), 4.8, color, 1);
          if (beat(6)) { fx.rake(spot(1.3, 1.3), 2.5 * size, way * -0.8 + rand(-0.15, 0.15), color); fx.sparks(spot(1.3, 1.2), 9, 7, [5.5, 4, 6], 1, dir); }
        }
        if (crossed(last)) {
          for (const way of [1, -1]) { fx.rake(spot(1.5, 1.35), 4 * size, way * 0.8, color, 0.4); ghosts.leave('claw', spot(0.5, 1.5, way * 0.5), aimed(dir.clone().addScaledVector(left, -way * 0.6), UP), 6, color, 1, 0.35, dir.clone().multiplyScalar(4)); }
          fx.element('shadow', spot(1.5, 1.3), 1, color, 1.6 * size); this.onQuake(at, 0.9);
        }
        break;
      }
      case 'ultDagger': {
        const blades = 7;
        for (let i = 0; i < blades; i++) {
          const a = (i / blades) * 6.28 + (t / 60) * 9, out = new V(Math.cos(a), 0, Math.sin(a)), stab = striking ? ((t - m.startup) / 9 + i / blades) % 1 : 0;
          if (t >= last) break;
          const r = 2.35 - 1.5 * Math.sin(Math.PI * stab);
          ghosts.show('dagger', at.clone().addScaledVector(out, r * (0.4 + 0.6 * rising)).setY(at.y + 1.1 + Math.sin(a * 2) * 0.45), aimed(out.clone().negate(), UP), 3.4, color, rising);
        }
        if (striking && t < last) for (let n = dt * 42 + Math.random(); n >= 1; n--) {
          const a = rand(0, 6.28), r = rand(0.7, m.radius), tangent = new V(-Math.sin(a), rand(-0.7, 0.7), Math.cos(a));
          fx.cut(at.clone().add(new V(Math.cos(a) * r, rand(0.4, 1.9), Math.sin(a) * r)), tangent, rand(1.1, 2.1) * size, color);
        }
        if (beat(5)) fx.smoke(spot(rand(-1, 1), 0.9, rand(-1, 1)), 2, 1.1 * size, { color: [0.16, 0.2, 0.14], alpha: 0.4, life: 0.5, spread: 2 });
        if (crossed(last)) {
          for (let i = 0; i < blades; i++) { const a = (i / blades) * 6.28, out = new V(Math.cos(a), 0, Math.sin(a)); ghosts.leave('dagger', at.clone().addScaledVector(out, 0.9).setY(at.y + 1.1), aimed(out, UP), 3.6, color, 1, 0.32, out.multiplyScalar(9)); }
          fx.halo(spot(0, 1), 0.6, m.radius * 2.4, 0.24, color, 0.9); fx.element('shadow', chest, 1, color, 1.4 * size); this.onQuake(at, 0.8);
        }
        break;
      }
      case 'ultPistols': {
        const guns = 8, step = Math.max(0, Math.floor((t - m.startup) / PROJECTILE_MOVES.ultPistols!.every)), base = s.yaw + degToRad(step * PROJECTILE_MOVES.ultPistols!.turn!);
        const recoil = striking ? 0.14 * (1 - ((t - m.startup) % 6) / 6) : 0;
        for (let i = 0; i < guns; i++) {
          const a = base + (i / guns) * Math.PI * 2, out = new V(Math.sin(a), 0, Math.cos(a)), grip = at.clone().addScaledVector(out, (0.95 - recoil) * (0.3 + 0.7 * rising)).setY(at.y + 1.05);
          // 눈앞으로 도는 총은 상대를 가리므로 1인칭에서는 정면에 올 때 옅어진다
          const front = Math.abs(Math.atan2(Math.sin(a - s.yaw), Math.cos(a - s.yaw)));
          ghosts.show('pistols', grip, aimed(out, UP), 2.8, color, shown() * (s.eyes ? smoothstep(front, 0.3, 0.9) : 1));
          if (beat(6)) fx.muzzle(grip.clone().addScaledVector(out, 0.55).setY(at.y + 1.15), out, 0.8 * size);
        }
        if (beat(6)) this.onQuake(at, 0.25);
        break;
      }
      case 'ultCannon': {
        const shots = PROJECTILE_MOVES.ultCannon!.every, recoil = striking ? 0.5 * Math.max(0, 1 - ((t - m.startup) % shots) / 7) : 0;
        // 1인칭에서는 눈 바로 옆의 포가 흰 덩어리로 보이므로 작게, 앞으로 내어 놓는다
        const [ahead, height, aside, scale] = s.eyes ? [1.5, 1.95, 1.15, 1.9] : [0.15, 1.95, 0.85, 3.2];
        for (const way of [1, -1]) ghosts.show('cannon', spot(ahead - recoil, height, way * aside), aimed(dir, UP), scale, color, shown() * (s.eyes ? 0.7 : 1));
        if (beat(shots)) { for (const way of [1, -1]) fx.muzzle(spot(ahead + 0.8, height, way * aside), dir, 2.3 * size); this.onQuake(at, 0.7); }
        break;
      }
      case 'ultRocket':
        if (t < m.startup) {
          const grip = spot(0.1 - windup * 0.7, 1.35, -1), pose = aimed(dir, UP);
          ghosts.show('rocket', grip, pose, 5.5, color, rising);
          for (const way of [0.13, -0.13]) fx.jet(grip.clone().addScaledVector(dir, -1.65).addScaledVector(left, way).setY(grip.y + 0.34), dir.clone().negate(), dt, 1 + windup * 2.4);
        } else if (crossed(m.startup)) { fx.explosion(spot(s.eyes ? 1.3 : 0.4, 1.1), s.eyes ? 0.4 : 0.9); this.onQuake(at, 0.8); }
        break;
      case 'ultShield':
        if (t < m.startup) {
          ghosts.show('shield', spot(0.95, 1.3 - 2.4 * (1 - smoothstep(windup, 0.1, 0.75))), aimed(dir, UP), 5.4, color, rising);
          if (Math.random() < dt * 40) fx.smoke(spot(1, 0.15, rand(-1.2, 1.2)), 1, 0.9, { alpha: 0.4, life: 0.6, lift: 0.4, color: [0.62, 0.56, 0.49] });
        } else if (crossed(m.startup)) { fx.hoop(spot(1, 1.3), dir, 0.8, 4.4 * size, 0.28, color, 0.9); this.onQuake(at, 0.7); }
        break;
      case 'ultSpear':
        if (t < m.startup) {
          const grip = spot(-0.3 - windup * 0.9, 2.05, -0.55);
          ghosts.show('spear', grip, aimed(dir, UP), 2.5, color, rising);
          if (beat(1) || Math.random() < dt * 26) fx.hoop(grip.clone().addScaledVector(dir, rand(0, 4)), dir, 1.1, 0.15, 0.22, color, 0.5);
        } else if (crossed(m.startup)) { for (const ahead of [0.8, 1.6, 2.6]) fx.hoop(spot(ahead, 1.2), dir, 0.3, 2.6 * size, 0.24, color, 0.8); this.onQuake(at, 0.6); }
        break;
      case 'ultChakram':
        if (t < m.startup) {
          const scale = 7.5, flat = new V(Math.cos(turn * 20), 0, Math.sin(turn * 20));
          ghosts.show('chakram', spot(0, 2.35).addScaledVector(flat, -0.147 * scale), aimed(flat, UP), scale, color, rising);
          fx.whirl(spot(0, 1.3), 0.8, color, dt, turn * 20);
        } else if (crossed(m.startup)) { fx.halo(chest, 0.6, 3.6 * size, 0.24, color, 0.9); this.onQuake(at, 0.4); }
        break;
      default: break;
    }
  }

  /** 날아가는 필살기. 탄의 자리에 거대한 무기를 그린다. */
  fly(shot: Readonly<Flying>, color: Glow, dt: number): void {
    const { fx, ghosts } = this, { at, dir } = shot, pose = aimed(dir, UP), left = new V(dir.z, 0, -dir.x);
    switch (shot.move) {
      case 'ultRocket':
        ghosts.show('rocket', at.clone().addScaledVector(dir, 0.2).setY(at.y + 0.3), pose, 5.5, color, 1);
        for (const way of [0.13, -0.13]) fx.jet(at.clone().addScaledVector(dir, -1.45).addScaledVector(left, way).setY(at.y + 0.64), dir.clone().negate(), dt, 1.8);
        fx.wake(at.clone().addScaledVector(dir, -1.4).setY(at.y + 0.5), dir, dt, 1.1);
        break;
      case 'ultShield':
        ghosts.show('shield', at.clone().setY(at.y + 0.5), pose, 5.4, color, 1);
        for (let n = dt * 46 + Math.random(); n >= 1; n--) { const foot = at.clone().addScaledVector(left, rand(-1.3, 1.3)).setY(at.y - 0.75); fx.smoke(foot, 1, 0.9, { color: [0.62, 0.56, 0.49], alpha: 0.42, life: 0.6, vel: dir.clone().multiplyScalar(2), lift: 0.5 }); if (Math.random() < 0.4) fx.sparks(foot, 2, 5, [6, 4.6, 2.4], 0.9, UP); }
        if (Math.random() < dt * 13) fx.hoop(at.clone().addScaledVector(dir, 0.3).setY(at.y + 0.4), dir, 1, 3.4, 0.22, color, 0.6);
        break;
      case 'ultSpear':
        ghosts.show('spear', at.clone().addScaledVector(dir, -2.6).setY(at.y + 0.3), pose, 2.5, color, 1);
        fx.trails.feed(`shot:${shot.id}:a`, at.clone().addScaledVector(left, -0.35).setY(at.y + 0.3), at.clone().addScaledVector(left, 0.35).setY(at.y + 0.3), color, 0.9, 0.3);
        for (let n = dt * 55 + Math.random(); n >= 1; n--) fx.hoop(at.clone().addScaledVector(dir, rand(-2, 1)).setY(at.y + 0.3), dir, 0.3, 1.9, 0.26, color, 0.45);
        fx.rush(at.clone().setY(at.y - 0.9), dir, color, dt, 1.2);
        break;
      case 'ultChakram': {
        const scale = 7.5, a = this.time * 26, flat = new V(Math.cos(a), 0, Math.sin(a));
        ghosts.show('chakram', at.clone().addScaledVector(flat, -0.147 * scale).setY(at.y + 0.15), aimed(flat, UP), scale, color, 1);
        for (const way of [1, -1]) fx.trails.feed(`shot:${shot.id}:${way}`, at.clone().addScaledVector(left, way * 0.6).setY(at.y + 0.15), at.clone().addScaledVector(left, way * 1.15).setY(at.y + 0.15), color, 0.8, 0.28);
        fx.whirl(at.clone().setY(at.y - 0.6), 0.9, color, dt, a);
        break;
      }
      default: break;
    }
  }

  /** 필살기 탄이 사라진 자리. */
  land(shot: Landed, color: Glow): void {
    const { fx, ghosts } = this, { at, dir } = shot, pose = aimed(dir, UP);
    switch (shot.move) {
      case 'ultRocket': fx.explosion(at.clone().setY(at.y + 0.2), 2.1); this.onQuake(at, 1.2); break;
      case 'ultShield': ghosts.leave('shield', at.clone().setY(at.y + 0.5), pose, 5.4, color, 1, 0.4, undefined, 0.3); fx.hoop(at.clone().setY(at.y + 0.4), dir, 1, 4.6, 0.3, color, 0.9); break;
      case 'ultSpear': ghosts.leave('spear', at.clone().addScaledVector(dir, -2.6).setY(at.y + 0.3), pose, 2.5, color, 1, 0.3, dir.clone().multiplyScalar(8)); fx.element('wind', at, 1, color, 1.8); break;
      case 'ultChakram': fx.halo(at, 0.6, 3.4, 0.28, color, 0.9); fx.element('wind', at, 1, color, 1.5); break;
      default: break;
    }
  }
}
