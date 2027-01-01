// 하늘·환경광·해. 하늘은 실제 장소에서 찍은 HDRI 한 장이고, 해는 그 사진의 밝은 쪽에 맞춘 방향광이다.
import * as THREE from 'three/webgpu';
import { loadSky } from '../world/assets.ts';
import { BODY_LAYER, SHADOW_LAYER } from './pipeline.ts';

export interface SkyPreset {
  hdri: string;
  /** 하늘 사진을 세로축으로 돌리는 각도(도). 스카이라인이 어느 쪽에 오는지 정한다. */
  yawDeg: number;
  skyIntensity: number;
  envIntensity: number;
  /** 하늘 사진 안에서 해가 있는 쪽(도). +Z 에서 +X 로 잰 방위이고, yawDeg 만큼 사진과 함께 돈다. */
  sunAzimuthDeg: number;
  sunElevationDeg: number;
  sunColor: number;
  sunIntensity: number;
}

export const DUSK: SkyPreset = {
  hdri: 'sunset_jhbcentral',
  yawDeg: 143,
  skyIntensity: 1,
  envIntensity: 0.8,
  sunAzimuthDeg: 90,
  sunElevationDeg: 13,
  sunColor: 0xffc08a,
  sunIntensity: 6,
};

/** 하늘 사진에 담긴 가장 밝은 값. tools/pack-assets.mjs 와 같아야 한다. */
const SKY_RANGE = 6;

export interface Environment { sun: THREE.DirectionalLight }

export async function setupEnvironment(scene: THREE.Scene, preset: SkyPreset, quality: { shadow: number }): Promise<Environment> {
  const { photo, light } = await loadSky(preset.hdri);
  const yaw = THREE.MathUtils.degToRad(preset.yawDeg);
  scene.background = photo;
  scene.backgroundRotation.y = yaw;
  scene.backgroundIntensity = preset.skyIntensity * SKY_RANGE;
  scene.environment = light;
  scene.environmentRotation.y = yaw;
  scene.environmentIntensity = preset.envIntensity;

  const az = THREE.MathUtils.degToRad(preset.sunAzimuthDeg) + yaw, el = THREE.MathUtils.degToRad(preset.sunElevationDeg);
  const sun = new THREE.DirectionalLight(preset.sunColor, preset.sunIntensity);
  sun.position.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(70);
  sun.castShadow = true;
  sun.shadow.mapSize.set(quality.shadow, quality.shadow);
  const cam = sun.shadow.camera;
  // 해가 낮아 위아래로는 맵이 납작하게 보인다. 그만큼 좁게 잡아 그림자를 또렷하게 한다
  cam.left = -32; cam.right = 32; cam.top = 16; cam.bottom = -14; cam.near = 1; cam.far = 160;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.02;
  sun.shadow.radius = 3;
  // 내 몸(별도 레이어)도 이 빛을 받고 그림자를 드리운다
  sun.layers.enable(BODY_LAYER);
  cam.layers.enable(BODY_LAYER);
  cam.layers.enable(SHADOW_LAYER);
  scene.add(sun, sun.target);
  return { sun };
}
