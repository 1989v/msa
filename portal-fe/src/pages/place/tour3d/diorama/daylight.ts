import * as THREE from 'three';

export interface Daylight { direction: THREE.Vector3; sun: THREE.Color; sky: THREE.Color; ground: THREE.Color; haze: THREE.Color; exposure: number; night: number }
const mix = (a: number[], b: number[], t: number) => new THREE.Color(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t);
const clamp = THREE.MathUtils.clamp;
/** Sun position and scene-linear light for a Korean day, `hour` 0-24. Noon values were measured from a clear-sky panorama. */
export function daylight(hour: number): Daylight {
  const angle = ((clamp(hour, 5.4, 18.9) - 5.4) / 13.5) * Math.PI;
  const height = Math.sin(angle) * 0.86, day = clamp((hour - 5.2) / 1.2, 0, 1) * clamp((19.2 - hour) / 1.2, 0, 1);
  const direction = new THREE.Vector3(Math.cos(angle), Math.max(0.07, height), 0.62).normalize();
  const high = clamp((direction.y - 0.08) / 0.5, 0, 1), warm = 1 - high;
  const sun = mix([5.2, 2.9, 1.25], [4.51, 4.55, 4.16], high).multiplyScalar(day);
  const sky = mix([0.17, 0.185, 0.26], [0.175, 0.215, 0.335], high).multiplyScalar(0.05 + 0.95 * day);
  const bounce = clamp(direction.y, 0.1, 1) * day;
  const ground = new THREE.Color(sun.r * bounce * 0.125 + 0.14 * sky.r, sun.g * bounce * 0.11 + 0.14 * sky.g, sun.b * bounce * 0.09 + 0.14 * sky.b);
  const haze = mix([0.95, 0.66, 0.46], [0.42, 0.6, 0.92], clamp(high * 1.6, 0, 1)).multiplyScalar(0.04 + 0.96 * day);
  // After dark the sky turns deep blue; the buildings are lit from the ground in the shader.
  const night = 1 - day;
  sky.lerp(new THREE.Color(0.016, 0.024, 0.046), night); haze.lerp(new THREE.Color(0.012, 0.018, 0.036), night);
  return { direction, sun, sky, ground, haze, exposure: 2 ** (0.62 + warm * 0.35 + night * 1.9), night };
}
