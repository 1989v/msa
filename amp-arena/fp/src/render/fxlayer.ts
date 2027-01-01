// 효과만 그리는 층. 월드와 따로 그려 마지막에 덮는다.
// 월드와 같이 그리면 반투명한 판이 법선·깊이 버퍼에 네모 자국을 남기고, 시간 누적이 빠른 효과를 끌고 다닌다.
// 여기서는 월드와 내 몸의 깊이를 읽어 가려질 곳을 지우고, 벽이나 바닥에 닿는 곳은 부드럽게 옅어지게 한다.
import * as THREE from 'three/webgpu';
import { cameraFar, cameraNear, float, min, perspectiveDepthToViewZ, positionView, screenUV, smoothstep, texture, vec4 } from 'three/tsl';

// TSL 노드의 타입은 연산마다 달라 한 이름으로 적을 수 없다
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type Node = any;

/** 가까이 오면 옅어지는 거리(m). 눈앞을 지나는 연기가 화면을 통째로 덮지 않게 한다. */
const NEAR = { gone: 0.12, full: 0.55 };

export class FxLayer {
  readonly scene = new THREE.Scene();
  readonly camera = new THREE.PerspectiveCamera();
  private readonly source: THREE.PerspectiveCamera;
  private readonly pending: ((depth: Node | null) => void)[] = [];

  constructor(source: THREE.PerspectiveCamera) { this.source = source; }

  /**
   * 이 층에 그릴 재질. color 는 곱해지지 않은 rgb, alpha 는 진하기(0~1), cover 는 뒤를 가리는 정도다
   * (0 이면 빛처럼 더해지고 1 이면 연기처럼 덮는다). soft 는 다른 면에 닿기 전 옅어지기 시작하는 거리(m),
   * bias 는 바닥에 붙은 것이 바닥에 먹히지 않게 앞으로 당기는 거리(m).
   */
  material(look: { position?: Node; color: Node; alpha: Node; cover: Node; soft: Node; bias: Node }): THREE.MeshBasicNodeMaterial {
    const material = new THREE.MeshBasicNodeMaterial();
    Object.assign(material, {
      transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false,
      blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    });
    if (look.position) material.positionNode = look.position;
    this.pending.push((sceneDistance) => {
      const distance = positionView.z.negate();
      let alpha = look.alpha.mul(smoothstep(float(NEAR.gone), float(NEAR.full), distance));
      if (sceneDistance) alpha = alpha.mul(sceneDistance.sub(distance).add(look.bias).div(look.soft).clamp(0, 1));
      material.fragmentNode = vec4(look.color.mul(alpha), alpha.mul(look.cover));
    });
    return material;
  }

  /** 가려짐을 판단할 깊이 버퍼를 정하고 재질을 마무리한다. 그리기 전에 한 번 부른다. */
  connect(depths: THREE.Texture[]): void {
    const distances: Node[] = depths.map((map) => perspectiveDepthToViewZ((texture(map) as Node).sample(screenUV).r, cameraNear, cameraFar).negate());
    const nearest = distances.length ? distances.reduce((a, b) => min(a, b)) : null;
    for (const finish of this.pending.splice(0)) finish(nearest);
  }

  /** 월드 카메라를 따라간다. 월드 카메라는 시간 누적을 위해 매 프레임 조금씩 흔들리므로 그 흔들림은 빼고 옮긴다. */
  follow(): void {
    const { camera, source } = this;
    camera.fov = source.fov; camera.aspect = source.aspect; camera.near = source.near; camera.far = source.far;
    source.updateWorldMatrix(true, false);
    source.matrixWorld.decompose(camera.position, camera.quaternion, camera.scale);
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
  }
}
