// 게임의 흐름. 직업과 악세서리를 고르고, 한 판을 하고, 결과를 본다.
// 판 안에서는 키 입력을 규칙에 넣고, 규칙의 상태를 화면(인물·무기·물건·카메라·효과·표시)으로 옮긴다.
import * as THREE from 'three/webgpu';
import { ACCESSORIES, COUNTDOWN_TICKS, DT, FIRE_RADIUS, MOVES, PICKUP_RANGE, PLAYER_RADIUS, POWER_MAX, PROJECTILE_MOVES, RULES, STYLES, STYLE_IDS, TICK_RATE, TOOL_CHAIN, allowedAccessory, canAirFollow, canCharge, canTake, canTakeBack, createItem, isActiveAt, isCounter, isSuper, lerpAngle, powerFull, toolOf, wrapAngle, yawFromDir } from '@amp/shared';
import type { AccessoryId, Box, Item, ItemKind, MapId, MoveId, PState, Player, StyleId, ToolKind, WorldEvent } from '@amp/shared';
import { audio } from '../../../client/src/game/audio.ts';
import { MOVE_POSES } from '../../../client/src/game/poses.ts';
import type { PoseId } from '../../../client/src/game/poses.ts';
import { Animator } from '../actors/animator.ts';
import type { View } from '../actors/animator.ts';
import { makeFirstPerson } from '../actors/fighter.ts';
import type { Fighter } from '../actors/fighter.ts';
import { equip, stockTools, wield } from '../actors/weapons.ts';
import type { FxLayer } from '../render/fxlayer.ts';
import { BODY_LAYER } from '../render/pipeline.ts';
import { AccFx } from './accfx.ts';
import type { Doer } from './accfx.ts';
import { Controls } from './controls.ts';
import type { Accepts } from './controls.ts';
import { feel } from './feel.ts';
import { Fx } from './fx.ts';
import { Hud } from './hud.ts';
import type { Gear, Plate, Rival } from './hud.ts';
import { ACC_INTRO, FINISHERS, profileOf, STYLE_INTRO } from './profile.ts';
import { report } from './score.ts';
import type { Props } from './props.ts';
import { Session } from './session.ts';
import { ViewCamera } from './viewcamera.ts';

const KEYS = {
  first: '↑↓ 걷기 · ←→ 돌기 · 같은 방향키 두 번: 달리기 · C 약공 · X 강공 (누르고 있으면 더 세게) · V 점프 · X+C 막기 (막은 직후 C X 반격) · Z+X+C 기술 · Z 상대 보기 · C 물건 줍기 · R 뒤로 돌기 · T 시점 바꾸기',
  back: '방향키 움직이기 · 같은 방향키 두 번: 달리기 · C 약공 · X 강공 (누르고 있으면 더 세게) · V 점프 · X+C 막기 (막은 직후 C X 반격) · Z+X+C 기술 · Z 상대 보기 · C 물건 줍기 · Q E 화면 돌리기 · T 시점 바꾸기',
};
const SAVED = 'amp.fp.loadout';
const ATTACK_STATES: ReadonlySet<PState> = new Set<PState>(['attack', 'dashAttack', 'jumpAttack', 'special']);
/** 공격·기술을 바로 받는 상태. */
const FREE_STATES: ReadonlySet<PState> = new Set<PState>(['idle', 'walk', 'run', 'jump', 'fall']);
const ITEM_NAMES: Record<ItemKind, string> = {
  crate: '상자', heart: '체력약', bomb: '폭탄', barrel: '드럼통', acc: '장비', bat: '야구 방망이', sledge: '큰 망치', pistol: '권총', spray: '소화기',
  mine: '지뢰', flash: '섬광탄', molotov: '화염병', drink: '에너지 음료', vest: '보호 조끼', fire: '불',
};
/** 쥔 물건마다 C 를 누르면 하는 일. 적지 않은 것은 C 도 던지기다. */
const USES: Partial<Record<ItemKind, string>> = { bat: '휘두르기', sledge: '내려치기', pistol: '쏘기', spray: '뿜기', mine: '바닥에 놓기', drink: '마시기', vest: '입기' };
function holdPrompt(it: Item): string {
  const use = USES[it.kind], left = (toolOf(it.kind)?.uses ?? 1) > 1 ? ` · 남은 ${it.hp}번` : '';
  return `${ITEM_NAMES[it.kind]}${left} — ${use ? `C ${use} · X 던지기` : 'C X 던지기'} · F 내려놓기`;
}
/** 마시고, 입고, 놓는 자세. */
const USE_POSES: Partial<Record<ToolKind, [PoseId, PoseId]>> = { drink: ['drink', 'drink'], vest: ['wear', 'wear'], mine: ['place', 'place'] };
const NOTHING: Accepts = { act: false, light: false, heavy: false, takeBack: false, counter: false, skill: false, item: false, holding: false, charging: false };
/** 화면 밖 상대를 가장자리에 알려 주는 거리(m)와, 화면에 들어오는 반각·뒤로 치는 각(rad). */
const NEAR_RANGE = 7, VIEW_HALF = 0.9, BEHIND = 2.3;
/** 이 시간(초) 안에 다시 맞히면 연타로 센다. */
const COMBO_WINDOW = 1.6;
/** 자루나 날이 긴 악세서리. 1인칭에서 쉬는 자세로 화면 가운데를 가로지르지 않게 따로 든다. */
const LONG_ARMS: ReadonlySet<AccessoryId> = new Set<AccessoryId>(['greatsword', 'spear', 'staff', 'hammer', 'anchor', 'chain']);
/** 점프를 받는 상태. */
const JUMP_STATES: ReadonlySet<PState> = new Set<PState>(['idle', 'walk', 'run', 'land']);
/** 누운 채로 바로 일어나는 키를 지금 받는가. 그 전에 누른 키는 조작 쪽이 기억했다가 받을 수 있는 첫 틱에 넣는다. */
const canRise = (p: Player): boolean => p.state === 'down' && RULES.quickRiseAfter > 0 && p.t + 1 >= RULES.quickRiseAfter;
/**
 * 몸을 가누지 못하는 상태에서 눈높이(m)·고개를 드는 각(도)·기우는 각(도).
 * 수평선이 화면 안에 남아 있어야 한다. 하늘만 보이면 누가 어디서 오는지 모르는 채로 기다리게 된다.
 */
const KNOCKED: Partial<Record<PState, [number, number, number]>> = {
  held: [1.35, 5, 4], thrown: [1.2, 5, 11], launched: [1.2, 5, 11], down: [0.62, 9, 7], dead: [0.45, 8, 20], getup: [1.2, 0, 2], roll: [0.85, -6, 6],
};
/** Z 를 누르고 있을 때 바라볼 상대를 찾는 거리(m). */
const LOCK_RANGE = 12;
/** 약공 키로 줍지 않고 치는 거리(m). 이 안에 상대가 있으면 물건 위에 서 있어도 공격이 나간다. */
const FIGHT_RANGE = 1.9;
/** 붙어 있는 상대를 화면이 따라가는 거리(m)와 각(rad). */
const FOLLOW_RANGE = 3.2, FOLLOW_CONE = 0.75;
const UP = new THREE.Vector3(0, 1, 0);
/** 약공 키로 내는 반격의 자세. 맨손이면 직업마다 다르고, 악세서리를 들었으면 그 약공의 마지막 타처럼 휘두른다. */
const COUNTER_POSES: Record<StyleId, readonly [PoseId, PoseId]> = {
  fighter: ['uppercutWind', 'uppercut'], grappler: ['headbuttWind', 'headbutt'], speedster: ['roundWind', 'roundhouse'], heavy: ['bashWind', 'bash'], martial: ['roundWind', 'kickHigh'],
};
function counterPoses(p: Player): readonly [PoseId, PoseId] {
  const last = ACCESSORIES[p.acc].combo.at(-1)!;
  return p.acc === 'none' || PROJECTILE_MOVES[last] ? COUNTER_POSES[p.style] : MOVE_POSES[last];
}

/** 두 점을 잇는 선이 상자를 지나는가. */
function crosses(b: Box, from: THREE.Vector3, to: THREE.Vector3): boolean {
  let enter = 0, leave = 1;
  const pad = 0.12;
  for (const [p, q, min, max] of [[from.x, to.x, b.minX, b.maxX], [from.y, to.y, b.minY, b.maxY], [from.z, to.z, b.minZ, b.maxZ]] as const) {
    const d = q - p;
    if (Math.abs(d) < 1e-9) { if (p < min - pad || p > max + pad) return false; continue; }
    const t0 = (min - pad - p) / d, t1 = (max + pad - p) / d;
    enter = Math.max(enter, Math.min(t0, t1)); leave = Math.min(leave, Math.max(t0, t1));
  }
  return enter <= leave;
}

type Screen = 'select' | 'play' | 'paused' | 'result';
/** first 1인칭, back 뒤에서 보는 시점 (둘은 판 안에서 바꾼다). chase 는 내 몸을 바짝 뒤에서, over 는 맵 전체를 위에서 본다 (확인용). */
export type Cam = 'first' | 'back' | 'chase' | 'over';
/** 뒤에서 보는 시점: 물러난 거리·높이·바라보는 높이(m)와 시야각(도). */
const BACK = { away: 4.9, up: 4.5, look: 0.95, fov: 54 };
/** 내 몸을 가리는 벽이 비치는 정도(0 투명 ~ 1). */
const GHOST = 0.05;

interface Actor {
  fighter: Fighter;
  animator: Animator;
  prev: THREE.Vector3;
  cur: THREE.Vector3;
  yaw: number;
  state: PState;
  /** 지금 하는 동작과 그 동작이 지난 틱. 연타의 다음 타가 시작됐는지 본다. */
  move: MoveId | null;
  moveT: number;
  grounded: boolean;
  acc: AccessoryId | null;
  /** 손에 쥔 주운 물건. 없으면 악세서리를 들고 있다. */
  tool: ToolKind | null;
  /** 쥘 수 있는 물건을 미리 그려 뒀는가. */
  stocked: boolean;
  layer: number;
  /** 맞은 순간 밀려나 보이는 거리. 금방 0 으로 돌아온다. */
  recoil: THREE.Vector3;
  /** 마지막으로 맞았을 때 밀린 쪽. */
  shove: THREE.Vector3;
  /** 맞은 순간 몸이 밝아지는 정도 0~1. */
  flash: number;
  skins: THREE.MeshStandardMaterial[];
}

export interface MatchOptions {
  mapId: MapId;
  bots: number;
  seconds: number;
  /** 봇이 내 몸을 몬다 (검사용). 고르는 화면을 건너뛴다. */
  auto: boolean;
  /** 상대가 가만히 서 있다 (연타를 연습하거나 타격을 확인할 때). */
  still: boolean;
  /** 주소로 정한 시점. 없으면 지난번에 T 로 고른 것, 처음이면 뒤에서 보는 시점. */
  cam?: Cam;
  /** 주소로 정한 직업·악세서리 (검사용). 없으면 지난번에 고른 것. */
  style?: StyleId;
  acc?: AccessoryId;
}

export class Match {
  private session: Session;
  private readonly controls = new Controls();
  private readonly view: ViewCamera;
  private readonly hud = new Hud();
  private readonly fx: Fx;
  /** 악세서리마다 다른 궤적·명중·기술 효과. */
  private readonly accFx: AccFx;
  /** 한 번 만든 인물은 (자리, 직업)마다 두고 다시 쓴다. 새로 만들면 그 프레임이 끊긴다. */
  private readonly made = new Map<string, Actor>();
  private actors = new Map<number, Actor>();
  private staged: Actor | null = null;
  private stocking: Actor | null = null;
  private screen: Screen = 'select';
  private row = 0;
  private style: StyleId = 'fighter';
  private acc: AccessoryId = 'none';
  private lag = 0;
  private seq = 0;
  private hitstop = 0;
  private time = 0;
  private playedFor = 0;
  private warmFrames = 4;
  private eyeHeight = 1.6;
  private headBack = 0;
  private headTilt = 0;
  /** 넘어질 때 기우는 쪽. 때린 사람의 반대쪽이다. 1 오른쪽, -1 왼쪽. */
  private fallSide = 1;
  private endedAt = 0;
  private lostAt = 0;
  private lostTo = '';
  private countdownShown = -1;
  private combo = 0;
  private comboDamage = 0;
  private comboAt = 0;
  /** 필살기 게이지가 찬 때. 차 있지 않으면 -1. */
  private fullAt = -1;
  private readonly viewIn: View;
  private cam: Cam = 'back';
  /** 뒤에서 보는 카메라가 따라가는 자리. */
  private readonly camAt = new THREE.Vector3();
  /** 내 몸을 가릴 수 있는 벽·지붕·계단과, 방마다 벽에 붙은 소품. */
  private readonly covers: { mesh: THREE.Mesh; box: Box; alpha: number }[] = [];
  private readonly wallProps: { prop: THREE.Object3D; room: number }[] = [];
  /** 내 몸을 이 동작의 이 틱에 세워 둔다 (동작을 한 장씩 확인할 때). */
  hold: { move: MoveId; t: number } | null = null;
  private readonly camRight = new THREE.Vector3(1, 0, 0);
  private readonly camUp = new THREE.Vector3(0, 1, 0);
  private readonly eye = new THREE.Vector3();
  private readonly dir = new THREE.Vector3();
  private readonly scene: THREE.Scene;
  private readonly camera: THREE.PerspectiveCamera;
  private readonly makers: Record<StyleId, () => Fighter>;
  private readonly props: Props;
  private readonly options: MatchOptions;

  constructor(scene: THREE.Scene, camera: THREE.PerspectiveCamera, layer: FxLayer, makers: Record<StyleId, () => Fighter>, props: Props, options: MatchOptions) {
    this.scene = scene;
    this.camera = camera;
    this.makers = makers;
    this.props = props;
    this.options = options;
    this.view = new ViewCamera(camera);
    this.fx = new Fx(layer);
    this.accFx = new AccFx(this.fx, layer);
    this.accFx.onCharged = (id) => { if (id === this.session.myId) audio.play('charged'); };
    this.accFx.supers.onQuake = (at, power) => {
      const near = 1 - at.distanceTo(this.actors.get(this.session.myId)?.cur ?? at) / 16;
      if (near <= 0) return;
      this.view.shake(power * near);
      if (power >= 0.7) audio.play('explode');
    };
    this.viewIn = { eye: this.eye, dir: this.dir, height: this.eyeHeight, cam: { pitch: 0, yaw: 0, roll: 0 } };
    scene.traverse((o) => {
      if (o.userData.cover) this.covers.push({ mesh: o as THREE.Mesh, box: o.userData.cover as Box, alpha: 1 });
      if (o.userData.onWall !== undefined) this.wallProps.push({ prop: o, room: o.userData.onWall as number });
    });
    scene.add(this.fx.group, props.group);
    try {
      const saved = JSON.parse(localStorage.getItem(SAVED) ?? '{}') as { style?: StyleId; acc?: AccessoryId; view?: Cam };
      if (saved.style && STYLE_IDS.includes(saved.style)) this.style = saved.style;
      if (saved.acc) this.acc = allowedAccessory(this.style, saved.acc);
      if (saved.view === 'first') this.cam = 'first';
    } catch { /* 저장소를 못 쓰면 기본값 */ }
    if (options.cam) this.cam = options.cam;
    this.controls.direct = this.cam === 'back';
    this.hud.aim(this.cam === 'first');
    if (options.style) this.style = options.style;
    if (options.acc) this.acc = allowedAccessory(this.style, options.acc);
    addEventListener('keydown', (e) => this.onKey(e));
    // 다른 창이나 탭으로 가면 멈춘다. 돌아왔을 때 맞고 있지 않도록
    const leave = () => { if (this.screen === 'play' && !this.options.auto) this.pause(); };
    addEventListener('blur', leave);
    document.addEventListener('visibilitychange', () => { if (document.hidden) leave(); });
    this.session = this.newSession();
    if (options.auto) this.screen = 'play';
    else if (matchMedia('(any-pointer: fine)').matches) this.showSelect();
    // 손가락으로만 쓰는 기기: 키보드가 없으면 할 수 없다고 먼저 알린다
    else this.hud.showPanel('컴퓨터에서 열어 주세요', '키보드로 하는 게임이라 휴대폰에서는 할 수 없습니다', null, 0, { label: '그래도 열기', onClick: () => this.showSelect() });
  }

  // ── 흐름 ──

  private onKey(e: KeyboardEvent): void {
    if (e.target instanceof HTMLInputElement) return; // 순위표의 닉네임 칸에 쓰는 중
    if (e.code === 'KeyM' && !e.repeat) { this.hud.log(audio.toggleMute() ? '소리를 껐습니다' : '소리를 켰습니다'); return; }
    if (e.code === 'KeyT' && !e.repeat && (this.cam === 'first' || this.cam === 'back')) { this.switchView(); return; }
    if (this.screen === 'select') {
      const accs = STYLES[this.style].accessories;
      const step = e.code === 'ArrowRight' ? 1 : e.code === 'ArrowLeft' ? -1 : 0;
      if (step) {
        if (this.row === 0) this.pick(0, (STYLE_IDS.indexOf(this.style) + step + STYLE_IDS.length) % STYLE_IDS.length);
        else this.pick(1, (accs.indexOf(this.acc) + step + accs.length) % accs.length);
      } else if (e.code === 'ArrowUp' || e.code === 'ArrowDown') { this.row = 1 - this.row; this.showSelect(); }
      else if (e.code === 'Enter') this.begin();
      else return;
      e.preventDefault();
    } else if (this.screen === 'play') {
      if (e.code === 'Escape' && !this.options.auto) this.pause();
    } else if (this.screen === 'paused') {
      if (e.code === 'Enter' || e.code === 'Escape') this.resume();
      else if (e.code === 'Backspace') this.showSelect();
    } else if (e.code === 'Enter') this.begin();
    else if (e.code === 'Backspace') this.showSelect();
  }

  private pick(row: number, index: number): void {
    this.row = row;
    if (row === 0) { this.style = STYLE_IDS[index]!; this.acc = allowedAccessory(this.style, this.acc); }
    else this.acc = STYLES[this.style].accessories[index] ?? 'none';
    // 고른 직업의 몸과 악세서리를 바로 손에 들려 보여 준다
    this.session = this.newSession();
    this.showSelect();
  }

  private showSelect(): void {
    this.screen = 'select';
    this.controls.setActive(false);
    const accs = STYLES[this.style].accessories;
    this.hud.showSelect(
      this.row,
      STYLE_IDS.map((id) => ({ name: STYLES[id].name, desc: STYLE_INTRO[id] })), STYLE_IDS.indexOf(this.style),
      accs.map((id) => ({ name: ACCESSORIES[id].name, desc: ACC_INTRO[id] })), accs.indexOf(this.acc),
      profileOf(this.style, this.acc).bars, [...profileOf(this.style, this.acc).traits, `필살기 ${FINISHERS[this.acc].join(': ')}`],
      (row, index) => this.pick(row, index), () => this.begin(),
    );
  }

  /** 고른 직업과 악세서리로 새 판을 연다. */
  private begin(): void {
    this.save();
    audio.unlock();
    this.session = this.newSession();
    this.hud.hidePanel();
    this.screen = 'play';
    this.controls.setActive(!this.options.auto);
    if (this.playedFor < 14) this.hud.hint(KEYS[this.controls.direct ? 'back' : 'first']);
  }

  private save(): void {
    try { localStorage.setItem(SAVED, JSON.stringify({ style: this.style, acc: this.acc, view: this.cam })); } catch { /* 저장 없이 계속 */ }
  }

  /** 1인칭 ↔ 뒤에서 보는 시점. 판은 그대로 이어지고 내 몸과 조작만 바뀐다. */
  private switchView(): void {
    this.cam = this.cam === 'first' ? 'back' : 'first';
    const back = this.cam === 'back', id = this.session.myId, me = this.session.world.players[id], old = this.actors.get(id);
    this.controls.direct = back;
    if (me && old) {
      const next = this.make(id, me.style);
      old.fighter.group.visible = false;
      next.prev.copy(old.prev); next.cur.copy(old.cur);
      Object.assign(next, { yaw: me.yaw, state: old.state, move: old.move, moveT: old.moveT, grounded: old.grounded });
      this.actors.set(id, next);
      // 1인칭으로 돌아오면 몸이 보던 쪽을 본다
      if (!back) this.controls.yaw = me.yaw;
      this.camAt.copy(next.cur);
    }
    this.hud.aim(!back);
    this.hud.log(back ? '뒤에서 보는 시점' : '1인칭 시점');
    this.playedFor = 0;
    if (this.screen === 'play') this.hud.hint(KEYS[back ? 'back' : 'first']);
    this.save();
  }

  private pause(): void {
    this.screen = 'paused';
    this.controls.setActive(false);
    this.hud.showPanel('멈춤', '잠시 멈췄습니다', null, 0, { label: '이어서 하기', onClick: () => this.resume() }, 'Enter 이어서 하기 · Backspace 직업 바꾸기 · M 소리 켜고 끄기');
  }

  private resume(): void {
    this.screen = 'play';
    this.controls.setActive(true);
    this.hud.hidePanel();
  }

  private newSession(): Session {
    const session = new Session({ mapId: this.options.mapId, modeId: 'ffa_survival', seconds: this.options.seconds, bots: this.options.bots, name: '나', style: this.style, acc: this.acc, still: this.options.still });
    for (const actor of this.actors.values()) actor.fighter.group.visible = false;
    this.actors = new Map();
    for (const p of session.world.players) {
      if (!p) continue;
      const actor = this.make(p.id, p.style);
      actor.prev.set(p.pos.x, p.pos.y, p.pos.z);
      actor.cur.copy(actor.prev);
      actor.yaw = p.yaw;
      actor.state = p.state;
      actor.fighter.group.visible = true;
      this.actors.set(p.id, actor);
    }
    this.controls.yaw = session.world.players[session.myId]!.yaw;
    this.camAt.copy(this.actors.get(session.myId)!.cur);
    this.props.clear();
    this.fx.clear(); this.accFx.clear();
    this.props.tick(session.world.items, session.world.projectiles);
    this.lag = 0; this.hitstop = 0; this.endedAt = 0; this.lostAt = 0; this.lostTo = ''; this.countdownShown = -1;
    this.combo = 0; this.hud.combo(0, 0);
    return session;
  }

  private make(id: number, style: StyleId): Actor {
    const first = id === 0 && this.cam === 'first';
    // 1인칭 몸은 머리를 접고 따로 그린다. 밖에서 볼 때의 온전한 몸과 같이 쓸 수 없다
    const key = first ? `${id}:${style}:eyes` : `${id}:${style}`;
    let actor = this.made.get(key);
    if (!actor) {
      const fighter = this.makers[style]();
      if (first) makeFirstPerson(fighter);
      fighter.group.visible = false;
      this.scene.add(fighter.group);
      const skins: THREE.MeshStandardMaterial[] = [];
      if (!first) fighter.group.traverse((o) => { const mesh = o as THREE.SkinnedMesh; if (mesh.isSkinnedMesh) skins.push(mesh.material as THREE.MeshStandardMaterial); });
      actor = { fighter, animator: new Animator(fighter), prev: new THREE.Vector3(), cur: new THREE.Vector3(), yaw: 0, state: 'idle', move: null, moveT: 0, grounded: true, acc: null, tool: null, stocked: false, layer: first ? BODY_LAYER : 0, recoil: new THREE.Vector3(), shove: new THREE.Vector3(), flash: 0, skins };
      this.made.set(key, actor);
    }
    return actor;
  }

  /**
   * 판이 돌지 않는 동안(고르기·카운트다운·결과) 아직 없는 인물을 한 프레임에 하나씩 만들어 한 번 그려 둔다.
   * 봇의 직업은 판마다 바뀌어서, 안 해 두면 새 판을 여는 프레임이 끊긴다.
   */
  private prebuild(): void {
    if (this.staged) { this.staged.fighter.group.visible = false; this.staged = null; }
    if (this.stocking) { stockTools(this.stocking.fighter, this.stocking.layer, false); this.stocking = null; }
    // 지금 나와 있는 인물부터 손에 쥘 물건을 미리 그려 둔다
    const bare = [...this.actors.values()].find((a) => !a.stocked && a.fighter.group.visible);
    if (bare) { bare.stocked = true; stockTools(bare.fighter, bare.layer, true); this.stocking = bare; return; }
    for (let id = 0; id <= this.options.bots && id < 8; id++) {
      for (const style of STYLE_IDS) {
        if (this.made.has(id === 0 && this.cam === 'first' ? `${id}:${style}:eyes` : `${id}:${style}`)) continue;
        const actor = this.make(id, style);
        // 화면 밖 먼 아래에 한 프레임 보이게 둬서 셰이더를 만들어 둔다 (내 몸은 월드에 가려지지 않으니 화면 안에 두면 비친다)
        actor.fighter.group.position.set(0, -600, 0);
        actor.fighter.group.visible = true;
        this.staged = actor;
        actor.stocked = true; stockTools(actor.fighter, actor.layer, true); this.stocking = actor;
        return;
      }
    }
  }

  /** 1인칭으로 보고 있는가. */
  get eyes(): boolean { return this.cam === 'first'; }

  /** 검사 도구가 부른다. 내 몸(who 를 주면 그 사람)을 그 자리로 옮긴다. */
  put(x: number, y: number, z: number, yaw: number, who = this.session.myId): void {
    const p = this.session.world.players[who];
    if (!p) return;
    Object.assign(p.pos, { x, y, z }); p.vel.x = p.vel.y = p.vel.z = 0; p.yaw = yaw;
    if (who === this.session.myId) this.controls.yaw = yaw;
  }

  /** 검사용: 내 필살기 게이지를 채운다. */
  fill(): void { const me = this.session.world.players[this.session.myId]; if (me) me.power = POWER_MAX; }

  /** 검사 도구가 부른다. 물건을 내 발밑에 놓는다. */
  drop(kind: ItemKind): void {
    const world = this.session.world, me = world.players[this.session.myId];
    if (me) world.items.push(createItem(world.nextItemId++, kind, me.pos.x + Math.sin(me.yaw) * 0.5, me.pos.y, me.pos.z + Math.cos(me.yaw) * 0.5));
  }

  /** 검사 도구가 읽는 상태. 입력은 실제 키 이벤트로 넣고, 결과만 여기서 읽는다. */
  probe(): { screen: Screen; phase: string; tick: number; style: StyleId; acc: AccessoryId; me: { x: number; y: number; z: number; yaw: number; state: string; move: string | null; hp: number; alive: boolean; holding: number; tool: string | null; left: number; cooldown: number } | null; crates: [number, number][]; foes: [number, number, number][]; combo: number; cam: Cam; camYaw: number; body: [number, number] | null; pitch: number; foot: [number, number] | null } {
    const world = this.session.world, me = world.players[this.session.myId];
    return {
      screen: this.screen, phase: world.phase, tick: world.tick, style: this.style, acc: this.acc,
      me: me ? { x: me.pos.x, y: me.pos.y, z: me.pos.z, yaw: me.yaw, state: me.state, move: me.move, hp: me.hp, alive: me.alive, holding: me.holding, tool: world.heldKind(me), left: world.items.find((it) => it.id === me.holding)?.hp ?? 0, cooldown: me.cooldown } : null,
      crates: world.items.filter((it) => it.kind === 'crate' && it.heldBy < 0 && !it.airborne).map((it) => [it.x, it.z]),
      foes: world.players.flatMap((q): [number, number, number][] => (q && q !== me && q.alive ? [[q.pos.x, q.pos.z, q.pos.y]] : [])),
      combo: this.combo,
      cam: this.cam, camYaw: this.controls.yaw,
      // 뒤에서 볼 때 내 몸(가슴)이 화면 어디에 있는가
      body: this.cam === 'back' ? this.onScreen('spine_02') : null,
      // 화면에 실제로 나간 것: 카메라가 숙인 각(도)과 오른발이 화면 어디에 있는가(-1~1, 안 보이면 null)
      pitch: THREE.MathUtils.radToDeg(this.camera.rotation.x),
      foot: this.onScreen('foot_r'),
    };
  }

  private onScreen(bone: string): [number, number] | null {
    const mine = this.actors.get(this.session.myId);
    if (!mine) return null;
    const at = mine.fighter.rig.pos(bone).project(this.camera);
    return at.z < 1 && Math.abs(at.x) < 1 && Math.abs(at.y) < 1 ? [at.x, at.y] : null;
  }

  /** 코앞에서 터지는 효과는 그대로 그리면 화면을 덮는다. 가까울수록 줄인다. */
  private nearSize(at: THREE.Vector3): number { return THREE.MathUtils.clamp(at.distanceTo(this.camera.position) / 3.5, 0.3, 1); }

  private name(id: number): string { return this.session.world.players[id]?.name ?? ''; }

  // ── 한 프레임 ──

  private onEvent(e: WorldEvent, me: Player | undefined): void {
    const myId = this.session.myId;
    switch (e.t) {
      case 'hit': {
        const at = new THREE.Vector3(e.x, e.y, e.z);
        const mine = e.a === myId, onMe = e.v === myId;
        const players = this.session.world.players;
        const attacker = players[e.a], struck = players[e.v], victim = this.actors.get(e.v);
        // 맞은 사람이 밀려나 보이는 쪽: 때린 사람에게서 멀어지는 쪽
        const away = new THREE.Vector3();
        if (attacker && struck) away.set(struck.pos.x - attacker.pos.x, 0, struck.pos.z - attacker.pos.z).normalize();
        if (e.kind === 'guard') {
          this.accFx.block(struck, at, this.nearSize(at));
          if (victim && !onMe) victim.recoil.addScaledVector(away, 0.07);
          if (mine || onMe) { audio.play('guard'); this.view.shake(0.25); }
          break;
        }
        // 규칙이 주는 자리는 둘 사이의 허리 높이라 1인칭에서는 화면 아래로 벗어난다. 내 타격은 상대 가슴 앞에 그린다
        if (mine && victim && struck) at.set(struck.pos.x, struck.pos.y + victim.fighter.height * 0.78, struck.pos.z).addScaledVector(away, -0.36);
        // 무거운 한 방일수록 크게 울린다: 피해 5 짜리 단검과 17 짜리 해머가 같은 느낌이면 무기가 구별되지 않는다
        const power = e.big && e.launch ? 1.25 : THREE.MathUtils.clamp(e.dmg / 16 + (e.launch ? 0.2 : 0), 0.3, 1);
        this.accFx.hit(attacker, this.actors.get(e.a)?.tool ?? null, at, power, { dir: away, right: this.camRight, up: this.camUp, size: this.nearSize(at) * (e.big && e.launch ? 1.5 : 1) }, e.big);
        audio.play(e.kind === 'guardBreak' ? 'guardBreak' : power > 0.62 ? 'heavy' : 'hit');
        if (victim && struck) {
          victim.shove.set(struck.vel.x, 0, struck.vel.z);
          if (victim.shove.length() < 0.3) victim.shove.copy(away);
          victim.shove.normalize();
        }
        if (victim && (!onMe || this.cam !== 'first')) {
          // 맞은 몸: 맞는 자세를 바로 잡고, 순간 밝아지며 밀려난다
          victim.animator.snap();
          victim.flash = 1;
          victim.recoil.addScaledVector(away, 0.1 + power * 0.2);
        }
        if (mine || onMe) {
          // 내가 낀 타격만 판을 잠깐 세운다. 남의 타격까지 세우면 화면이 끊겨 보인다
          // 잇달아 때리는 필살기는 타마다 오래 세우면 느려 보인다. 마지막 타만 길게 세운다
          this.hitstop = Math.max(this.hitstop, (feel.hitStop / 1000) * (e.big && !e.launch ? 0.18 : 0.35 + power * 0.65));
          this.view.shake(onMe ? 0.4 + power * 0.6 : 0.2 + power * 0.6);
        }
        if (mine && !onMe) {
          audio.play('land'); // 낮고 둔탁한 소리를 겹쳐 내 타격에 무게를 준다
          this.view.impact(0.3 + power * 0.7);
          this.hud.marker(power > 0.62);
          if (e.dmg > 0) {
            this.combo = this.time - this.comboAt < COMBO_WINDOW ? this.combo + 1 : 1;
            this.comboDamage = this.combo === 1 ? e.dmg : this.comboDamage + e.dmg;
            this.comboAt = this.time;
            this.hud.combo(this.combo, Math.round(this.comboDamage));
          }
        }
        if (onMe && me) {
          this.combo = 0; this.hud.combo(0, 0);
          if (attacker) {
            // 때린 쪽이 정면에서 왼쪽으로 몇 rad 인가. 고개는 그 반대로 밀린다
            const rel = wrapAngle(Math.atan2(attacker.pos.x - me.pos.x, attacker.pos.z - me.pos.z) - this.controls.yaw);
            this.hud.hitFrom(-rel);
            if (e.launch) this.fallSide = Math.sin(rel) >= 0 ? 1 : -1;
            const amount = 2.5 + power * 5;
            if (this.cam === 'first') this.view.jolt(Math.cos(rel) * amount, -Math.sin(rel) * amount, Math.sin(rel) * amount * 0.6);
          }
        }
        break;
      }
      case 'ko': {
        audio.play('ko');
        const attacker = e.a >= 0 ? this.name(e.a) : '';
        this.hud.log(e.cause !== 'fall' ? `${attacker} ▸ ${this.name(e.v)} 쓰러뜨림` : attacker ? `${attacker} ▸ ${this.name(e.v)} 떨어뜨림` : `${this.name(e.v)} 떨어짐`);
        if (e.v === myId) {
          this.lostTo = e.cause === 'fall'
            ? (attacker ? `${attacker}에게 밀려 옥상 밖으로 떨어졌습니다` : '옥상 밖으로 떨어졌습니다')
            : `${attacker}에게 맞아 쓰러졌습니다`;
          this.view.shake(1);
        }
        break;
      }
      case 'explode': {
        const at = new THREE.Vector3(e.x, e.y + 0.5, e.z);
        this.fx.explosion(at, 3);
        audio.play('explode');
        if (me) this.view.shake(Math.max(0, 1.2 - at.distanceTo(this.eye) / 9));
        break;
      }
      case 'toolBreak': this.fx.dustAt(new THREE.Vector3(e.x, e.y, e.z), 0.4); if (e.id === myId) { audio.play('guardBreak'); this.hud.log(`${ITEM_NAMES[e.kind]} 다 씀`); } break;
      case 'use':
        if (e.id !== myId) break;
        audio.play(e.kind === 'mine' ? 'land' : 'heal');
        if (e.kind !== 'mine') this.hud.log(e.kind === 'drink' ? '빨라졌습니다' : '피해가 반으로 줄어듭니다');
        break;
      case 'flash': {
        const at = new THREE.Vector3(e.x, e.y + 0.4, e.z);
        this.fx.blaze(at);
        if (at.distanceTo(this.camera.position) < 14) audio.play('explode');
        if (e.mask & (1 << myId)) this.hud.blind();
        break;
      }
      case 'ignite': this.fx.dustAt(new THREE.Vector3(e.x, e.y, e.z), 0.6); audio.play('guardBreak'); break;
      case 'crateBreak': this.fx.dustAt(new THREE.Vector3(e.x, e.y, e.z), 0.8); audio.play('hit'); break;
      case 'pickup': if (e.id === myId) audio.play('pickup'); break;
      case 'equip': if (e.id === myId) this.hud.log(`${ACCESSORIES[e.acc].name} 장착`); break;
      case 'heal': if (e.id === myId) { audio.play('heal'); this.hud.log(`체력 +${e.amount}`); } break;
      case 'pad': if (e.id === myId) { audio.play('jump'); this.view.punch(0.6); } break;
      case 'shot': {
        if (e.id === myId || e.move === 'pistolShot') audio.play('shot');
        break;
      }
      case 'respawn': {
        // 먼 자리로 옮겨 왔다. 앞 자리에서 미끄러져 오는 것처럼 보이지 않게 바로 놓는다
        const actor = this.actors.get(e.id);
        if (actor) actor.prev.copy(actor.cur);
        if (e.id === myId && me) { this.controls.yaw = me.yaw; if (actor) this.camAt.copy(actor.cur); }
        if (!e.fell) break;
        if (e.id === myId) { audio.play('guardBreak'); this.view.shake(0.8); this.hud.log(`떨어져서 체력 -${e.fell.lost}`); }
        else this.hud.log(e.fell.by >= 0 ? `${this.name(e.fell.by)} ▸ ${this.name(e.id)} 떨어뜨림` : `${this.name(e.id)} 떨어짐`);
        break;
      }
      case 'phase': if (e.phase === 'play') { audio.play('go'); this.hud.say('시작!', '', 700, performance.now()); } break;
      case 'end': audio.play('end'); this.endedAt = this.time; break;
      default: break;
    }
  }

  /** 가장 가까운 상대. ok 는 정면에서 왼쪽으로 몇 rad 인지(rel)와 거리를 보고 고를지 정한다. */
  private nearest(me: Player, reach: number, ok: (rel: number) => boolean): number | null {
    let best: number | null = null, bestD = reach;
    for (const q of this.session.world.players) {
      if (!q || q === me || !q.alive || q.state === 'dead' || q.state === 'down' || Math.abs(q.pos.y - me.pos.y) > 1.6) continue;
      const dx = q.pos.x - me.pos.x, dz = q.pos.z - me.pos.z, d = Math.hypot(dx, dz);
      if (d > bestD || d < 1e-6) continue;
      const to = yawFromDir(dx, dz);
      if (!ok(wrapAngle(to - this.controls.yaw))) continue;
      best = to; bestD = d;
    }
    return best;
  }

  /**
   * 한 타를 시작할 때 화면을 칠 상대 쪽으로 돌린다.
   * ← 나 → 를 누른 채 치면 그쪽에서 가장 가까운 상대에게 바로 돌아선다. 아니면 정면 55도 안의 가까운 상대를 본다.
   */
  private aimAt(me: Player): void {
    const reach = Math.max(MOVES[me.move ?? 'jab'].reach, 1) * 1.6 + PLAYER_RADIUS + 0.4;
    const side = this.controls.turnKey();
    const to = (side !== 0 ? this.nearest(me, reach, (rel) => rel * side > 0.12 && rel * side < 2.8) : null) ?? this.nearest(me, reach, (rel) => Math.abs(rel) < 0.96);
    if (to !== null) this.controls.assistTo(to);
  }

  /** Z 를 누르고 있는 동안 가까운 상대 쪽을 본다. 뒤에서 볼 때는 몸이 볼 쪽을 돌려주고, 1인칭에서는 화면을 돌린다. */
  private lockOn(me: Player | undefined): number | null {
    if (!me || !me.alive || !this.controls.locking) return null;
    const to = this.nearest(me, LOCK_RANGE, () => true);
    if (to !== null && this.cam === 'first') this.controls.assistTo(to);
    return to;
  }

  /** 붙어서 싸우는 동안 화면이 앞의 상대를 따라간다. 달리는 중에는 가는 길이 휘지 않게 두고 본다. */
  private followFoe(me: Player, dt: number): void {
    if (this.cam !== 'first' || this.options.auto || this.screen !== 'play' || me.state === 'run' || !me.alive) return;
    const to = this.nearest(me, FOLLOW_RANGE, (rel) => Math.abs(rel) < FOLLOW_CONE);
    if (to !== null) this.controls.follow(to, dt);
  }

  /** 지금 규칙이 받는 입력. 받지 못하는 동안 누른 키는 조작 쪽이 잠깐 기억한다. */
  private accepts(p: Player | undefined): Accepts {
    if (!p) return NOTHING;
    const item = p.holding < 0 && p.grounded && FREE_STATES.has(p.state) && this.itemNear(p) !== null && this.nearest(p, FIGHT_RANGE, () => true) === null;
    return { ...this.receives(p), takeBack: canTakeBack(p), counter: p.counterT > 0, skill: powerFull(p) || (p.cooldown <= 0 && p.holding < 0), item, holding: p.holding >= 0, charging: canCharge(p) };
  }

  /** 손이 닿는 곳에 있는 물건. */
  private itemNear(me: Player): Item | null {
    return this.session.world.items.find((it) => canTake(it) && (it.kind !== 'acc' || allowedAccessory(me.style, it.acc) === it.acc) && Math.hypot(it.x - me.pos.x, it.z - me.pos.z) < PICKUP_RANGE && Math.abs(it.y - me.pos.y) < 1.2) ?? null;
  }

  private receives(p: Player): Pick<Accepts, 'act' | 'light' | 'heavy'> {
    if (FREE_STATES.has(p.state) || (p.state === 'land' && p.t + 1 >= p.landTicks)) return { act: true, light: true, heavy: true };
    // 누워 있을 때 공격 키는 바로 일어나는 키다
    if (p.state === 'down') return canRise(p) ? { act: false, light: true, heavy: true } : NOTHING;
    // 가드 중에는 막은 직후의 반격만 받는다
    if (p.state === 'guard') return p.counterT > 0 ? { act: false, light: true, heavy: true } : NOTHING;
    if (canAirFollow(p)) return { act: false, light: true, heavy: true };
    if (p.state === 'attack' && p.move && !isCounter(p) && p.t + 1 >= MOVES[p.move].startup) {
      const acc = ACCESSORIES[p.acc], style = STYLES[p.style], bare = p.acc === 'none';
      if (p.chain === TOOL_CHAIN) return { act: false, light: p.comboIdx < (toolOf(this.session.world.heldKind(p))?.chain.length ?? 0) - 1, heavy: false };
      const chain = p.chain === 1 ? (bare ? style.heavy : acc.heavy) : (bare ? style.combo : acc.combo);
      const next = p.comboIdx < chain.length - 1;
      // 약공 사슬 중 강공은 마무리 타로 넘어간다
      return { act: false, light: p.chain === 0 && next, heavy: p.chain === 1 ? next : !acc.ranged };
    }
    return NOTHING;
  }

  private gear(me: Player): Gear {
    const acc = ACCESSORIES[me.acc], style = STYLES[me.style];
    const total = (me.acc === 'none' ? style.specialCooldownSec : acc.specialCooldownSec) * TICK_RATE;
    const ammo = acc.ammo > 0 ? (me.reload > 0 ? '재장전 중' : `탄 ${me.ammo}`) : me.cooldown > 0 ? `${Math.ceil(me.cooldown / TICK_RATE)}초` : '쓸 수 있음';
    const left = (name: string, ticks: number) => (ticks > 0 ? ` · ${name} ${Math.ceil(ticks / TICK_RATE)}초` : '');
    const buffs = left('빨라짐', me.haste) + (me.vest > 0 ? ` · 보호 조끼 ${me.vest}` : '') + left('불붙음', me.burn) + left('느려짐', me.slow) + left('발 묶임', me.bound) + left('빈틈', me.open) + (me.heat > 0 ? ` · 연타 피해 +${Math.round(me.heat * (RULES.traits[me.acc]?.heat?.step ?? 0) * 100)}%` : '');
    return { style: style.name + buffs, acc: acc.name, cooldown: Math.min(1, me.cooldown / total), ammo, finisher: FINISHERS[me.acc][0], power: me.power / POWER_MAX };
  }

  /** 내 몸을 가리는 벽을 비치게 한다. 카메라를 벽 앞으로 당기면 옆을 지날 때마다 화면이 튄다. at 은 내 발밑이고, 1인칭이면 null. */
  private fadeCovers(dt: number, at: THREE.Vector3 | null): void {
    const eye = this.camera.position, feet = new THREE.Vector3(), head = new THREE.Vector3();
    if (at) { feet.set(at.x, at.y + 0.3, at.z); head.set(at.x, at.y + 1.6, at.z); }
    const ghosted = new Set<number>();
    for (const cover of this.covers) {
      const hides = !!at && (crosses(cover.box, feet, eye) || crosses(cover.box, head, eye)) && cover.box.maxY > at.y + 0.1;
      const want = hides ? GHOST : 1;
      cover.alpha += (want - cover.alpha) * (1 - Math.exp(-14 * dt));
      if (Math.abs(want - cover.alpha) < 0.01) cover.alpha = want;
      (cover.mesh.material as THREE.Material).opacity = cover.alpha;
      if (cover.alpha < 0.6 && cover.box.room !== undefined) ghosted.add(cover.box.room);
    }
    for (const { prop, room } of this.wallProps) prop.visible = !ghosted.has(room);
  }

  /** 뒤에서 보는 카메라. 몸이 도는 쪽을 따라 돌지 않는다 — 따라 돌면 어지럽고, 누른 방향키의 뜻이 도는 동안 바뀐다. */
  private lookFromBehind(dt: number, me: Player, mine: Actor): void {
    const at = mine.fighter.group.position, yaw = this.controls.yaw;
    // 뛰어오르거나 날아갈 때 화면이 같이 튀지 않게 높이는 느리게 따라간다
    this.camAt.x += (at.x - this.camAt.x) * (1 - Math.exp(-14 * dt));
    this.camAt.z += (at.z - this.camAt.z) * (1 - Math.exp(-14 * dt));
    this.camAt.y += (at.y - this.camAt.y) * (1 - Math.exp(-5 * dt));
    // 틈으로 떨어질 때는 옥상 높이에 남아 내려다본다. 따라 내려가면 건물 벽만 보인다
    const level = Math.max(this.camAt.y, 0);
    const target = new THREE.Vector3(this.camAt.x + Math.sin(yaw) * 0.7, this.camAt.y + BACK.look, this.camAt.z + Math.cos(yaw) * 0.7);
    const want = new THREE.Vector3(this.camAt.x - Math.sin(yaw) * BACK.away, level + BACK.up, this.camAt.z - Math.cos(yaw) * BACK.away);
    const down = Math.atan2(want.y - target.y, Math.hypot(want.x - target.x, want.z - target.z));
    this.view.update(dt, { eye: want, yaw, pitch: -down, speed: 0, runAmount: me.state === 'run' || me.state === 'dashAttack' ? 0.6 : 0, onGround: false, strafe: 0, lean: { pitch: 0, yaw: 0, roll: 0 }, fov: BACK.fov });
  }

  frame(dt: number): void {
    const world = this.session.world, myId = this.session.myId;
    this.time += dt;
    this.controls.update(dt);

    if (this.screen === 'play' && !this.session.ranking) {
      this.playedFor += dt;
      if (this.playedFor > 14) this.hud.hint('');
      if (this.hitstop > 0) this.hitstop -= dt;
      else this.lag += Math.min(dt, 0.1) * feel.pace;
      let steps = 0;
      while (this.lag >= DT && steps < 6) {
        for (const actor of this.actors.values()) actor.prev.copy(actor.cur);
        const self = world.players[myId];
        const canJump = !!self && self.grounded && (JUMP_STATES.has(self.state) || canRise(self));
        // 자동 조종(검사용)은 봇이 내 몸을 몰고, 화면은 몸이 보는 쪽을 따라간다
        this.session.tick(this.options.auto ? this.session.autopilot() : this.controls.sample(++this.seq, canJump, this.accepts(self), this.lockOn(self)));
        for (const p of world.players) { if (p) this.actors.get(p.id)?.cur.set(p.pos.x, p.pos.y, p.pos.z); }
        this.props.tick(world.items, world.projectiles);
        this.lag -= DT;
        steps++;
      }
      if (steps === 6) this.lag = 0;
    }
    if (this.screen !== 'play' || world.phase === 'countdown') this.prebuild();
    const me = world.players[myId];
    if (this.options.auto && me && this.cam !== 'back') this.controls.yaw = lerpAngle(this.controls.yaw, me.yaw, 1 - Math.exp(-8 * dt));
    for (const e of this.session.drain()) this.onEvent(e, me);
    if (this.combo > 0 && this.time - this.comboAt > COMBO_WINDOW) { this.combo = 0; this.hud.combo(0, 0); }

    if (this.screen === 'play' && world.phase === 'countdown') {
      const left = Math.ceil((COUNTDOWN_TICKS - world.phaseT) / TICK_RATE);
      if (left !== this.countdownShown && left > 0) { this.countdownShown = left; this.hud.say(String(left)); audio.play('tick'); }
    }

    const alpha = Math.min(1, this.lag / DT);
    const carried = new Map<number, THREE.Vector3>();
    const plates: Plate[] = [];
    const spot = new THREE.Vector3();
    const first = this.cam === 'first';

    const mine = this.actors.get(myId);
    const knocked = me ? KNOCKED[me.state] : undefined;
    const ease = 1 - Math.exp(-10 * dt);
    this.eyeHeight += ((knocked ? knocked[0] : mine?.fighter.eye.y ?? 1.6) - this.eyeHeight) * ease;
    this.headBack += (THREE.MathUtils.degToRad(knocked ? knocked[1] : 0) - this.headBack) * ease;
    this.headTilt += (THREE.MathUtils.degToRad(knocked ? -knocked[2] * this.fallSide : 0) - this.headTilt) * ease;
    if (me && !knocked) this.followFoe(me, dt);
    const yaw = this.controls.yaw, pitch = this.headBack;
    this.dir.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));

    for (const p of world.players) {
      const actor = p && this.actors.get(p.id);
      if (!p || !actor) continue;
      const isMe = p.id === myId;
      const group = actor.fighter.group;
      // 탈락한 사람은 잠깐 누워 있다가 사라진다
      group.visible = p.alive || p.state !== 'dead' || p.t < 150;
      group.position.lerpVectors(actor.prev, actor.cur, alpha);
      if (actor.recoil.lengthSq() > 1e-6) { group.position.add(actor.recoil); actor.recoil.multiplyScalar(Math.exp(-15 * dt)); }
      if (actor.flash > 0) {
        actor.flash = Math.max(0, actor.flash - dt / 0.16);
        const glow = actor.flash * actor.flash * 0.3;
        for (const skin of actor.skins) skin.emissive.setRGB(glow, glow * 0.93, glow * 0.82);
      }
      actor.yaw = isMe && first ? yaw : lerpAngle(actor.yaw, p.yaw, 1 - Math.exp(-24 * dt));
      group.rotation.y = actor.yaw;
      const kind = world.heldKind(p), tool = toolOf(kind) ? kind as ToolKind : null;
      if (actor.acc !== p.acc || actor.tool !== tool) {
        if (tool) wield(actor.fighter, tool, actor.layer); else equip(actor.fighter, p.acc, actor.layer, actor.layer === BODY_LAYER);
        actor.acc = p.acc; actor.tool = tool;
      }
      const carrying = p.holding >= 0 && !tool;
      const speed = Math.hypot(p.vel.x, p.vel.z);
      if (p.state === 'thrown' && actor.state !== 'thrown') actor.shove.set(p.vel.x, 0, p.vel.z).normalize();
      const shove = actor.shove.lengthSq() > 0.5 ? { x: actor.shove.x * Math.cos(actor.yaw) - actor.shove.z * Math.sin(actor.yaw), z: actor.shove.x * Math.sin(actor.yaw) + actor.shove.z * Math.cos(actor.yaw) } : undefined;
      this.viewIn.height = this.eyeHeight;
      // 틱 사이의 시간까지 넘겨 동작이 틱마다 끊기지 않게 한다
      const held = isMe ? this.hold : null;
      actor.animator.update(dt, held
        ? { state: MOVES[held.move].activeUntilLand || held.move === 'airAttack' || held.move === 'airElbow' ? 'jumpAttack' : 'attack', t: held.t, move: held.move, speed: 0, grounded: true, holding: false, poses: held.move === 'counter' ? counterPoses(p) : undefined }
        : { state: p.state, t: p.charge > 0 && canCharge(p) ? p.t : p.t + alpha, move: p.move, speed, grounded: p.grounded, holding: carrying, long: tool ? tool === 'bat' || tool === 'sledge' : LONG_ARMS.has(p.acc), shove, left: p.hitstunLeft - p.t, poses: p.move === 'counter' ? counterPoses(p) : p.move === 'itemUse' && tool ? USE_POSES[tool] : undefined }, isMe && first ? this.viewIn : undefined);
      if (p.state === 'attack' && p.move === 'sprayPuff' && isActiveAt(MOVES.sprayPuff, p.t)) {
        const ahead = new THREE.Vector3(Math.sin(actor.yaw), 0, Math.cos(actor.yaw));
        this.fx.powder(spot.copy(isMe && first ? this.eye : group.position).addScaledVector(UP, isMe && first ? -0.2 : 1.25).addScaledVector(ahead, 0.7), ahead, dt);
      }
      if (carrying) {
        // 내가 든 물건은 화면 위쪽에 걸쳐 보이게 눈앞 위에 둔다
        carried.set(p.id, isMe && first
          ? this.eye.clone().addScaledVector(UP, 0.27).add(spot.set(Math.sin(yaw), 0, Math.cos(yaw)).multiplyScalar(0.5))
          : group.position.clone().addScaledVector(UP, 1.9));
      }

      if (p.state !== actor.state) {
        if (isMe) {
          if (ATTACK_STATES.has(p.state)) { /* 휘두름은 아래에서 타마다 처리한다 */ }
          else if (p.state === 'run') audio.play('whoosh');
          else if (p.state === 'jump') audio.play('jump');
        }
      }
      // 연타는 상태가 그대로인 채 동작만 바뀐다. 타마다 소리를 내고 상대 쪽으로 다시 돌려 준다
      if (isMe && ATTACK_STATES.has(p.state) && (p.move !== actor.move || p.t < actor.moveT || p.state !== actor.state)) {
        audio.play(p.move && isSuper(p.move) ? 'super' : 'whoosh');
        if (p.move && isSuper(p.move)) this.hud.banner(FINISHERS[p.acc][0]);
        if (first && !this.options.auto) this.aimAt(p); // 뒤에서 볼 때는 규칙이 몸을 돌려 준다
        if (p.state !== 'attack' || MOVES[p.move ?? 'jab'].effect === 'launch') this.view.punch(0.7);
      }
      const fresh = p.move !== actor.move || p.t < actor.moveT || p.state !== actor.state;
      const doer: Doer = { id: p.id, p, fighter: actor.fighter, tool: actor.tool, at: group.position, yaw: actor.yaw, eyes: isMe && first, attacking: ATTACK_STATES.has(p.state), fresh, from: actor.moveT };
      if (group.visible) { this.accFx.act(doer, world.map, this.hitstop > 0 ? 0 : dt); this.accFx.wear(doer, dt, this.time); }
      actor.move = p.move; actor.moveT = p.t;
      if (isMe) {
        if (p.grounded && !actor.grounded) {
          const impact = Math.max(0, -p.vel.y) + 4;
          audio.play('land');
          this.view.land(impact);
          // 급강하 킥으로 내리꽂았으면 바닥이 울린다
          if (actor.state === 'jumpAttack') this.view.shake(0.7);
          this.fx.dustAt(group.position, Math.min(1, impact / 12));
        }
      }
      if ((!isMe || !first) && group.visible && p.alive) {
        spot.copy(group.position).setY(group.position.y + 1.98).project(this.camera);
        plates.push({ id: p.id, name: p.name, x: (spot.x * 0.5 + 0.5) * innerWidth, y: (-spot.y * 0.5 + 0.5) * innerHeight, visible: spot.z < 1 && Math.abs(spot.x) < 1.1 && Math.abs(spot.y) < 1.1, hp: p.hp / p.maxHp });
      }
      actor.state = p.state;
      actor.grounded = p.grounded;
    }

    if (this.cam === 'over') {
      this.camera.position.set(13, 15, -19);
      this.camera.lookAt(0, 0, 0);
    } else if (this.cam === 'back' && me && mine) {
      this.lookFromBehind(dt, me, mine);
    } else if (this.cam === 'chase' && mine) {
      const at = mine.fighter.group.position;
      this.camera.position.set(at.x - Math.sin(yaw) * 3.4, at.y + 2.1, at.z - Math.cos(yaw) * 3.4);
      this.camera.lookAt(at.x + Math.sin(yaw) * 1.2, at.y + 1.1, at.z + Math.cos(yaw) * 1.2);
    } else if (me && mine) {
      const speed = Math.hypot(me.vel.x, me.vel.z);
      this.view.update(dt, { eye: this.eye, yaw, pitch, speed, runAmount: me.state === 'run' || me.state === 'dashAttack' ? 1 : 0, onGround: me.grounded && !knocked, strafe: this.controls.strafe(), lean: { pitch: this.viewIn.cam.pitch, yaw: this.viewIn.cam.yaw, roll: this.viewIn.cam.roll + this.headTilt } });
    }
    this.camRight.setFromMatrixColumn(this.camera.matrixWorld, 0);
    this.camUp.setFromMatrixColumn(this.camera.matrixWorld, 1);
    this.fadeCovers(dt, this.cam === 'back' && mine ? mine.fighter.group.position : null);
    this.props.sync(world.items, alpha, carried, this.time, this.cam === 'back' ? this.camera.position : null);
    for (const item of world.items) if (item.kind === 'fire') this.fx.flames(spot.set(item.x, item.y, item.z), FIRE_RADIUS * 0.9, dt);
    this.accFx.shots(this.props, dt, first ? this.eye : null);
    this.accFx.update(this.hitstop > 0 ? 0 : dt);
    this.camera.updateMatrixWorld();
    this.fx.update(dt, this.camera, this.hitstop > 0);
    if (this.warmFrames > 0) {
      // 처음 몇 프레임에 물건을 전부 한 번 그려 둔다. 그래야 판 도중에 처음 나올 때 끊기지 않는다
      const at = this.camera.getWorldDirection(spot).multiplyScalar(3).add(this.camera.position);
      const on = --this.warmFrames > 0;
      this.props.warm(on, at);
      this.accFx.warm(on, at);
    }

    if (!me || !powerFull(me)) this.fullAt = -1;
    else if (this.fullAt < 0) { this.fullAt = this.time; audio.play('charged'); }
    let prompt = '';
    if (me && this.screen === 'play' && world.phase === 'play' && me.alive) {
      const near = this.itemNear(me), held = world.items.find((it) => it.id === me.holding);
      if (me.state === 'down') prompt = 'V 바로 일어나기';
      else if (KNOCKED[me.state]) prompt = ''; // 날아가는 동안에는 할 수 있는 것이 없다
      else if (me.counterT > 0 && me.holding < 0) prompt = 'C X 반격';
      else if (held) prompt = holdPrompt(held);
      else if (powerFull(me) && this.time - this.fullAt < 5) prompt = 'Z+X+C 필살기';
      else if (near) prompt = `C ${near.kind === 'acc' ? ACCESSORIES[near.acc].name : ITEM_NAMES[near.kind]} 줍기`;
    }
    this.hud.prompt(prompt);
    const rivals: Rival[] = [];
    for (const q of world.players) {
      if (!q || q.id === myId) continue;
      rivals.push({ id: q.id, name: q.name, gear: q.acc === 'none' ? STYLES[q.style].name : ACCESSORIES[q.acc].name, hp: q.hp / q.maxHp, out: !q.alive, struck: (this.actors.get(q.id)?.flash ?? 0) > 0 });
    }
    this.hud.roster(rivals);
    // 화면 밖 가까운 상대: 왼쪽·오른쪽·뒤에서 가장 가까운 사람 하나씩
    const near: Record<'l' | 'r' | 'b', { d: number; striking: boolean } | null> = { l: null, r: null, b: null };
    if (me && me.alive && first && this.screen === 'play' && world.phase === 'play') {
      for (const q of world.players) {
        if (!q || q.id === myId || !q.alive) continue;
        const dx = q.pos.x - me.pos.x, dz = q.pos.z - me.pos.z, d = Math.hypot(dx, dz);
        if (d > NEAR_RANGE) continue;
        const rel = wrapAngle(Math.atan2(dx, dz) - yaw); // 정면에서 왼쪽으로 몇 rad
        if (Math.abs(rel) < VIEW_HALF) continue;
        const side = Math.abs(rel) > BEHIND ? 'b' : rel > 0 ? 'l' : 'r';
        if (!near[side] || d < near[side]!.d) near[side] = { d, striking: ATTACK_STATES.has(q.state) };
      }
    }
    this.hud.around(near);
    // 아무도 안 보이면 가장 가까운 상대 쪽을 알려 준다
    let seek: { turn: number; d: number } | null = null;
    if (me && me.alive && this.screen === 'play' && world.phase === 'play' && !near.l && !near.r && !near.b && !plates.some((q) => q.id !== myId && q.visible)) {
      for (const q of world.players) {
        if (!q || q.id === myId || !q.alive || q.state === 'dead') continue;
        const dx = q.pos.x - me.pos.x, dz = q.pos.z - me.pos.z, d = Math.hypot(dx, dz);
        if (!seek || d < seek.d) seek = { turn: wrapAngle(Math.atan2(dx, dz) - yaw), d };
      }
    }
    this.hud.seek(seek);
    this.hud.update(me, world.timeLeft / TICK_RATE, plates, performance.now(), me ? this.gear(me) : null);

    // 내가 탈락하면 남은 사람들의 판을 기다리지 않고 바로 결과를 보인다
    if (this.screen === 'play' && me && !me.alive && !this.lostAt && !this.session.ranking) this.lostAt = this.time;
    const over = this.session.ranking ? this.endedAt : this.lostAt;
    if (this.screen === 'play' && over > 0 && this.time - over > 1.2) {
      this.screen = 'result';
      this.controls.setActive(false);
      const ranking = this.session.ranking ?? world.computeRanking();
      const mine = ranking.find((r) => r.id === myId), won = mine?.win ?? false;
      const score = mine && !this.options.auto && !this.options.still ? report(mine) : 0;
      const note = won ? '마지막까지 옥상에 남았습니다' : this.lostTo || '시간이 다 됐습니다';
      this.hud.showPanel(won ? '이겼습니다' : '졌습니다', score > 0 ? `${note} · ${score}점` : note, ranking, myId, { label: '다시 하기', onClick: () => this.begin() }, 'Enter 다시 하기 · Backspace 직업 바꾸기');
    }
  }
}
