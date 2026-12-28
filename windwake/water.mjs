// Water surface: seabed depth and drift are baked per chunk from the same
// heights the terrain mesh uses, so the shader never reads the depth buffer
// back and the surface stays one quad.
export const WATER = Object.freeze({
  tiles: 8, texels: 32,           // 8x8 chunks wrap around a 256px texture
  minDepth: -4, maxDepth: 12,     // metres stored in one byte; land is negative
  absorption: .7,                 // per metre of water the sight line crosses
  shoreDepth: 5,                  // drift turns along the shore above this depth
  foamDepth: .3,                  // falling in starts here, so the edge must stay readable
  wind: Object.freeze([-.92, -.39]),
  speed: .55, cycle: 5,           // metres per second, seconds per ripple cycle
  rippleSize: 256, rippleMetres: 15,
});
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const byte = v => Math.round(clamp(v, 0, 1) * 255);
const wrap = (v, n) => ((v % n) + n) % n;

/** Texel origin of a chunk in the wrapping texture. */
export function waterTileOrigin(cx, cz) {
  return [wrap(cx, WATER.tiles) * WATER.texels, wrap(cz, WATER.tiles) * WATER.texels];
}
/** Wind with the part that would push water into the shore removed. */
export function waterDrift(depth, slopeX, slopeZ) {
  const [wx, wz] = WATER.wind, steep = Math.hypot(slopeX, slopeZ);
  if (steep < 1e-4) return [wx, wz];
  const t = clamp(depth / WATER.shoreDepth, 0, 1), near = 1 - t * t * (3 - 2 * t);
  const nx = slopeX / steep, nz = slopeZ / steep, into = (wx * nx + wz * nz) * near;
  return [wx - nx * into, wz - nz * into];
}
/** RGBA per texel: depth, drift x, drift z, unused. */
export function bakeWaterTile(cx, cz, chunkSize, waterLevel, heightAt) {
  const n = WATER.texels, step = chunkSize / n, side = n + 2, depth = new Float32Array(side * side);
  for (let j = 0; j < side; j++) for (let i = 0; i < side; i++)
    depth[j * side + i] = waterLevel - heightAt(cx * chunkSize + (i - .5) * step, cz * chunkSize + (j - .5) * step);
  const out = new Uint8Array(n * n * 4), range = WATER.maxDepth - WATER.minDepth;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const k = (j + 1) * side + i + 1, d = depth[k];
    const drift = waterDrift(d, (depth[k + 1] - depth[k - 1]) / (2 * step), (depth[k + side] - depth[k - side]) / (2 * step));
    out.set([byte((d - WATER.minDepth) / range), byte(drift[0] * .5 + .5), byte(drift[1] * .5 + .5), 255], (j * n + i) * 4);
  }
  return out;
}
/**
 * Tileable ripple slopes. Broad swell and fine chop are baked into one texture,
 * so the shader pays for a single pattern; whole wave counts keep edges seamless.
 */
export function rippleTexture() {
  const n = WATER.rippleSize, slopes = new Float32Array(n * n * 2), out = new Uint8Array(n * n * 4), table = new Float32Array(n);
  for (const [first, spread, height] of [[3, 1.15, 1], [8, 3.1, .62]]) for (let w = 0; w < 26; w++) {
    const angle = w * 2.399963 + first, count = first + (w % 13) * spread;
    const kx = Math.round(Math.cos(angle) * count), kz = Math.round(Math.sin(angle) * count), k = Math.hypot(kx, kz);
    for (let i = 0; i < n; i++) table[i] = Math.cos(i / n * Math.PI * 2 + w * 1.7) * height / (k * Math.sqrt(k / first));
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const c = table[(kx * i + kz * j) & (n - 1)], at = (j * n + i) * 2;
      slopes[at] += kx * c; slopes[at + 1] += kz * c;
    }
  }
  let peak = 0;
  for (const v of slopes) peak = Math.max(peak, Math.abs(v));
  for (let i = 0; i < n * n; i++) out.set([byte(slopes[i * 2] / peak * .5 + .5), byte(slopes[i * 2 + 1] / peak * .5 + .5), 128, 255], i * 4);
  return out;
}

// Shared by the sky pass and the water reflection so both show the same sky.
export const SKY_COLOR = `
vec3 skyColor(vec3 ray) {
  float elevation = clamp(ray.y, 0.0, 1.0);
  vec3 color = mix(uFog, vec3(0.35, 0.59, 0.67), pow(elevation, 0.72));
  vec3 sun = normalize(vec3(-0.48, 0.82, -0.30));
  float d = max(dot(ray, sun), 0.0);
  color += vec3(0.16, 0.12, 0.055) * pow(d, 18.0);
  color = mix(color, vec3(1.0, 0.96, 0.75), smoothstep(0.9989, 0.9993, d));
  if (ray.y > 0.04) {
    vec2 p = ray.xz / (ray.y + 0.2);
    float cloud = sin(p.x * 1.4 + uTime * 0.003) * sin(p.y * 2.1 + p.x * 0.7);
    float bands = smoothstep(0.46, 0.86, cloud) * (1.0 - smoothstep(0.48, 0.9, ray.y));
    color = mix(color, vec3(0.88, 0.89, 0.80), bands * 0.55);
  }
  return mix(color * vec3(0.43, 0.56, 0.78), color, (uDaylight - 0.55) / 0.45);
}`;
const f = v => Number(v).toFixed(4);
export const waterFragment = chunkSize => `
precision highp float;
varying vec3 vWorld;
varying vec4 vColor;
uniform vec3 uEye;
uniform vec3 uFog;
uniform float uTime;
uniform float uDaylight;
uniform vec3 uFoam;
uniform sampler2D uBed;
uniform sampler2D uRipple;
${SKY_COLOR}
// Two copies half a cycle apart: each restarts only while its weight is zero.
vec2 ripple(vec2 at, vec2 drift) {
  float p0 = fract(uTime / ${f(WATER.cycle)}), p1 = fract(uTime / ${f(WATER.cycle)} + 0.5);
  vec2 travel = drift * ${f(WATER.speed * WATER.cycle)};
  vec2 a = texture2D(uRipple, (at - travel * (p0 - 0.5)) / ${f(WATER.rippleMetres)}).rg;
  vec2 b = texture2D(uRipple, (at - travel * (p1 - 0.5)) / ${f(WATER.rippleMetres)} + 0.37).rg;
  return mix(a, b, abs(1.0 - 2.0 * p0)) * 2.0 - 1.0;
}
void main() {
  vec3 toEye = uEye - vWorld;
  float range = length(toEye);
  vec3 view = toEye / range;
  vec4 bed = texture2D(uBed, vWorld.xz / ${f(chunkSize * WATER.tiles)});
  float depth = max(bed.r * ${f(WATER.maxDepth - WATER.minDepth)} + ${f(WATER.minDepth)}, 0.0);
  vec2 drift = bed.gb * 2.0 - 1.0;
  vec2 slope = ripple(vWorld.xz, drift) * 0.24;
  vec3 normal = normalize(vec3(-slope.x, 1.0, -slope.y));
  // Refraction bounds how slanted the path under the surface can get.
  float below = sqrt(1.0 - (1.0 - view.y * view.y) / 1.77);
  float seabed = exp(-${f(WATER.absorption)} * depth / below);
  float mirror = 0.02 + 0.98 * pow(1.0 - max(dot(normal, view), 0.0), 5.0);
  vec3 ray = reflect(-view, normal);
  ray.y = max(ray.y, 0.02);
  // Ripple shading is what still reads from straight above, where nothing is reflected.
  vec3 body = vColor.rgb * (1.0 + dot(slope, vec2(0.85, 0.53)) * 1.0) * uDaylight;
  // The seabed is already in the frame, so its share is left to blending.
  float alpha = 1.0 - seabed * (1.0 - mirror);
  vec3 color = (body * (1.0 - seabed) * (1.0 - mirror) + skyColor(normalize(ray)) * mirror) / alpha;
  float edge = depth + (slope.x + slope.y) * 0.5;
  float foam = 0.6 * (1.0 - smoothstep(${f(WATER.foamDepth * .35)}, ${f(WATER.foamDepth)}, edge));
  color = mix(color, uFoam * uDaylight, foam / (alpha + foam - alpha * foam));
  alpha = alpha + foam - alpha * foam;
  color = mix(color, uFog, smoothstep(52.0, 155.0, range));
  gl_FragColor = vec4(color, alpha);
}`;
