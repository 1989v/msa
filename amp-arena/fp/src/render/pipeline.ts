// 화면 후처리. 켜는 효과는 이름으로 정해 두고 `fx` 로 하나씩 끌 수 있다:
//   ao    맞닿은 곳·틈의 그늘 (GTAO)
//   traa  시간 누적 안티에일리어싱 (ao 의 노이즈도 이것이 지운다)
//   bloom 밝은 곳 번짐. 패스가 열한 번 들어 게임에서는 끈다 (정지 장면만 쓴다)
//   grade 비네트 + 필름 입자
// 타격·폭발 같은 효과는 따로 그려 시간 누적 뒤, 번짐 앞에 얹는다 (fxlayer.ts).
import * as THREE from 'three/webgpu';
import {
  pass, mrt, output, normalView, velocity, packNormalToRGB, unpackRGBToNormal, sample,
  vec4, screenUV, float, mix, smoothstep, select,
} from 'three/tsl';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { film } from 'three/addons/tsl/display/FilmNode.js';
import type { FxLayer } from './fxlayer.ts';

export type Fx = 'ao' | 'traa' | 'bloom' | 'grade';
export const ALL_FX: Fx[] = ['ao', 'traa', 'bloom', 'grade'];
/** 게임에서 켜는 것. 다른 프로그램과 GPU 를 나눠 쓰면 패스 하나하나가 기다리는 시간이 되므로 패스 수를 줄인다. */
export const PLAY_FX: Fx[] = ['ao', 'traa', 'grade'];

/** body 는 내 몸을 따로 그려야 하는가(1인칭). */
export interface Pipeline { render(body: boolean): void }

/** 1인칭으로 보이는 내 몸이 쓰는 레이어. 월드와 따로 그려야 화면 공간 효과가 코앞의 팔을 가림막으로 읽지 않는다. */
export const BODY_LAYER = 1;
/** 그림자 카메라만 보는 레이어. 합쳐 둔 맵의 그림자용 덩어리가 여기 있다. */
export const SHADOW_LAYER = 2;

export function createPipeline(renderer: THREE.WebGPURenderer, scene: THREE.Scene, camera: THREE.PerspectiveCamera, fx: Set<Fx>, layer: FxLayer): Pipeline {
  const worldLayers = new THREE.Layers();
  const bodyLayers = new THREE.Layers();
  bodyLayers.set(BODY_LAYER);

  const scenePass = pass(scene, camera);
  scenePass.setLayers(worldLayers);
  scenePass.setMRT(mrt({ output, normal: packNormalToRGB(normalView), velocity }));
  const color = scenePass.getTextureNode('output');
  const depth = scenePass.getTextureNode('depth');
  const normal = scenePass.getTextureNode('normal');
  // 법선은 8비트로 충분하다
  scenePass.getTexture('normal').type = THREE.UnsignedByteType;

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  let node: any = color;
  if (fx.has('ao')) {
    const sceneNormal = sample((uv) => unpackRGBToNormal(normal.sample(uv)));
    const shade = ao(depth, sceneNormal, camera);
    shade.radius.value = 0.6;
    shade.resolutionScale = 0.5;
    shade.useTemporalFiltering = fx.has('traa');
    node = vec4(color.rgb.mul(shade.r), color.a);
  }

  // 내 몸은 월드 위에 덮어 그린다. 몸이 그려진 화소는 깊이가 지움값(1)보다 작다
  const bodyPass = pass(scene, camera);
  bodyPass.setLayers(bodyLayers);
  // 내 몸이 없으면 이 패스를 건너뛴다. 마지막으로 한 번은 그려서 앞 프레임의 몸을 지운다
  let wanted = true, drawn = true;
  const draw = bodyPass.updateBefore.bind(bodyPass);
  bodyPass.updateBefore = (frame) => { if (wanted || drawn) draw(frame); drawn = wanted; return undefined; };
  const isBody = bodyPass.getTextureNode('depth').r.lessThan(0.99999);
  node = select(isBody, bodyPass.getTextureNode('output'), node);
  // 누적에 쓰는 움직임은 월드 것만 쓴다 (몸의 움직임까지 합쳐 텍스처로 구우면 프레임이 끝나지 않는다)
  const motion = scenePass.getTextureNode('velocity');

  if (fx.has('traa')) node = traa(node, depth, motion, camera);
  layer.connect([scenePass.getTexture('depth'), bodyPass.getTexture('depth')]);
  const fxPass = pass(layer.scene, layer.camera, { depthBuffer: false });
  const glow = fxPass.getTextureNode('output');
  // 효과의 색에는 진하기가 이미 곱해져 있다. a 는 뒤를 가리는 정도다
  node = vec4(node.rgb.mul(glow.a.oneMinus()).add(glow.rgb), 1);
  if (fx.has('bloom')) node = node.add(bloom(node, 0.18, 0.55, 3.0));

  if (fx.has('grade')) {
    const edge = screenUV.sub(0.5).length();
    node = vec4(node.rgb.mul(mix(float(1), float(0.72), smoothstep(0.38, 0.86, edge))), node.a);
    node = film(node, float(0.18));
  }

  const pipeline = new THREE.RenderPipeline(renderer);
  pipeline.outputNode = node;
  return { render: (body) => { wanted = body; layer.follow(); pipeline.render(); } };
}
