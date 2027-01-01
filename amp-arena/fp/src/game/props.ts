// 규칙이 가진 물건(상자·드럼통·체력약·폭탄·떨어진 장비)과 날아가는 탄을 화면에 맞춘다.
// 물건의 좌표는 바닥 가운데다.
import * as THREE from 'three/webgpu';
import { FIRE_RADIUS, TOOLS, isSuper } from '@amp/shared';
import type { Item, ItemKind, MoveId, Projectile, ToolKind } from '@amp/shared';
import { loadArmory, toolOnGround } from '../actors/weapons.ts';
import { loadProp, loadSurface } from '../world/assets.ts';
import { buildCrate, grounded } from '../world/build.ts';
import { fuse } from '../world/fuse.ts';

function buildMedkit(): THREE.Group {
  const kit = new THREE.Group();
  const shell = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.28, 0.2), new THREE.MeshStandardMaterial({ color: 0xf2f2ee, roughness: 0.45 }));
  const green = new THREE.MeshStandardMaterial({ color: 0x1f9d55, roughness: 0.5, emissive: 0x0b3d21 });
  const bar = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.06, 0.21), green);
  const post = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.2, 0.21), green);
  kit.add(shell, bar, post);
  kit.traverse((o) => { o.castShadow = true; });
  return kit;
}

function buildBomb(): THREE.Group {
  const bomb = new THREE.Group();
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.3, 24, 16), new THREE.MeshStandardMaterial({ color: 0x1b1d22, roughness: 0.35, metalness: 0.7 }));
  body.position.y = 0.3;
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.09, 12), new THREE.MeshStandardMaterial({ color: 0x8a8f98, roughness: 0.4, metalness: 0.9 }));
  cap.position.y = 0.62;
  const spark = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffb347, emissiveIntensity: 4 }));
  spark.name = 'spark';
  spark.position.y = 0.7;
  bomb.add(body, cap, spark);
  body.castShadow = true;
  return bomb;
}

function buildToken(): THREE.Mesh {
  const token = new THREE.Mesh(new THREE.OctahedronGeometry(0.24), new THREE.MeshStandardMaterial({ color: 0xd9b04a, roughness: 0.3, metalness: 0.9, emissive: 0x3d2c08 }));
  token.castShadow = true;
  return token;
}

const TOOL_KINDS = Object.keys(TOOLS) as ToolKind[];
const isTool = (kind: ItemKind): kind is ToolKind => kind in TOOLS;
/** 바닥에 놓인 물건 둘레의 고리. 무엇에 쓰는 것인지 멀리서 색으로 안다: 노랑은 무기, 빨강은 터지는 것, 초록은 몸에 쓰는 것. */
const RING: Record<ToolKind, number> = { bat: 0xffc845, sledge: 0xffc845, pistol: 0xffc845, spray: 0xffc845, mine: 0xff4a2e, flash: 0xff4a2e, molotov: 0xff4a2e, drink: 0x59e08a, vest: 0x59e08a };

function buildTool(kind: ToolKind): THREE.Group {
  const holder = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.4, 0.46, 40), new THREE.MeshBasicMaterial({ color: new THREE.Color(RING[kind]).multiplyScalar(1.6) }));
  ring.rotation.x = -Math.PI / 2;
  ring.position.y = 0.02;
  ring.name = 'ring';
  holder.add(toolOnGround(kind), ring);
  return holder;
}

/** 화염병이 깨진 자리의 그을음. 가장자리로 갈수록 옅어지는 검은 자국이다. 불꽃은 효과(fx)가 그린다. */
function buildScorch(): THREE.Mesh {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const g = canvas.getContext('2d')!;
  for (let i = 0; i < 26; i++) {
    const a = i * 2.4, away = Math.sqrt(i / 26) * 34, r = 30 - i * 0.5;
    const x = 64 + Math.cos(a) * away, y = 64 + Math.sin(a) * away;
    const blot = g.createRadialGradient(x, y, 0, x, y, r);
    blot.addColorStop(0, 'rgba(12,12,13,0.3)'); blot.addColorStop(1, 'rgba(12,12,13,0)');
    g.fillStyle = blot; g.fillRect(0, 0, 128, 128);
  }
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  const scorch = new THREE.Mesh(new THREE.PlaneGeometry(FIRE_RADIUS * 2.3, FIRE_RADIUS * 2.3), new THREE.MeshStandardMaterial({ map, transparent: true, depthWrite: false, roughness: 1 }));
  scorch.rotation.x = -Math.PI / 2;
  return scorch;
}

interface Shown { object: THREE.Object3D; kind: ItemKind; prev: THREE.Vector3; cur: THREE.Vector3 }
/** 종류마다 미리 만들어 두는 개수. 판 도중에 새로 만들면 그 프레임이 끊긴다. 모자라면 그때 더 만든다. */
const READY: Record<ItemKind, number> = { crate: 8, barrel: 3, heart: 4, bomb: 5, acc: 6, bat: 3, sledge: 2, pistol: 3, spray: 3, mine: 6, flash: 3, molotov: 3, drink: 3, vest: 3, fire: 4 };
/** 날아가는 것의 모습. 무엇을 쐈는지 보고 누가 쏜 것인지 알 수 있어야 한다. ghost 는 필살기라 여기서는 비워 두고 superfx 가 그린다. */
export type ShotKind = 'bullet' | 'disc' | 'shell' | 'fist' | 'ghost';
type Kind = ItemKind | ShotKind;
const SHOT_READY: Record<ShotKind, number> = { bullet: 44, disc: 12, shell: 14, fist: 3, ghost: 6 };
const shotKind = (move: MoveId): ShotKind => (move === 'ultCannon' ? 'shell' : move === 'ultPistols' ? 'bullet' : isSuper(move) ? 'ghost' : move === 'pistolShot' ? 'bullet' : move.startsWith('ck') ? 'disc' : move.startsWith('cn') ? 'shell' : move === 'rocketPunch' ? 'fist' : 'bullet');

/** 날아가는 탄 하나. left 는 더 날 수 있는 틱. */
export interface Flying { id: number; move: MoveId; /** 힘을 다 모아 쏜 것이다. */ boost: boolean; mesh: THREE.Object3D; kind: ShotKind; prev: THREE.Vector3; cur: THREE.Vector3; at: THREE.Vector3; dir: THREE.Vector3; left: number }
/** 사라진 탄. spent 는 아무것도 맞히지 못하고 힘이 다한 것이다. */
export interface Landed { kind: ShotKind; move: MoveId; boost: boolean; at: THREE.Vector3; dir: THREE.Vector3; spent: boolean }

/** 탄은 전부 +Z 로 날아가는 모양으로 짓는다. */
function buildShots(): Record<Exclude<ShotKind, 'ghost'>, THREE.Object3D> {
  const hot = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffd9a0, emissiveIntensity: 6 });
  const flame = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xff8a30, emissiveIntensity: 5 });
  const steel = new THREE.MeshStandardMaterial({ color: 0xc9ccd1, metalness: 1, roughness: 0.26 });
  const iron = new THREE.MeshStandardMaterial({ color: 0x24272c, metalness: 0.85, roughness: 0.45 });
  const red = new THREE.MeshStandardMaterial({ color: 0x9c231c, metalness: 0.2, roughness: 0.55 });
  const along = (mesh: THREE.Mesh, z: number) => { mesh.rotation.x = Math.PI / 2; mesh.position.z = z; return mesh; };
  // 총알: 가는 빛줄기
  const bullet = new THREE.Group();
  bullet.add(along(new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.022, 0.5, 8), hot), -0.2));
  // 차크람: 눕혀서 도는 강철 고리
  const disc = new THREE.Group();
  const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.022, 6, 28), steel);
  wheel.rotation.x = Math.PI / 2;
  wheel.scale.z = 0.35;
  wheel.name = 'spin';
  disc.add(wheel);
  // 포탄: 쇠공 뒤로 불꼬리
  const shell = new THREE.Group();
  shell.add(new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 12), iron), along(new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.55, 12), flame), -0.4));
  shell.children[1]!.rotation.x = -Math.PI / 2;
  // 로켓 펀치: 글러브가 불을 뿜으며 날아간다
  const fist = new THREE.Group();
  const glove = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 12), red);
  glove.scale.set(1, 0.86, 1.1);
  const cuff = along(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.18, 14), iron), -0.2);
  const jet = along(new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.5, 12), flame), -0.52);
  jet.rotation.x = -Math.PI / 2;
  fist.add(glove, cuff, jet);
  return { bullet, disc, shell, fist };
}

export class Props {
  readonly group = new THREE.Group();
  private readonly items = new Map<number, Shown>();
  private readonly shots = new Map<number, Flying>();
  private ended: Landed[] = [];
  private readonly make: Record<Kind, () => THREE.Object3D>;
  private readonly spare = Object.fromEntries([...Object.keys(READY), ...Object.keys(SHOT_READY)].map((kind) => [kind, []])) as unknown as Record<Kind, THREE.Object3D[]>;

  private constructor(crate: THREE.Object3D, barrel: THREE.Object3D) {
    const medkit = buildMedkit(), bomb = buildBomb(), token = buildToken();
    const shots = buildShots();
    const scorch = buildScorch();
    for (const thing of [crate, barrel, medkit, bomb, token]) fuse(thing, (o) => o.name === 'spark');
    const tools = Object.fromEntries(TOOL_KINDS.map((kind) => { const tool = buildTool(kind); return [kind, () => tool.clone()]; })) as unknown as Record<ToolKind, () => THREE.Object3D>;
    this.make = {
      crate: () => crate.clone(),
      barrel: () => barrel.clone(),
      heart: () => medkit.clone(),
      bomb: () => bomb.clone(),
      acc: () => token.clone(),
      ...tools,
      fire: () => scorch.clone(),
      bullet: () => shots.bullet.clone(), disc: () => shots.disc.clone(), shell: () => shots.shell.clone(), fist: () => shots.fist.clone(), ghost: () => new THREE.Group(),
    };
    for (const kind of Object.keys(READY) as ItemKind[]) for (let i = 0; i < READY[kind]; i++) this.release(kind, this.create(kind));
    for (const kind of Object.keys(SHOT_READY) as ShotKind[]) for (let i = 0; i < SHOT_READY[kind]; i++) this.release(kind, this.create(kind));
  }

  private create(kind: Kind): THREE.Object3D {
    const object = this.make[kind]();
    this.group.add(object);
    return object;
  }
  private take(kind: Kind): THREE.Object3D {
    const object = this.spare[kind].pop() ?? this.create(kind);
    object.visible = true;
    return object;
  }
  private release(kind: Kind, object: THREE.Object3D): void {
    object.visible = false;
    this.spare[kind].push(object);
  }

  static async load(): Promise<Props> {
    // 바닥에 놓이는 방망이·권총도 무기 재료로 만든다. 다 받은 뒤에 만들어야 한다
    const [planks, barrel] = await Promise.all([loadSurface('weathered_brown_planks'), loadProp('Barrel_01'), loadArmory()]);
    const drum = grounded(barrel);
    drum.scale.setScalar(1.25);
    const holder = new THREE.Group();
    holder.add(drum);
    return new Props(buildCrate(planks), holder);
  }

  /** 로딩 직후 몇 프레임 동안 미리 만든 것을 전부 한 번 그려 셰이더를 만들어 둔다. */
  warm(on: boolean, at: THREE.Vector3): void {
    for (const list of Object.values(this.spare)) {
      for (const object of list) { object.visible = on; object.position.copy(at); object.scale.setScalar(on ? 0.002 : 1); }
    }
  }

  /** 규칙이 한 틱 나아간 뒤 부른다. 화면은 앞 틱과 이번 틱 사이를 이어 그린다. */
  tick(items: Item[], shots: Projectile[]): void {
    const seen = new Set<number>();
    for (const item of items) {
      if (item.hp <= 0 && (item.kind === 'crate' || item.kind === 'barrel')) continue;
      seen.add(item.id);
      let shown = this.items.get(item.id);
      if (!shown) {
        const at = new THREE.Vector3(item.x, item.y, item.z);
        shown = { object: this.take(item.kind), kind: item.kind, prev: at.clone(), cur: at };
        shown.object.rotation.set(0, 0, 0);
        this.items.set(item.id, shown);
      }
      shown.prev.copy(shown.cur);
      shown.cur.set(item.x, item.y, item.z);
    }
    for (const [id, shown] of this.items) {
      if (!seen.has(id)) { this.release(shown.kind, shown.object); this.items.delete(id); }
    }
    const live = new Set<number>();
    for (const shot of shots) {
      live.add(shot.id);
      let shown = this.shots.get(shot.id);
      if (!shown) {
        const at = new THREE.Vector3(shot.x, shot.y, shot.z);
        const kind = shotKind(shot.move);
        shown = { id: shot.id, move: shot.move, boost: shot.boost === true, mesh: this.take(kind), kind, prev: at.clone(), cur: at, at: at.clone(), dir: new THREE.Vector3(), left: 0 };
        this.shots.set(shot.id, shown);
        // 모아 쏜 것과 필살기의 탄은 크다
        shown.mesh.scale.setScalar(shot.move === 'ultCannon' ? 1.7 : shown.boost ? 1.6 : 1);
      }
      shown.prev.copy(shown.cur);
      shown.cur.set(shot.x, shot.y, shot.z);
      shown.dir.set(shot.vx, 0, shot.vz).normalize();
      shown.left = shot.life;
      // 날아가는 쪽을 본다
      shown.mesh.rotation.y = Math.atan2(shot.vx, shot.vz);
    }
    for (const [id, shown] of this.shots) {
      if (!live.has(id)) { this.ended.push({ kind: shown.kind, move: shown.move, boost: shown.boost, at: shown.cur.clone(), dir: shown.dir.clone(), spent: shown.left <= 1 }); this.release(shown.kind, shown.mesh); this.shots.delete(id); }
    }
  }

  /** 판이 바뀔 때: 그리던 것을 전부 거둔다 (새 판의 물건 번호는 처음부터 다시 센다). */
  clear(): void {
    for (const shown of this.items.values()) this.release(shown.kind, shown.object);
    for (const shown of this.shots.values()) this.release(shown.kind, shown.mesh);
    this.items.clear();
    this.shots.clear();
    this.ended = [];
  }

  /** 지금 날아가는 탄들. 자리는 sync 가 이번 프레임에 그린 곳이다. */
  flying(): Iterable<Readonly<Flying>> { return this.shots.values(); }

  /** 지난번 뒤로 사라진 탄들. */
  landed(): Landed[] { const out = this.ended; this.ended = []; return out; }

  /** alpha: 앞 틱에서 이번 틱까지 온 비율. carried: 누가 든 물건이 그려질 자리(든 사람 id → 자리). */
  sync(items: Item[], alpha: number, carried: Map<number, THREE.Vector3>, time: number, eye: THREE.Vector3 | null): void {
    for (const item of items) {
      const shown = this.items.get(item.id);
      if (!shown) continue;
      const object = shown.object;
      const held = item.heldBy >= 0 ? carried.get(item.heldBy) : undefined;
      if (isTool(item.kind)) {
        // 쥔 물건은 손에 붙은 모델이 따로 보인다
        object.visible = item.heldBy < 0;
        const ring = object.getObjectByName('ring'), lamp = object.getObjectByName('lamp');
        if (ring) ring.visible = !item.airborne && item.fuse < 0;
        if (lamp) lamp.visible = item.fuse >= 0 && Math.sin(time * 9) > 0;
      }
      else object.visible = true;
      if (held) object.position.copy(held);
      else {
        object.position.lerpVectors(shown.prev, shown.cur, alpha);
        if (item.kind === 'heart' || item.kind === 'acc') object.position.y += 0.55 + Math.sin(time * 3 + item.id) * 0.07;
      }
      if (item.kind === 'heart' || item.kind === 'acc') object.rotation.y = time * 1.4 + item.id;
      else if (item.airborne) { object.rotation.x = time * 5; object.rotation.z = time * 3.1; }
      else if (!held) object.rotation.set(item.kind === 'fire' ? -Math.PI / 2 : 0, item.kind === 'crate' ? item.spot * 1.3 : isTool(item.kind) ? item.id * 2.4 : 0, 0);
      // 뒤에서 보는 카메라의 코앞에 놓인 물건은 화면을 통째로 가린다
      if (eye && !held && object.position.distanceTo(eye) < 2) object.visible = false;
      if (item.kind === 'fire') { object.position.y += 0.012; object.scale.setScalar(Math.min(1, item.fuse / 40)); }
      if (item.kind === 'bomb') {
        // 심지가 타는 동안 깜빡인다. 끝에 가까울수록 빨라진다
        const spark = object.getObjectByName('spark');
        if (spark) spark.visible = item.fuse < 0 || Math.sin(time * (item.fuse < 60 ? 40 : 14)) > 0;
      }
    }
    for (const shown of this.shots.values()) {
      shown.at.lerpVectors(shown.prev, shown.cur, alpha);
      shown.mesh.position.copy(shown.at);
      if (shown.kind === 'disc') shown.mesh.children[0]!.rotation.z = time * 30;
    }
  }
}
