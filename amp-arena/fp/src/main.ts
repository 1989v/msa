// 실사판. 뒤에서 보는 시점이 기본이고 1인칭으로 바꿀 수 있다.
//   (기본)       직업과 악세서리를 고르고 봇과 싸운다 (도심 옥상). ?map=rooftop · ?bots=7 · ?tune=1 은 손맛 조절판
//                ?style=heavy&acc=hammer 는 고른 것을 주소로 정한다(검사용)
//                ?still=1 은 상대가 가만히 서 있다(연타 연습) · ?cam=first 는 1인칭, ?cam=back 은 뒤에서 보는 시점(판 안에서는 T) · ?auto=1 은 봇이 내 몸을 몬다(검사용) · ?cam=chase 는 내 몸을 뒤에서, ?cam=over 는 맵을 위에서 본다
//   ?view=fight  옥상에서 상대와 마주 선 1인칭 정지 장면 (목표 그림)
//   ?view=props  받은 소품 견본
//   ?view=char   인물 견본 (자세·얼굴·손 확인)
//   ?fx=ao,traa  켤 후처리만 고른다 (없으면 게임은 번짐을 뺀 전부, 정지 장면은 전부)
import * as THREE from 'three/webgpu';
import { ACCESSORY_IDS, ITEM_KINDS, MOVES, STYLE_IDS, TOOLS } from '@amp/shared';
import type { ItemKind, MoveId, StyleId, ToolKind } from '@amp/shared';
import { onLoading, setMaxAnisotropy } from './world/assets.ts';
import { buildDowntown } from './world/downtown.ts';
import { bakeStage } from './world/fuse.ts';
import { buildPropSheet, buildRooftop } from './world/rooftop.ts';
import { makeFirstPerson, loadFighter } from './actors/fighter.ts';
import { loadArmory, toolOnGround, weaponSheet } from './actors/weapons.ts';
import type { Fighter } from './actors/fighter.ts';
import { firstPersonGuard, guardStance } from './actors/pose.ts';
import { Match } from './game/match.ts';
import { Props } from './game/props.ts';
import { feel } from './game/feel.ts';
import type { Feel } from './game/feel.ts';
import { loadFeel, showTuner } from './game/tuner.ts';
import { DUSK, setupEnvironment } from './render/environment.ts';
import { FxLayer } from './render/fxlayer.ts';
import { ALL_FX, PLAY_FX, createPipeline } from './render/pipeline.ts';
import type { Fx } from './render/pipeline.ts';

/** pace: 프레임 간격 기록. 끊김을 수로 본다 — 25ms·50ms 를 넘긴 프레임 수와 가장 길었던 간격(ms). */
interface FpState { ready: boolean; frames: number; error: string | null; game?: ReturnType<Match['probe']>; hold?: (text: string) => void; drop?: (kind: ItemKind) => void; fill?: () => void; put?: (x: number, y: number, z: number, yaw: number, who?: number) => void; /** 손맛 값. 콘솔에서 바로 바꿔 볼 수 있다. */ feel: Feel; pace: { over25: number; over50: number; worst: number; worstAt: number } }
declare global { interface Window { __fp: FpState } }

const state: FpState = { ready: false, frames: 0, error: null, feel, pace: { over25: 0, over50: 0, worst: 0, worstAt: 0 } };
window.__fp = state;
const msg = document.getElementById('msg')!;

async function start(): Promise<void> {
  const params = new URLSearchParams(location.search);
  const view = params.get('view') ?? 'play';
  const fx = new Set<Fx>(params.has('fx') ? (params.get('fx')!.split(',').filter(Boolean) as Fx[]) : view === 'play' ? PLAY_FX : ALL_FX);

  if (!('gpu' in navigator)) throw new Error('이 브라우저에서는 게임을 열 수 없습니다. 최신 Chrome, Edge, Safari 로 열어 주세요.');
  onLoading((percent) => { msg.textContent = `불러오는 중… ${percent}%`; });
  const renderer = new THREE.WebGPURenderer({ antialias: false, powerPreference: 'high-performance' });
  await renderer.init();
  renderer.setPixelRatio(1);
  renderer.setSize(innerWidth, innerHeight);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = Number(params.get('exposure') ?? 1);
  renderer.shadowMap.enabled = true;
  setMaxAnisotropy(renderer.getMaxAnisotropy());
  document.body.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.05, 400);
  await setupEnvironment(scene, DUSK, { shadow: view === 'play' ? 2048 : 4096 });

  const layer = new FxLayer(camera);
  let frame: ((dt: number) => void) | null = null;
  let ownBody = () => true;
  if (view === 'play') {
    loadFeel();
    if (params.get('tune') === '1') showTuner();
    const mapId = params.get('map') === 'rooftop' ? 'rooftop' : 'downtown';
    const [stage, props, ...loaded] = await Promise.all([
      mapId === 'rooftop' ? buildRooftop(false).then((r) => r.group) : buildDowntown(), Props.load(),
      ...STYLE_IDS.map((id) => loadFighter(`${id}.glb`)),
    ]);
    bakeStage(stage);
    scene.add(stage);
    // 직업마다 인물이 하나씩 있다
    const makers = Object.fromEntries(STYLE_IDS.map((id, i) => [id, loaded[i]!])) as Record<StyleId, () => Fighter>;
    const style = STYLE_IDS.find((id) => id === params.get('style'));
    const acc = ACCESSORY_IDS.find((id) => id === params.get('acc'));
    const match = new Match(scene, camera, layer, makers, props, {
      mapId, bots: Number(params.get('bots') ?? 7), seconds: 120, auto: params.get('auto') === '1', still: params.get('still') === '1',
      cam: (['first', 'back', 'chase', 'over'] as const).find((c) => c === params.get('cam')), style, acc,
    });
    ownBody = () => match.eyes;
    const fans: THREE.Object3D[] = [];
    stage.traverse((o) => { if (o.name === 'fan') fans.push(o); });
    frame = (dt) => { for (const fan of fans) fan.rotation.y += dt * 13; match.frame(dt); state.game = match.probe(); };
    // 동작 확인용: __fp.hold('roundhouse:12') 는 내 몸을 그 동작의 12틱에 세워 두고, 빈 문자열은 푼다
    state.hold = (text) => {
      const [move, t] = text.split(':');
      match.hold = move && move in MOVES ? { move: move as MoveId, t: Number(t ?? 0) } : null;
    };
    // 동작 확인용: 내 몸을 그 자리로 옮기고, 물건을 내 발밑에 놓는다. 줍는 것은 키로 한다
    state.put = (x, y, z, yaw, who) => match.put(x, y, z, yaw, who);
    // 동작 확인용: 내 필살기 게이지를 채운다
    state.fill = () => match.fill();
    state.drop = (kind) => { if (ITEM_KINDS.includes(kind)) match.drop(kind); };
  } else if (view === 'tools') {
    // 주워 쓰는 물건 견본: 바닥에 놓인 모습 그대로 늘어놓는다
    const [ground] = await Promise.all([buildPropSheet(false), loadArmory()]);
    scene.add(ground);
    (Object.keys(TOOLS) as ToolKind[]).forEach((kind, i) => {
      const tool = toolOnGround(kind);
      tool.position.set((i % 5 - 2) * 0.95, 0, i < 5 ? 0 : 1.1);
      tool.rotation.y = 0.5;
      scene.add(tool);
    });
    camera.position.set(0, 2.1, 3);
    camera.lookAt(0, 0.1, 0.45);
  } else if (view === 'props') {
    scene.add(await buildPropSheet());
    camera.position.set(Number(params.get('cx') ?? 0), 2.2, 7.5);
    camera.lookAt(Number(params.get('cx') ?? 0), 0.7, 0);
  } else if (view === 'weapons') {
    // 악세서리 견본: 전부 눕혀 늘어놓는다. ?only=hammer,anchor 는 고른 것만
    const [ground] = await Promise.all([buildPropSheet(false), loadArmory()]);
    scene.add(ground);
    const only = params.get('only')?.split(',') ?? [];
    scene.add(weaponSheet(ACCESSORY_IDS.filter((id) => id !== 'none' && (only.length === 0 || only.includes(id)))));
    camera.position.set(Number(params.get('x') ?? 0), Number(params.get('y') ?? 4.6), Number(params.get('z') ?? 1.6));
    camera.lookAt(Number(params.get('x') ?? 0), 1.1, Number(params.get('tz') ?? 0));
    camera.fov = Number(params.get('fov') ?? 52);
    camera.updateProjectionMatrix();
  } else if (view === 'char') {
    // 인물 견본: ?who=fighter|grappler|speedster|heavy|martial, ?pose=rest|guard|fp, ?shot=body|face|hands|fp
    const [ground, makeFighter] = await Promise.all([buildPropSheet(false), loadFighter(`${params.get('who') ?? 'fighter'}.glb`)]);
    scene.add(ground);
    const fighter = makeFighter();
    const pose = params.get('pose') ?? 'rest';
    if (pose === 'guard') guardStance(fighter.rig);
    if (pose === 'fp') { firstPersonGuard(fighter.rig, fighter.eye); if (params.get('shot') === 'fp') makeFirstPerson(fighter); }
    fighter.group.rotation.y = THREE.MathUtils.degToRad(Number(params.get('turn') ?? 0));
    scene.add(fighter.group);
    const shot = params.get('shot') ?? 'body';
    if (shot === 'fp') { camera.position.copy(fighter.eye).add(new THREE.Vector3(0, 0.02, 0.07)); camera.lookAt(0, fighter.eye.y - 0.32, 2); }
    else if (shot === 'face') { camera.position.set(0.12, fighter.eye.y, 0.62); camera.lookAt(0, fighter.eye.y - 0.03, 0); }
    else if (shot === 'hands') { camera.position.set(0.5, 1.5, 1.1); camera.lookAt(0, 1.38, 0.25); }
    else { camera.position.set(0.9, 1.25, 3.1); camera.lookAt(0, 0.95, 0); }
    if (shot !== 'fp') { camera.fov = 40; camera.updateProjectionMatrix(); }
  } else {
    const [rooftop, makeMe, makeFoe] = await Promise.all([buildRooftop(), loadFighter('fighter.glb'), loadFighter('heavy.glb')]);
    scene.add(rooftop.group);

    // 나는 옥상 가운데에서 기계실 쪽을 보고, 상대는 2m 앞에 마주 선다
    const facing = new THREE.Vector3(-1, 0, 0.12).normalize();
    const yaw = Math.atan2(facing.x, facing.z);
    const me = makeMe();
    firstPersonGuard(me.rig, me.eye);
    makeFirstPerson(me);
    me.group.position.set(-1.0, 0, 0.6);
    me.group.rotation.y = yaw;
    const foe = makeFoe();
    guardStance(foe.rig);
    foe.group.position.copy(me.group.position).addScaledVector(facing, 2.0);
    foe.group.rotation.y = yaw + Math.PI;
    scene.add(me.group, foe.group);

    if (params.get('cam') === 'side') {
      // 자세를 옆에서 확인하는 카메라
      camera.position.copy(foe.group.position).add(new THREE.Vector3(1.2, 1.5, -2.6));
      camera.lookAt(foe.group.position.x + 0.6, 1.2, foe.group.position.z);
    } else if (params.get('cam') === 'overview') {
      // 옥상 전체를 내려다보는 카메라
      camera.position.set(10.5, 6.5, -11);
      camera.lookAt(-4, 0.6, 2.5);
    } else {
      me.group.updateWorldMatrix(true, false);
      camera.position.copy(me.group.localToWorld(me.eye.clone().add(new THREE.Vector3(0, 0.02, 0.07))));
      camera.lookAt(foe.group.position.x, foe.height * 0.8, foe.group.position.z);
    }
  }

  const pipeline = createPipeline(renderer, scene, camera, fx, layer);
  addEventListener('resize', () => {
    renderer.setSize(innerWidth, innerHeight);
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
  });
  msg.remove();
  state.ready = true;
  let last = performance.now();
  renderer.setAnimationLoop(() => {
    const now = performance.now();
    const gap = now - last;
    // 준비 뒤 첫 프레임들은 로딩이라 세지 않는다
    if (state.frames > 10) {
      if (gap > 25) state.pace.over25++;
      if (gap > 50) state.pace.over50++;
      if (gap > state.pace.worst) { state.pace.worst = Math.round(gap); state.pace.worstAt = state.frames; }
    }
    frame?.(gap / 1000);
    last = now;
    pipeline.render(ownBody());
    state.frames++;
  });
}

start().catch((e: unknown) => {
  state.error = e instanceof Error ? (e.stack ?? e.message) : String(e);
  msg.textContent = e instanceof Error ? e.message : String(e);
  console.error(e);
});
