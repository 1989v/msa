import * as THREE from 'three';
import { SURFACE_GLSL } from './surface.glsl';
import type { Diorama } from './scene';

/** Exposures laid over one another while the view rests. */
export const EXPOSURES = { small: 20, large: 64 };
/** Fewer than this show the single light directions as separate shadows. */
const ENOUGH = 8;
/** Larger pictures are added up at this many pixels and drawn enlarged. */
const PIXELS = 3_200_000;
const quad = 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }';

/**
 * Renders the resting view many times, each with the sun moved within its disc, the sky lit from another direction and
 * the picture shifted by part of a pixel. The mean has soft shadows, shade under eaves and clean edges.
 */
export class Refiner {
  private readonly one: THREE.WebGLRenderTarget;
  private readonly sum: THREE.WebGLRenderTarget;
  private readonly screen = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private readonly add: THREE.ShaderMaterial;
  private readonly show: THREE.ShaderMaterial;
  private readonly size = new THREE.Vector2();
  count = 0;

  private readonly renderer: THREE.WebGLRenderer;
  private readonly diorama: Diorama;
  readonly total: number;

  constructor(renderer: THREE.WebGLRenderer, diorama: Diorama, total: number) {
    this.renderer = renderer; this.diorama = diorama; this.total = total;
    const options = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false } as const;
    this.one = new THREE.WebGLRenderTarget(1, 1, options);
    this.sum = new THREE.WebGLRenderTarget(1, 1, { ...options, depthBuffer: false });
    const plain = { depthTest: false, depthWrite: false, vertexShader: quad };
    this.add = new THREE.ShaderMaterial({ ...plain, uniforms: { t: { value: this.one.texture } }, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, transparent: true, fragmentShader: 'uniform sampler2D t; varying vec2 vUv; void main(){ gl_FragColor=min(texture2D(t,vUv),vec4(40.)); }' });
    this.show = new THREE.ShaderMaterial({ ...plain, uniforms: Object.assign({ t: { value: this.sum.texture }, uCount: { value: 1 } }, diorama.uniforms), fragmentShader: SURFACE_GLSL.show });
    this.screen.frustumCulled = false;
    this.scene.add(this.screen);
  }

  reset() { this.count = 0; }
  get done() { return this.count >= this.total; }
  /** Whether the mean has reached the canvas. */
  get shown() { return this.count >= Math.min(ENOUGH, this.total); }

  /** Adds one exposure and, once there are enough, draws the mean on the canvas. */
  step(scene: THREE.Scene, camera: THREE.PerspectiveCamera) {
    const { renderer, one, sum, diorama } = this, full = renderer.getDrawingBufferSize(this.size), scale = Math.min(1, Math.sqrt(PIXELS / (full.x * full.y))), w = Math.round(full.x * scale), h = Math.round(full.y * scale);
    if (one.width !== w || one.height !== h) { one.setSize(w, h); sum.setSize(w, h); this.count = 0; }
    const k = this.count;
    const auto = renderer.autoClear;
    diorama.expose(k);
    camera.setViewOffset(w, h, ((k * 0.7548776662) % 1) - 0.5, ((k * 0.5698402910) % 1) - 0.5, w, h);
    renderer.autoClear = true;
    renderer.setRenderTarget(one);
    renderer.render(scene, camera);
    camera.clearViewOffset();
    diorama.expose(-1);
    renderer.autoClear = false;
    renderer.setRenderTarget(sum);
    this.add.blending = k ? THREE.CustomBlending : THREE.NoBlending;
    this.draw(this.add);
    renderer.autoClear = auto;
    renderer.setRenderTarget(null);
    this.count = k + 1;
    if (this.shown) this.present();
  }
  /** Draws the mean so far on the canvas. */
  present() { this.show.uniforms.uCount.value = this.count; this.draw(this.show); }
  private draw(material: THREE.ShaderMaterial) { this.screen.material = material; this.renderer.render(this.scene, this.camera); }

  dispose() { this.one.dispose(); this.sum.dispose(); this.add.dispose(); this.show.dispose(); this.screen.geometry.dispose(); }
}
