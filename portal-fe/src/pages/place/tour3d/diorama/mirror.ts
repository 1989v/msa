import * as THREE from 'three';
import type { Diorama } from './scene';

/** Still water at one height, with points spread over it, each standing for an area in square metres. View coordinates. */
export interface Water { level: number; spots: { at: THREE.Vector3; area: number }[] }
/** Heights closer than this belong to one surface, in metres. */
const SAME_LEVEL = 0.35;

/** Sorts points on water into surfaces by their height. Specks too small to show a reflection are left out. */
export function gatherWaters(points: Iterable<{ at: THREE.Vector3; area: number }>): Water[] {
  const waters: Water[] = [];
  for (const point of points) {
    const water = waters.find((item) => Math.abs(item.level - point.at.y) < SAME_LEVEL);
    if (water) water.spots.push(point); else waters.push({ level: point.at.y, spots: [point] });
  }
  return waters.filter((water) => water.spots.reduce((sum, spot) => sum + spot.area, 0) > 60);
}

/** The surface that fills most of the view, or null when none is in sight from above. */
export function facingWater(waters: Water[], camera: THREE.Camera): Water | null {
  const frustum = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)), eye = camera.position;
  let best: Water | null = null, most = 0;
  for (const water of waters) {
    if (eye.y < water.level + 0.3) continue;
    let share = 0;
    for (const { at, area } of water.spots) if (frustum.containsPoint(at)) { const d = Math.max(8, eye.distanceTo(at)); share += (area * (eye.y - water.level)) / d ** 3; }
    if (share > most) { most = share; best = water; }
  }
  return most > 0.0008 ? best : null;
}

/** Draws the scene upside down, as the water in view shows it, for the water to look up. */
export class Mirror {
  private readonly camera = new THREE.PerspectiveCamera();
  private readonly target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
  private readonly size = new THREE.Vector2();
  private readonly renderer: THREE.WebGLRenderer;
  private readonly diorama: Diorama;

  constructor(renderer: THREE.WebGLRenderer, diorama: Diorama) { this.renderer = renderer; this.diorama = diorama; }

  /** `scale` is the width of the reflection as a share of the picture's. */
  draw(scene: THREE.Scene, camera: THREE.PerspectiveCamera, scale: number) {
    const { renderer, diorama, target, camera: below } = this, { uMir, uMirM, uMirL, uCut } = diorama.uniforms, water = facingWater(diorama.waters, camera);
    uMir.value = null;
    uMirL.value = -1e9;
    if (!water) return;
    const full = renderer.getDrawingBufferSize(this.size), w = Math.max(1, Math.round(full.x * scale)), h = Math.max(1, Math.round(full.y * scale));
    if (target.width !== w || target.height !== h) target.setSize(w, h);
    // The eye goes as far below the surface as it is above it; turned about its own axis so that no triangle changes its winding.
    const under = (v: THREE.Vector3) => v.setY(-v.y), forward = under(camera.getWorldDirection(new THREE.Vector3()));
    below.position.copy(camera.position).setY(2 * water.level - camera.position.y);
    below.up.copy(under(new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion)));
    below.lookAt(below.position.clone().add(forward));
    below.near = camera.near; below.far = camera.far;
    below.updateMatrixWorld(true);
    below.projectionMatrix.copy(camera.projectionMatrix);
    below.projectionMatrixInverse.copy(camera.projectionMatrixInverse);
    uCut.value = water.level + 0.04;
    renderer.setRenderTarget(target);
    renderer.render(scene, below);
    renderer.setRenderTarget(null);
    uCut.value = -1e9;
    uMir.value = target.texture;
    uMirL.value = water.level;
    (uMirM.value as THREE.Matrix4).set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(below.projectionMatrix).multiply(below.matrixWorldInverse);
  }

  dispose() { this.target.dispose(); }
}

/** Draws the scene once in every direction from a point in the open, for window glass to look up. Nothing is downloaded for it. */
export class Surroundings {
  private readonly target: THREE.WebGLCubeRenderTarget;
  private readonly eyes: THREE.CubeCamera;
  private readonly renderer: THREE.WebGLRenderer;
  private readonly diorama: Diorama;

  constructor(renderer: THREE.WebGLRenderer, diorama: Diorama, size: number) {
    this.renderer = renderer; this.diorama = diorama;
    this.target = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
    this.eyes = new THREE.CubeCamera(1, 24000, this.target);
  }

  /** The light or the season has changed: what was drawn no longer fits. */
  stale() { this.diorama.uniforms.uAroAt.value.w = 0; }

  /** `hit` is what the camera looks at. Nothing stands between the two, so a point on that line is in the open. */
  draw(scene: THREE.Scene, camera: THREE.Camera, hit: THREE.Vector3) {
    const { renderer, diorama, eyes, target } = this, { uAro, uAroAt, uMirL, uCut } = diorama.uniforms, held = uAroAt.value as THREE.Vector4;
    if (!diorama.glass) return;
    const away = camera.position.distanceTo(hit), at = hit.clone().lerp(camera.position, Math.min(0.4, 14 / away)), reach = THREE.MathUtils.clamp(away * 1.5, 40, 600);
    if (held.w > 0 && at.distanceTo(eyes.position) < held.w * 0.15 && Math.abs(held.w - reach) < held.w * 0.4) return;
    held.w = 0;
    uAro.value = null;
    uMirL.value = -1e9;
    // Above its lowest value the cut only asks for light that is not graded yet.
    uCut.value = -1e7;
    eyes.position.copy(at);
    eyes.update(renderer, scene);
    uCut.value = -1e9;
    uAro.value = target.texture;
    held.set(at.x, at.y, at.z, reach);
  }

  dispose() { this.target.dispose(); }
}
