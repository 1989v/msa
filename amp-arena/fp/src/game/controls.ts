// 키보드 → 시뮬 입력. 마우스는 쓰지 않는다.
//   방향키 (W A S D) 이동 · C 약공 · X 강공(누르고 있으면 힘을 모은다) · V 점프 · Z 누르고 있는 동안 가까운 상대 쪽 보기
//   X+C 막기 (하나라도 누르고 있으면 계속 막는다) · Z+X+C 또는 Space 기술 · V+C, V+X 뛰어서 치기
//   물건 곁에서 C 줍기. 든 채로 C 쓰기 · X 던지기 · F 내려놓기
//   같은 방향키를 두 번 누르면 달린다(Shift 도 된다). 방향키를 모두 뗄 때까지는 방향을 바꿔도 계속 달린다.
// 뒤에서 보는 시점(direct)에서는 방향키가 화면 기준 여덟 방향 이동이고, Q E 로 화면을 돌린다.
// 1인칭에서는 ↑↓ 가 앞뒤, ←→ 가 돌기, A D 가 옆걸음, R 이 뒤로 돌기이고, ←← · →→ 는 돌지 않고 옆으로 달린다.
import { BTN_ATTACK, BTN_DASH, BTN_GUARD, BTN_HEAVY, BTN_JUMP, BTN_PICKUP, BTN_SPECIAL, lerpAngle, wrapAngle } from '@amp/shared';
import type { Input } from '@amp/shared';
import { feel } from './feel.ts';

/** 뛸 수 없는 순간에 누른 점프를 이만큼(틱) 기억했다가 뛸 수 있게 되면 내보낸다. 약공 한 번(22틱)이 끝나기 직전까지 덮는다. */
const JUMP_MEMORY = 20;
/** 바로 받지 못하는 순간에 누른 공격·기술·줍기를 이만큼(틱) 기억한다. 연타가 박자를 조금 벗어나도 다음 타가 나간다. */
const PRESS_MEMORY = 14;
/** 가드를 올린 채 누른 공격은 짧게만 기억한다. 길면 막기도 전에 누른 키가 저절로 반격이 된다. */
const GUARD_MEMORY = 6;
/** 두 키를 이 시간(ms) 안에 이어 누르면 같이 누른 것이다. 규칙이 먼저 나간 공격을 거두는 시간(RULES.chordTicks)보다 짧다. */
const CHORD = 85;
/** Z 는 조금 먼저 눌러도 기술로 친다. 더 오래 누르고 있었으면 상대를 보며 막는 것이다. */
const SKILL_LEAD = 220;
/** 점프와 같이 누른 공격은 이만큼(ms) 떠오른 뒤에 나간다. 땅에서 바로 나가면 발이 떨어지기도 전에 내려선다. */
const AIR_DELAY = 130;
const STRIKES: Record<string, number> = { KeyC: BTN_ATTACK, KeyX: BTN_HEAVY };
/** 지금 규칙이 받는 입력. */
export interface Accepts {
  /** 기술·줍기를 받는가. 약공·강공을 받는가(공격 중이면 다음 타로 이어지는가). */
  act: boolean;
  light: boolean;
  heavy: boolean;
  /** 방금 시작한 공격을 거두고 뛰거나 막을 수 있는가. */
  takeBack: boolean;
  /** 막은 뒤 반격을 받는 동안인가. */
  counter: boolean;
  /** 기술을 다시 쓸 수 있는가. */
  skill: boolean;
  /** 약공 키로 주울 물건이 곁에 있는가. */
  item: boolean;
  /** 물건을 들고 있는가. 강공 키가 던지기가 된다. */
  holding: boolean;
  /** 강공 키를 누르고 있으면 힘을 모으는 동안인가. */
  charging: boolean;
}
/** 같은 방향 키를 이 시간(ms) 안에 두 번 누르면 달린다. */
const DOUBLE_TAP = 350;
/** 달리다 방향키를 모두 뗀 뒤 이 시간(ms) 안에 다른 방향키를 누르면 이어서 달린다. 손가락을 옮기는 사이다. */
const DASH_GRACE = 180;
/** 뒤로 도는 데 걸리는 시간(초). 한순간에 바뀌면 어느 쪽을 보는지 놓친다. */
const TURN_BACK = 0.16;
type Way = 'forward' | 'back' | 'left' | 'right';
const WAYS: Record<Way, string[]> = { forward: ['ArrowUp', 'KeyW'], back: ['ArrowDown', 'KeyS'], left: ['ArrowLeft', 'KeyA'], right: ['ArrowRight', 'KeyD'] };
const WAY_OF: Record<string, Way> = Object.fromEntries((Object.keys(WAYS) as Way[]).flatMap((way) => WAYS[way].map((code) => [code, way])));
/** 내려놓기는 쏘거나 휘두르는 동작이 다 끝나야 받는다. 그 동작들보다 길게 기억한다(틱). */
const DROP_MEMORY = 50;
const HANDLED = new Set([...Object.keys(WAY_OF), 'Space', 'KeyZ', 'KeyX', 'KeyC', 'KeyV', 'KeyF', 'KeyR', 'KeyQ', 'KeyE', 'ShiftLeft', 'ShiftRight']);

export class Controls {
  /** 보는 방향. 시뮬과 같은 규약이다: 0 이 +z, 방향은 (sin yaw, cos yaw). */
  yaw = 0;
  /** 조작을 받는 중인가. 멈춤·결과·고르기 화면에서는 꺼져 있다. */
  active = false;
  /** 뒤에서 보는 시점의 조작. 방향키를 누른 쪽으로 바로 움직이고, 몸이 보는 쪽은 규칙이 정한다. yaw 는 화면이 보는 쪽이다. */
  direct = false;
  /** 누르고 있는 키. 누른 차례대로 들어 있다. */
  private readonly down = new Set<string>();
  private jumpMemory = 0;
  /** 누른 뒤 아직 규칙에 넣지 못한 버튼 → 남은 틱과, 이 시각(ms)이 지나야 내보낸다는 표시. */
  private readonly pending = new Map<number, { left: number; from: number }>();
  /** 키를 마지막으로 누른 시각(ms). */
  private readonly at: Record<string, number> = {};
  /** 막고 있는가. X 와 C 를 같이 누르면 켜지고 둘 다 떼면 꺼진다. */
  private guarding = false;
  private guardedAt = 0;
  /** 공격 키와 점프를 같이 눌렀다. 먼저 나간 공격을 거두고 뛴다. */
  private hop = false;
  /** 규칙이 앞 틱에 알려 준 것. 키를 누른 순간에 본다. */
  private known: Accepts | null = null;
  private sent = 0;
  private readonly lastTap: Partial<Record<Way, number>> = {};
  /** 두 번 눌러 달리는 중인가. 이동하는 키를 모두 떼면 풀린다. */
  private dash = false;
  /** 달리기가 풀렸어도 이 시각까지 다시 누르면 이어진다. */
  private dashUntil = 0;
  /** 1인칭에서 ←← · →→ 로 옆으로 달리는 쪽. 그 방향키를 떼면 풀린다. */
  private slide: 'left' | 'right' | null = null;
  /** 뒤로 도는 중이면 남은 각(rad). */
  private turning = 0;
  private assist: number | null = null;
  private assistLeft = 0;
  /** 옆의 상대를 치려고 돌아선 뒤, 이 키를 뗄 때까지는 돌기로 치지 않는다. 안 그러면 돌아선 뒤에도 계속 돌아 지나친다. */
  private spent: string | null = null;

  constructor() {
    addEventListener('keydown', (e) => {
      if (!this.active || !HANDLED.has(e.code)) return;
      e.preventDefault(); // 방향키·Space 가 페이지를 스크롤하지 않게
      if (e.repeat) return;
      if (e.code === 'KeyR') { this.turning = Math.PI; this.assist = null; }
      if (e.code === 'Space') this.press(BTN_SPECIAL);
      if (e.code === 'KeyF') this.press(BTN_PICKUP, 0, DROP_MEMORY);
      if (e.code === 'KeyV') this.pressJump(e.timeStamp);
      if (e.code === 'KeyZ' && this.guarding && e.timeStamp - this.guardedAt < CHORD) this.chord(e.timeStamp, true);
      if (STRIKES[e.code]) this.pressStrike(e.code, e.timeStamp);
      this.at[e.code] = e.timeStamp;
      const way = WAY_OF[e.code];
      if (way) {
        if (e.timeStamp - (this.lastTap[way] ?? -1e9) < DOUBLE_TAP) {
          this.dash = true;
          if (!this.direct && (e.code === 'ArrowLeft' || e.code === 'ArrowRight')) this.slide = way as 'left' | 'right';
        }
        this.lastTap[way] = e.timeStamp;
      }
      this.down.add(e.code);
      if (way && e.timeStamp < this.dashUntil && this.steers()) this.dash = true;
    });
    addEventListener('keyup', (e) => {
      this.down.delete(e.code);
      if (this.guarding && !this.down.has('KeyX') && !this.down.has('KeyC')) this.guarding = false;
      if (this.spent === e.code) this.spent = null;
      if (this.slide && !this.down.has(this.slide === 'left' ? 'ArrowLeft' : 'ArrowRight')) this.slide = null;
      if (this.dash && !this.steers()) { this.dash = false; this.dashUntil = e.timeStamp + DASH_GRACE; }
    });
    addEventListener('blur', () => this.release());
  }

  setActive(active: boolean): void {
    this.active = active;
    if (!active) this.release();
  }

  private press(bit: number, from = 0, left = PRESS_MEMORY): void { this.pending.set(bit, { left, from }); }
  /** 누르고 있고, 누른 지 ms 가 안 됐는가. */
  private fresh(code: string, now: number, ms = CHORD): boolean { return this.down.has(code) && now - (this.at[code] ?? -1e9) < ms; }

  private pressStrike(code: string, now: number): void {
    if (this.fresh(code === 'KeyC' ? 'KeyX' : 'KeyC', now)) { this.chord(now, this.fresh('KeyZ', now, SKILL_LEAD)); return; }
    let from = 0;
    if (this.fresh('KeyV', now)) from = this.at.KeyV! + AIR_DELAY;
    // 막기를 푼 직후에는 다시 막으려는 것인지 반격인지 둘째 키를 잠깐 기다려 본다. 반격은 한번 나가면 거둘 수 없다
    else if (!this.guarding && this.known?.counter) from = now + CHORD;
    // 던지기는 거둘 수 없으니, 막으려고 두 키를 누르는 것인지 잠깐 기다려 본다
    else if (code === 'KeyX' && this.known?.holding) from = now + CHORD;
    this.press(code === 'KeyC' && this.known?.item ? BTN_PICKUP : STRIKES[code]!, from);
  }

  /** X 와 C 를 같이 눌렀다. skill 이면 기술, 아니면 막기다. 기술을 아직 못 쓰면 막는다. */
  private chord(now: number, skill: boolean): void {
    this.pending.delete(BTN_ATTACK); this.pending.delete(BTN_HEAVY); this.pending.delete(BTN_PICKUP);
    if (skill && this.known?.skill) { this.guarding = false; this.press(BTN_SPECIAL); return; }
    this.guarding = true; this.guardedAt = now;
  }

  private pressJump(now: number): void {
    this.jumpMemory = JUMP_MEMORY;
    this.hop = false;
    for (const code of ['KeyC', 'KeyX']) if (this.fresh(code, now)) { this.hop = true; this.press(STRIKES[code]!, now + AIR_DELAY); }
  }

  /** 가까운 상대 쪽을 보는 키를 누르고 있는가. */
  get locking(): boolean { return this.active && this.down.has('KeyZ'); }

  private release(): void { this.down.clear(); this.pending.clear(); this.guarding = false; this.hop = false; this.known = null; this.sent = 0; this.jumpMemory = 0; this.dash = false; this.dashUntil = 0; this.slide = null; this.turning = 0; this.assist = null; this.spent = null; }
  private held(way: Way): boolean { return WAYS[way].some((code) => this.down.has(code)); }
  /** 이동하는 키를 하나라도 누르고 있는가. 1인칭의 ←→ 는 돌기라서 옆으로 달리는 중일 때만 친다. */
  private steers(): boolean {
    if (this.direct) return (Object.keys(WAYS) as Way[]).some((way) => this.held(way));
    return this.held('forward') || this.held('back') || this.down.has('KeyA') || this.down.has('KeyD') || this.slide !== null;
  }
  /** 서로 반대인 두 쪽을 같이 누르면 나중에 누른 쪽으로 간다. 방향을 뒤집는 동안 멈칫하지 않는다. */
  private pull(plus: string[], minus: string[]): number {
    let way = 0;
    for (const code of this.down) { if (plus.includes(code)) way = 1; else if (minus.includes(code)) way = -1; }
    return way;
  }

  /** 지금 방향키로 돌고 있는 쪽. 1 왼쪽, -1 오른쪽, 0 안 돎. */
  turnKey(): number {
    if (this.direct) return (this.down.has('KeyQ') ? 1 : 0) - (this.down.has('KeyE') ? 1 : 0);
    return (this.turns('ArrowLeft', 'left') ? 1 : 0) - (this.turns('ArrowRight', 'right') ? 1 : 0);
  }
  private turns(code: string, way: 'left' | 'right'): boolean { return this.down.has(code) && this.spent !== code && this.slide !== way; }

  /** 공격을 시작할 때 상대 쪽으로 화면을 돌려 준다. 방향키로는 정확히 겨누기 어려워서다. */
  assistTo(yaw: number): void {
    if (this.turning > 0) return;
    const key = this.turnKey();
    if (key !== 0) this.spent = key > 0 ? 'ArrowLeft' : 'ArrowRight';
    this.assist = yaw; this.assistLeft = 0.16;
  }

  /** 붙어 있는 상대를 화면이 부드럽게 따라간다. 방향키로 도는 동안에는 손대지 않는다. */
  follow(yaw: number, dt: number): void {
    if (!this.active || this.assist !== null || this.turning > 0 || this.turnKey() !== 0) return;
    this.yaw = lerpAngle(this.yaw, yaw, 1 - Math.exp(-feel.track * dt));
  }

  /** 매 프레임: 방향키로 돈다. */
  update(dt: number): void {
    if (!this.active) return;
    const turn = this.turnKey();
    // 왼쪽으로 돌면 yaw 가 늘어난다
    if (turn !== 0) { this.yaw = wrapAngle(this.yaw + turn * (feel.turn * Math.PI / 180) * dt); this.assist = null; }
    if (this.turning > 0) {
      const step = Math.min(this.turning, (Math.PI / TURN_BACK) * dt);
      this.yaw = wrapAngle(this.yaw - step);
      this.turning -= step;
    }
    if (this.assist !== null) {
      this.yaw = lerpAngle(this.yaw, this.assist, 1 - Math.exp(-34 * dt));
      this.assistLeft -= dt;
      if (this.assistLeft <= 0) this.assist = null;
    }
  }

  /** 앞뒤(-1~1)와 좌우(-1 왼쪽 ~ 1 오른쪽) 이동. 두 번 눌러 옆으로 달리는 중이면 방향키 ←→ 가 좌우 이동이 된다. */
  private axes(): [number, number] {
    const forward = this.pull(WAYS.forward, WAYS.back);
    if (this.direct) return [forward, this.pull(WAYS.right, WAYS.left)];
    return [forward, this.pull(this.slide === 'right' ? WAYS.right : ['KeyD'], this.slide === 'left' ? WAYS.left : ['KeyA'])];
  }

  /**
   * canJump: 지금 뛸 수 있는 상태인가. 규칙은 누른 그 틱에만 점프를 받아서, 공격 뒤 굳은 동안 누른 점프는
   * 그냥 사라진다. 여기서 잠깐 기억했다가 뛸 수 있는 첫 틱에 내보낸다.
   * 공격·기술·줍기도 같다: 규칙은 누른 틱만 보므로, 받을 수 있는 첫 틱에 한 틱만 내보낸다.
   * facing 은 뒤에서 보는 시점에서 몸이 볼 쪽(rad). 없으면 가는 쪽을 본다.
   */
  sample(seq: number, canJump: boolean, accepts: Accepts, facing: number | null = null): Input {
    const [forward, right] = this.axes();
    let btn = 0;
    this.known = accepts;
    const now = performance.now();
    if (this.guarding) btn |= BTN_GUARD;
    for (const [bit, kept] of this.pending) {
      if (now < kept.from) continue;
      const left = btn & BTN_GUARD ? Math.min(kept.left, GUARD_MEMORY) : kept.left;
      const ok = bit === BTN_ATTACK ? accepts.light : bit === BTN_HEAVY ? accepts.heavy : accepts.act || (bit === BTN_SPECIAL && accepts.takeBack);
      // 앞 틱에 같은 버튼을 내보냈으면 한 틱 쉰다. 규칙은 눌린 순간만 센다
      if (ok && !(this.sent & bit)) { btn |= bit; this.pending.delete(bit); }
      else if (left <= 1) this.pending.delete(bit);
      else kept.left = left - 1;
    }
    // 힘을 모으는 강공만은 누르고 있는 것을 그대로 넘긴다
    if (accepts.charging && this.down.has('KeyX') && !this.guarding) btn |= BTN_HEAVY;
    this.sent = btn;
    if ((this.down.has('ShiftLeft') || this.down.has('ShiftRight') || this.dash) && (forward !== 0 || right !== 0)) btn |= BTN_DASH;
    if (this.jumpMemory > 0) {
      if (canJump || (this.hop && accepts.takeBack)) { btn |= BTN_JUMP; this.jumpMemory = 0; this.hop = false; } else this.jumpMemory--;
    }
    const length = Math.hypot(forward, right) || 1;
    const fx = Math.sin(this.yaw), fz = Math.cos(this.yaw);
    const rx = -Math.cos(this.yaw), rz = Math.sin(this.yaw);
    return { seq, mx: (rx * right + fx * forward) / length, mz: (rz * right + fz * forward) / length, btn, ...(!this.direct ? { look: this.yaw } : facing !== null ? { look: facing } : {}) };
  }

  /** 옆걸음 -1(왼쪽)~1(오른쪽). 화면 기울임에 쓴다. */
  strafe(): number { return this.direct ? 0 : this.axes()[1]; }
}
