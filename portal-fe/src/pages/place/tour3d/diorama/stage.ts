import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { TREES, loadDiorama, type Diorama, type DioramaUrls } from './scene';
import { relayGestures } from './gestures';
import { Mirror, Surroundings } from './mirror';
import { EXPOSURES, Refiner } from './refine';

export interface ScreenPoint { x: number; y: number; shown: boolean }
export interface StageOptions {
  urls: DioramaUrls;
  small: boolean;
  signal: AbortSignal;
  /** Called after every drawn frame, with the canvas size in CSS pixels. */
  onFrame: (stage: Stage) => void;
  onTap: (stage: Stage, x: number, y: number) => void;
  onLost: () => void;
}
const EYE_HEIGHT = 1.6, SETTLE_MS = 140, FLIGHT_MS = 900, SLOW_FRAME_MS = 42, SLOW_EXPOSURE_MS = 260;
/** How close the camera may come to the surface it looks at, in metres. */
const CLOSEST = 2.5;
/** Share of the view height a building must fill before its parts are named. */
const PART_SHARE = 0.55;

/** Renders one diorama on demand: camera, input, and the depth read-back that tells which markers are hidden. */
export class Stage {
  readonly camera = new THREE.PerspectiveCamera(45, 1, 0.5, 24000);
  readonly controls: OrbitControls;
  width = 1;
  height = 1;
  private readonly scene = new THREE.Scene();
  private frame = 0;
  private settle = 0;
  private readonly refiner: Refiner;
  private refining = 0;
  private readonly mirror: Mirror;
  /** Left out on a small device: making its programs holds the page up once. */
  private readonly surroundings: Surroundings | null;
  private drawn = 0;
  private prepared: Promise<unknown> | null = null;
  private flight: { from: THREE.Vector3; to: THREE.Vector3; fromTarget: THREE.Vector3; toTarget: THREE.Vector3; start: number; rise: number } | null = null;
  private readonly depth = { target: new THREE.WebGLRenderTarget(1, 1), material: new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), pixels: new Uint8Array(4), fresh: false, view: new THREE.Matrix4() };
  private readonly sight = { target: new THREE.WebGLRenderTarget(4, 4), camera: new THREE.PerspectiveCamera(0.2, 1, 0.5, 24000), pixels: new Uint8Array(64) };
  /** Whether the controls turn about a surface that is really in view, not about the middle of a building. */
  private aimed = false;
  private ratio: number;
  private slow = 0;
  private last = 0;
  private disposed = false;
  private readonly stop: (() => void)[] = [];

  static async open(host: HTMLElement, options: StageOptions): Promise<Stage> {
    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    try {
      const opened: { stage?: Stage } = {};
      const diorama = await loadDiorama(options.urls, renderer, { small: options.small, signal: options.signal, invalidate: () => opened.stage?.changed() });
      if (options.signal.aborted) { diorama.dispose(); throw new DOMException('Aborted', 'AbortError'); }
      return (opened.stage = new Stage(host, renderer, diorama, options));
    } catch (error) {
      renderer.dispose();
      renderer.forceContextLoss();
      throw error;
    }
  }

  private readonly renderer: THREE.WebGLRenderer;
  readonly diorama: Diorama;
  private readonly options: StageOptions;

  private constructor(host: HTMLElement, renderer: THREE.WebGLRenderer, diorama: Diorama, options: StageOptions) {
    this.renderer = renderer; this.diorama = diorama; this.options = options;
    const canvas = renderer.domElement, { eye, target } = diorama.view;
    this.scene.add(diorama.root);
    this.refiner = new Refiner(renderer, diorama, options.small ? EXPOSURES.small : EXPOSURES.large);
    this.mirror = new Mirror(renderer, diorama);
    this.surroundings = options.small ? null : new Surroundings(renderer, diorama, 512);
    this.controls = new OrbitControls(this.camera, canvas);
    Object.assign(this.controls, { enableDamping: true, dampingFactor: 0.12, zoomToCursor: true, minDistance: CLOSEST, maxDistance: diorama.radius * 3, maxPolarAngle: Math.PI * 0.56, screenSpacePanning: true });
    this.camera.position.copy(eye);
    this.controls.target.copy(target);
    this.ratio = Math.min(window.devicePixelRatio || 1, options.small ? 1.5 : 2);
    renderer.setPixelRatio(this.ratio);
    canvas.tabIndex = 0;
    host.appendChild(canvas);
    this.stop.push(relayGestures(host, canvas));
    const listen = <K extends keyof HTMLElementEventMap>(type: K, handler: (event: HTMLElementEventMap[K]) => void) => { canvas.addEventListener(type, handler); this.stop.push(() => canvas.removeEventListener(type, handler)); };
    const change = () => this.changed();
    this.controls.addEventListener('change', change);
    const start = () => this.aim();
    this.controls.addEventListener('start', start);
    let pressed: { x: number; y: number; at: number } | null = null;
    listen('pointerdown', (event) => { pressed = event.isPrimary ? { x: event.clientX, y: event.clientY, at: performance.now() } : null; });
    listen('pointercancel', () => { pressed = null; });
    listen('pointerup', (event) => {
      if (!pressed || Math.hypot(event.clientX - pressed.x, event.clientY - pressed.y) > 6 || performance.now() - pressed.at > 500) return;
      const box = canvas.getBoundingClientRect();
      options.onTap(this, event.clientX - box.left, event.clientY - box.top);
    });
    listen('keydown', (event) => this.key(event));
    listen('webglcontextlost' as keyof HTMLElementEventMap, (event) => { event.preventDefault(); if (!this.disposed) options.onLost(); });
    const visible = () => { if (!document.hidden) this.changed(); };
    document.addEventListener('visibilitychange', visible);
    const size = new ResizeObserver(() => {
      this.width = Math.max(1, host.clientWidth); this.height = Math.max(1, host.clientHeight);
      renderer.setSize(this.width, this.height);
      this.camera.aspect = this.width / this.height;
      this.camera.updateProjectionMatrix();
      this.changed();
    });
    size.observe(host);
    this.stop.push(() => { this.controls.removeEventListener('change', change); this.controls.removeEventListener('start', start); document.removeEventListener('visibilitychange', visible); size.disconnect(); });
  }

  changed() {
    this.depth.fresh = false;
    if (!this.disposed && !this.frame) this.frame = requestAnimationFrame((now) => this.draw(now));
  }

  setTime(season: number, hour: number) { this.diorama.setTime(season, hour); this.surroundings?.stale(); this.changed(); }

  /** Moves to a building: in front of it, from the side the map maker found free of trees and roofs, filling most of the view. */
  visit(i: number) {
    const node = this.diorama.nodes[i], size = Math.max(node.r, node.h * 0.75), half = THREE.MathUtils.degToRad(this.camera.fov) / 2;
    const distance = (size * 1.12) / Math.tan(half) / Math.min(1, this.camera.aspect * 0.86), side = node.a - Math.PI / 2 + node.v[0], rise = node.v[1];
    const target = new THREE.Vector3(node.c[0], node.c[2] + node.h * 0.42, -node.c[1]);
    const eye = target.clone().add(new THREE.Vector3(Math.cos(side) * Math.cos(rise), Math.sin(rise), -Math.sin(side) * Math.cos(rise)).multiplyScalar(distance));
    this.fly(eye, target);
  }
  /** Moves to a spot on the ground, keeping the present direction of view. */
  approach(x: number, z: number) {
    const target = new THREE.Vector3(x, this.diorama.heightAt(x, z) + 4, z), direction = this.camera.position.clone().sub(this.controls.target).setY(0).normalize();
    this.fly(target.clone().addScaledVector(direction, 95).setY(target.y + 48), target);
  }
  home() { this.fly(this.diorama.view.eye, this.diorama.view.target); }
  /** Moves nearer (below 1) or farther (above 1) along the line of sight. A press during the move adds to it. */
  zoom(scale: number) {
    const eye = this.flight?.to ?? this.camera.position, goal = this.flight?.toTarget ?? this.controls.target;
    const target = this.aimed ? goal.clone() : this.firstSurface(eye, goal), offset = eye.clone().sub(target);
    this.fly(target.clone().add(offset.setLength(THREE.MathUtils.clamp(offset.length() * scale, CLOSEST, this.controls.maxDistance))), target, 0);
    this.aimed = true;
  }

  private fly(eye: THREE.Vector3, target: THREE.Vector3, rise = 0.12) {
    const floor = this.diorama.heightAt(eye.x, eye.z) + EYE_HEIGHT;
    const to = eye.clone().setY(Math.max(eye.y, floor));
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) { this.camera.position.copy(to); this.controls.target.copy(target); this.flight = null; }
    else this.flight = { from: this.camera.position.clone(), to, fromTarget: this.controls.target.clone(), toTarget: target.clone(), start: performance.now(), rise };
    this.aimed = false;
    this.changed();
  }

  private key(event: KeyboardEvent) {
    if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', '+', '-', '='].includes(event.key)) return;
    event.preventDefault();
    this.aim();
    const offset = new THREE.Spherical().setFromVector3(this.camera.position.clone().sub(this.controls.target));
    if (event.key === '+' || event.key === '=') offset.radius *= 0.85;
    else if (event.key === '-') offset.radius *= 1.15;
    else if (event.key === 'ArrowLeft') offset.theta -= 0.12;
    else if (event.key === 'ArrowRight') offset.theta += 0.12;
    else offset.phi = THREE.MathUtils.clamp(offset.phi + (event.key === 'ArrowUp' ? -0.1 : 0.1), 0.05, this.controls.maxPolarAngle);
    this.camera.position.copy(this.controls.target).add(new THREE.Vector3().setFromSpherical(offset));
    this.changed();
  }

  private draw(now: number) {
    this.frame = 0;
    cancelAnimationFrame(this.refining);
    this.refiner.reset();
    if (this.disposed || document.hidden) return;
    const { camera, controls, diorama } = this;
    if (this.flight) {
      const { from, to, fromTarget, toTarget, start, rise } = this.flight, t = Math.min(1, (now - start) / FLIGHT_MS), ease = t * t * (3 - 2 * t);
      camera.position.lerpVectors(from, to, ease);
      // The middle of a long move rises so that it does not cut through roofs.
      camera.position.y += Math.sin(Math.PI * ease) * Math.min(60, from.distanceTo(to) * rise);
      controls.target.lerpVectors(fromTarget, toTarget, ease);
      if (t >= 1) this.flight = null;
      this.changed();
    }
    controls.update();
    const floor = diorama.heightAt(camera.position.x, camera.position.z) + EYE_HEIGHT;
    if (camera.position.y < floor) { camera.position.y = floor; camera.lookAt(controls.target); }
    const distance = camera.position.distanceTo(controls.target), near = THREE.MathUtils.clamp(Math.min(distance * 0.03, (camera.position.y - floor + EYE_HEIGHT) * 0.2), 0.25, 8);
    if (Math.abs(near - camera.near) > camera.near * 0.1) { camera.near = near; camera.updateProjectionMatrix(); }
    camera.updateMatrixWorld(true);
    diorama.update(camera, controls.target);
    this.pace(now);
    // A small device redraws the reflection every other frame while the view moves.
    if (!this.options.small || this.drawn++ % 2 === 0) this.mirror.draw(this.scene, camera, this.options.small ? 0.3 : 0.5);
    this.renderer.render(this.scene, camera);
    this.options.onFrame(this);
    window.clearTimeout(this.settle);
    this.settle = window.setTimeout(() => void this.rest(), SETTLE_MS);
  }

  /** Lowers the resolution while a slow device is moving; `rest` restores it. */
  private pace(now: number) {
    const spent = now - this.last;
    this.last = now;
    this.slow = spent > SLOW_FRAME_MS && spent < 400 ? this.slow + 1 : Math.max(0, this.slow - 1);
    if (this.slow > 6 && this.renderer.getPixelRatio() > 0.8) { this.renderer.setPixelRatio(Math.max(0.75, this.renderer.getPixelRatio() * 0.75)); this.slow = 0; }
  }

  private async rest() {
    if (this.disposed || this.frame) return;
    if (this.renderer.getPixelRatio() !== this.ratio) { this.renderer.setPixelRatio(this.ratio); this.renderer.render(this.scene, this.camera); }
    const { depth, renderer } = this, w = Math.min(480, Math.ceil(this.width / 2)), h = Math.max(1, Math.round((w * this.height) / this.width));
    depth.target.setSize(w, h);
    if (depth.pixels.length !== w * h * 4) depth.pixels = new Uint8Array(w * h * 4);
    this.drawDepth(this.camera, depth.target);
    depth.view.multiplyMatrices(this.camera.projectionMatrix, this.camera.matrixWorldInverse);
    depth.fresh = true;
    try { await renderer.readRenderTargetPixelsAsync(depth.target, 0, 0, w, h, depth.pixels); } catch { depth.fresh = false; return; }
    if (!depth.fresh || this.disposed) return;
    this.anchor();
    this.options.onFrame(this);
    await this.prepare();
    if (depth.fresh && !this.frame) {
      this.surroundings?.draw(this.scene, this.camera, this.surface(this.width / 2, this.height / 2) ?? this.controls.target);
      this.mirror.draw(this.scene, this.camera, 0.6);
    }
    if (depth.fresh && !this.frame) { this.last = performance.now(); this.refining = requestAnimationFrame((now) => this.refine(now)); }
  }

  /** Draws how far everything is, trees included, into a target. */
  private drawDepth(camera: THREE.PerspectiveCamera, target: THREE.WebGLRenderTarget) {
    const { renderer, scene, diorama } = this;
    diorama.backdrop.visible = false;
    scene.overrideMaterial = this.depth.material;
    renderer.setRenderTarget(target);
    renderer.setClearColor(0xffffff, 1);
    renderer.clear();
    diorama.trees.group.visible = false;
    renderer.render(scene, camera);
    scene.overrideMaterial = null;
    diorama.trees.group.visible = true;
    diorama.trees.measure(true);
    camera.layers.set(TREES);
    renderer.autoClear = false;
    renderer.render(scene, camera);
    renderer.autoClear = true;
    camera.layers.set(0);
    diorama.trees.measure(false);
    renderer.setRenderTarget(null);
    diorama.backdrop.visible = true;
  }

  /** The first surface between an eye and the point it looks at, or that point when nothing stands there. */
  private firstSurface(eye: THREE.Vector3, goal: THREE.Vector3): THREE.Vector3 {
    const { camera, target, pixels } = this.sight;
    camera.position.copy(eye);
    camera.lookAt(goal);
    camera.updateMatrixWorld(true);
    this.drawDepth(camera, target);
    this.renderer.readRenderTargetPixels(target, 0, 0, 4, 4, pixels);
    let z = 1;
    for (let o = 0; o < pixels.length; o += 4) z = Math.min(z, pixels[o] / 256 + pixels[o + 1] / 65536 + pixels[o + 2] / 16777216);
    return z > 0.99999 ? goal.clone() : new THREE.Vector3(0, 0, z * 2 - 1).unproject(camera);
  }

  /** Input may come before the view has come to rest. The surface ahead is then measured at once, or the camera would head into a building. */
  private aim() {
    if (this.flight) { this.flight = null; this.aimed = false; }
    if (this.aimed) return;
    const { camera, controls } = this, hit = this.firstSurface(camera.position, controls.target);
    controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(new THREE.Vector3()), THREE.MathUtils.clamp(camera.position.distanceTo(hit), CLOSEST, controls.maxDistance));
    this.aimed = true;
  }

  /** The resting picture is drawn with one more light; its programs are built ahead so that the first rest does not stall. */
  private prepare() {
    if (this.prepared) return this.prepared;
    const { renderer, scene, camera, diorama } = this;
    diorama.expose(0);
    this.prepared = renderer.compileAsync(scene, camera);
    diorama.expose(-1);
    return this.prepared;
  }

  /** Adds one exposure to the resting picture per frame. A slow device stops as soon as the picture is good enough to show. */
  private refine(now: number) {
    if (this.disposed || this.frame || document.hidden || !this.depth.fresh) return;
    const { refiner } = this;
    refiner.step(this.scene, this.camera);
    const slow = refiner.count > 1 && now - this.last > SLOW_EXPOSURE_MS;
    this.last = now;
    if (!refiner.done && !(slow && refiner.shown)) this.refining = requestAnimationFrame((next) => this.refine(next));
  }

  /** Turning and zooming go about whatever stands in the middle of the view, so the camera stops in front of a wall instead of passing through it. */
  private anchor() {
    if (this.flight) return;
    const { camera, controls } = this, hit = this.surface(this.width / 2, this.height / 2);
    if (!hit) return;
    const distance = THREE.MathUtils.clamp(camera.position.distanceTo(hit), CLOSEST, controls.maxDistance);
    controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(new THREE.Vector3()), distance);
    this.aimed = true;
  }

  /** The point of the scene drawn at a screen position, or null for the sky and while the camera moves. */
  private surface(x: number, y: number): THREE.Vector3 | null {
    if (!this.depth.fresh) return null;
    const { width, height } = this.depth.target, column = Math.floor((x / this.width) * width), row = Math.floor((1 - y / this.height) * height);
    if (column < 0 || row < 0 || column >= width || row >= height) return null;
    const o = (row * width + column) * 4, d = this.depth.pixels, z = d[o] / 256 + d[o + 1] / 65536 + d[o + 2] / 16777216;
    return z > 0.99999 ? null : new THREE.Vector3((x / this.width) * 2 - 1, 1 - (y / this.height) * 2, z * 2 - 1).unproject(this.camera);
  }

  /** Screen position of a point. While the camera moves only the frame edge counts; at rest, whatever stands in front hides it. */
  project(at: THREE.Vector3, slack = 0.5): ScreenPoint {
    const p = at.clone().project(this.camera), x = ((p.x + 1) / 2) * this.width, y = ((1 - p.y) / 2) * this.height;
    if (p.z < -1 || p.z > 1 || Math.abs(p.x) > 1 || Math.abs(p.y) > 1) return { x, y, shown: false };
    if (!this.depth.fresh) return { x, y, shown: true };
    const { width, height } = this.depth.target, column = Math.round(((p.x + 1) / 2) * (width - 1)), row = Math.round(((p.y + 1) / 2) * (height - 1));
    let farthest = 0;
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
      const o = (THREE.MathUtils.clamp(row + j, 0, height - 1) * width + THREE.MathUtils.clamp(column + i, 0, width - 1)) * 4, d = this.depth.pixels;
      farthest = Math.max(farthest, d[o] / 256 + d[o + 1] / 65536 + d[o + 2] / 16777216);
    }
    const { near, far } = this.camera, metres = (z: number) => (near * far) / (far - z * (far - near));
    const own = -at.clone().applyMatrix4(this.camera.matrixWorldInverse).z;
    return { x, y, shown: metres(Math.min(farthest, 0.9999999)) + slack + own * 0.01 >= own };
  }

  /** The building standing under a screen position, or -1. */
  at(x: number, y: number): number {
    const hit = this.surface(x, y);
    if (!hit) return -1;
    let best = -1, share = 1;
    this.diorama.nodes.forEach((node, i) => { const off = Math.hypot(node.c[0] - hit.x, -node.c[1] - hit.z) / node.r; if (off < share) { best = i; share = off; } });
    return best;
  }

  /** The building seen from close enough to name its parts, or -1. */
  subject(): number {
    const scale = 1 / Math.tan(THREE.MathUtils.degToRad(this.camera.fov) / 2);
    let best = -1, score = 0;
    this.diorama.nodes.forEach((node, i) => {
      if (!node.parts.length || !this.diorama.detailed(i)) return;
      const centre = new THREE.Vector3(node.c[0], node.c[2] + node.h / 2, -node.c[1]), range = Math.max(1, this.camera.position.distanceTo(centre) - node.r * 0.6), here = (node.r / range) * scale;
      const p = centre.project(this.camera);
      // The one in the middle of the view wins over a larger one at the edge.
      const value = Math.min(here, 2) / (0.5 + p.x * p.x + p.y * p.y);
      if (here > PART_SHARE && p.z < 1 && Math.abs(p.x) < 1.2 && Math.abs(p.y) < 1.4 && value > score) { score = value; best = i; }
    });
    return best;
  }

  dispose() {
    this.disposed = true;
    cancelAnimationFrame(this.frame);
    cancelAnimationFrame(this.refining);
    window.clearTimeout(this.settle);
    this.refiner.dispose();
    this.mirror.dispose();
    this.surroundings?.dispose();
    this.stop.forEach((stop) => stop());
    this.controls.dispose();
    this.diorama.dispose();
    this.depth.target.dispose();
    this.sight.target.dispose();
    this.depth.material.dispose();
    this.renderer.dispose();
    this.renderer.forceContextLoss();
    this.renderer.domElement.remove();
  }
}
