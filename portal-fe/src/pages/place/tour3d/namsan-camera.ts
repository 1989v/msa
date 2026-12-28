import * as T from 'three';

export type ScreenBox = { x: number; y: number; w: number; h: number };
export const isNamsan = (id: string) => ['tour-126535', 'tour-126485'].includes(id);
export const isNamsanTower = (id: string) => id === 'relation-16474080';

/** Native scene pose supplies the viewing side. Never inherit an overhead orbit
 * when opening a guide. Base is the shaft datum, not a mesh height raycast. */
export function focusNamsanCamera(camera: T.PerspectiveCamera, target: T.Vector3,
  base: T.Vector3, pose: { eye: number[]; target: number[] }, close = false) {
  const direction = new T.Vector3().fromArray(pose.eye).sub(new T.Vector3().fromArray(pose.target)).normalize();
  target.copy(base).add(new T.Vector3(0, close ? 118.5 : 62, 0));
  const right = new T.Vector3().crossVectors(camera.up, direction).normalize();
  const up = new T.Vector3().crossVectors(direction, right).normalize();
  const tanV = Math.tan(T.MathUtils.degToRad(camera.fov) / 2);
  const tanH = tanV * camera.aspect;
  const occupancy = close ? .76 : .84;
  let distance = 0;
  // Full antenna, observation deck width, shaft and summit edge. Ridge is
  // deliberately local: fitting the city would erase the landmark silhouette.
  const anchors: T.Vector3[] = [];
  for (const y of [0, 237]) for (const x of [-17, 17]) for (const z of [-17, 17])
    anchors.push(base.clone().add(new T.Vector3(x, y, z)));
  if (!close) for (const x of [-60, 60]) for (const z of [-40, 40])
    anchors.push(base.clone().add(new T.Vector3(x, -25, z)));
  for (const anchor of anchors) {
    const q = anchor.sub(target), depth = q.dot(direction);
    distance = Math.max(distance, depth + Math.abs(q.dot(up)) / (tanV * occupancy),
      depth + Math.abs(q.dot(right)) / (tanH * .86), depth + camera.near * 2);
  }
  camera.position.copy(target).addScaledVector(direction, distance);
  camera.lookAt(target);
  camera.updateMatrixWorld(true);
}

export function overlaps(a: ScreenBox, b: ScreenBox, gap = 4) {
  return a.x < b.x + b.w + gap && a.x + a.w + gap > b.x && a.y < b.y + b.h + gap && a.y + a.h + gap > b.y;
}

/** Project the whole 237m shaft/antenna, including its deck width, not a single
 * POI dot. Returns nothing when behind the camera. */
export function towerScreenStrip(camera: T.PerspectiveCamera, base: T.Vector3, width: number, height: number): ScreenBox | undefined {
  const points: T.Vector3[] = [];
  for (const y of [0, 237]) for (const x of [-19, 19]) for (const z of [-19, 19]) {
    const p = base.clone().add(new T.Vector3(x, y, z));
    if (p.clone().applyMatrix4(camera.matrixWorldInverse).z >= 0) return;
    points.push(p.project(camera));
  }
  const xs = points.map(p => (p.x + 1) * width / 2), ys = points.map(p => (1 - p.y) * height / 2);
  return { x: Math.min(...xs) - 8, y: Math.min(...ys) - 8, w: Math.max(...xs) - Math.min(...xs) + 16, h: Math.max(...ys) - Math.min(...ys) + 16 };
}

export function avoidTowerLabel(box: ScreenBox, strip: ScreenBox | undefined, width: number, height: number): ScreenBox | undefined {
  if (!strip || !overlaps(box, strip)) return box;
  for (const x of [strip.x + strip.w + 8, strip.x - box.w - 8]) {
    const candidate = { ...box, x, y: T.MathUtils.clamp(box.y, 4, Math.max(4, height - box.h - 4)) };
    if (x >= 4 && x + box.w <= width - 4 && !overlaps(candidate, strip)) return candidate;
  }
  for (const y of [strip.y - box.h - 8, strip.y + strip.h + 8]) {
    const candidate = { ...box, x: T.MathUtils.clamp(box.x, 4, Math.max(4, width - box.w - 4)), y };
    if (y >= 4 && y + box.h <= height - 4 && !overlaps(candidate, strip)) return candidate;
  }
}
