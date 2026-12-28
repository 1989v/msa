import * as THREE from 'three';
import type { GuideFootprint } from './guide-mapping';
import { fitSubjectCamera } from './scene-camera-fit';

export const gateGuideId = 'relation-10776430';
export function isGateCloseView(siteId: string, id: string) {
  return siteId === 'tour-128622' && id === gateGuideId;
}

/** A measured gate envelope, anchored to its actual OSM footprint rather than
 * the guide marker. Southeast front, with a small oblique angle for depth. */
export function gateCameraSubject(footprint: GuideFootprint, ground: number) {
  const xs = footprint.ring.filter((_, i) => i % 2 === 0);
  const zs = footprint.ring.filter((_, i) => i % 2 === 1);
  const target = new THREE.Vector3((Math.min(...xs) + Math.max(...xs)) / 2,
    ground + 14.28 / 2, (Math.min(...zs) + Math.max(...zs)) / 2);
  const front = new THREE.Vector3(.65, 0, .76).normalize();
  const right = new THREE.Vector3(front.z, 0, -front.x);
  const corners: THREE.Vector3[] = [];
  for (const x of [-11.48 / 2, 11.48 / 2])
    for (const z of [-3, 3])
      for (const y of [-14.28 / 2, 14.28 / 2])
        corners.push(target.clone().addScaledVector(right, x).addScaledVector(front, z).add(new THREE.Vector3(0, y, 0)));
  return { target, corners };
}

export function focusGateCamera(camera: THREE.PerspectiveCamera, target: THREE.Vector3,
  footprint: GuideFootprint, ground: number) {
  const subject = gateCameraSubject(footprint, ground);
  target.copy(subject.target);
  camera.position.copy(target).add(new THREE.Vector3(.772, .14, .636).normalize());
  fitSubjectCamera(camera, target, subject.corners, .76);
  camera.lookAt(target);
  camera.updateMatrixWorld(true);
}
