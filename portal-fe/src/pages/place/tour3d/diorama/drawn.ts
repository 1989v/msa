import * as THREE from 'three';
import { gableHouse, picketFence } from './gable';
import { hillFence, hillHouse, hillMural, hillParapet, hillSteps } from './hillside';

/** Corner data in the layout of the shared surface: material index, random tint, sky and bounce light 0-1. */
export interface Paint { material: number; random: number }
export type P3 = readonly [number, number, number];
const HILL_HOUSE = 8, GABLE_HOUSE = 10;
const FACADE = ['facade_apt', 'facade_office', 'facade_glass', 'facade_shop', 'facade_brick', 'facade_house', 'facade_paint'];

/** Collects plain faces and turns them into one mesh of the shared surface. Axes: x east, y north, z up. */
export class Drawing {
  private position: number[] = [];
  private normal: number[] = [];
  private uv: number[] = [];
  private index: number[] = [];
  private readonly material: (name: string) => number;
  constructor(mats: string[]) { this.material = (name) => Math.max(0, mats.indexOf(name)); }
  paint(name: string, random: number): Paint { return { material: this.material(name), random }; }
  private vertex(p: P3, n: P3, sky: number, bounce: number, u: number, v: number, paint: Paint) {
    const a = Math.abs(n[0]) + Math.abs(n[1]) + Math.abs(n[2]) || 1;
    let x = n[0] / a, y = n[1] / a;
    if (n[2] < 0) [x, y] = [(1 - Math.abs(y)) * (x >= 0 ? 1 : -1), (1 - Math.abs(x)) * (y >= 0 ? 1 : -1)];
    this.position.push(p[0], p[1], p[2], ((Math.round(paint.random * 255) >> 3) * 2048 + paint.material) / 65535);
    this.normal.push(Math.round(x * 127) + 128, Math.round(y * 127) + 128, Math.round(sky * 255), Math.round(bounce * 255));
    this.uv.push(u, v);
    return this.position.length / 4 - 1;
  }
  /** Corners run counter-clockwise seen from outside; `at` gives uv per corner in the unit of the material. */
  face(points: P3[], paint: Paint, at: number[][], sky: number[], bounce = 0.22, triangles?: number[][]) {
    const [a, b, c] = points, e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = Math.hypot(n[0], n[1], n[2]) || 1;
    const unit: P3 = [n[0] / l, n[1] / l, n[2] / l];
    const first = points.map((p, i) => this.vertex(p, unit, sky[i % sky.length], bounce, at[i]?.[0] ?? 0, at[i]?.[1] ?? 0, paint))[0];
    for (const t of triangles ?? points.slice(2).map((_, i) => [0, i + 1, i + 2])) this.index.push(first + t[0], first + t[1], first + t[2]);
  }
  /** Flat top over a ring that runs counter-clockwise. */
  top(ring: number[][], z: number, paint: Paint, sky: number) {
    const shape = ring.map(([x, y]) => new THREE.Vector2(x, y)), cut = THREE.ShapeUtils.triangulateShape(shape, []);
    if (!cut.length) return;
    const first = ring.map(([x, y]) => this.vertex([x, y, z], [0, 0, 1], sky, 0.05, 0, 0, paint))[0];
    for (const [a, b, c] of cut) {
      const turn = (ring[b][0] - ring[a][0]) * (ring[c][1] - ring[a][1]) - (ring[b][1] - ring[a][1]) * (ring[c][0] - ring[a][0]);
      this.index.push(first + a, first + (turn > 0 ? b : c), first + (turn > 0 ? c : b));
    }
  }
  box(x: number, y: number, z: number, w: number, d: number, h: number, turn: number, paint: Paint) {
    const c = Math.cos(turn), s = Math.sin(turn), ring = [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(([u, v]) => [x + u * c - v * s, y + u * s + v * c]);
    ring.forEach((a, i) => { const b = ring[(i + 1) % 4]; this.face([[a[0], a[1], z], [b[0], b[1], z], [b[0], b[1], z + h], [a[0], a[1], z + h]], paint, [], [0.55, 0.55, 0.8, 0.8]); });
    this.top(ring, z + h, paint, 1);
  }
  geometry(): THREE.BufferGeometry | null {
    if (!this.index.length) return null;
    const geometry = new THREE.BufferGeometry(), p = new THREE.BufferAttribute(new Float32Array(this.position), 4);
    geometry.setAttribute('position', p);
    geometry.setAttribute('aP', p);
    geometry.setAttribute('aN', new THREE.BufferAttribute(new Uint8Array(this.normal), 4, true));
    geometry.setAttribute('aU', new THREE.BufferAttribute(new Int16Array(this.uv.map((v) => Math.max(-32768, Math.min(32767, Math.round(v))))), 2, false));
    geometry.setIndex(new THREE.BufferAttribute(new Uint32Array(this.index), 1));
    geometry.computeBoundingSphere();
    return geometry;
  }
}
const generator = (seed: number) => () => { seed = (seed * 16807 + 11) % 2147483647; return seed / 2147483647; };

/** Height of a storey in the shader and the plain strip under its window, for each facade. */
const STOREY = [2.9, 3.3, 3.9, 3.3, 3.3, 3.3, 3.3], SILL = [0.5, 0.9, 0.18, 0.95, 0.95, 0.95, 0.95];
/** Wall height in the shader's metres that ends just above a whole number of storeys, so that no window is cut by the parapet. */
const storeys = (facade: number, height: number) => Math.max(1, Math.round((height - SILL[facade]) / STOREY[facade])) * STOREY[facade] + SILL[facade];
/** Ordinary buildings from [facade, height, base, random, green roof, corners, x0, y0, dx, dy, ...] in decimetres. A record that starts with 8 is a house of hillside.ts. */
export function drawBuildings(rows: Int16Array, mats: string[]): THREE.BufferGeometry | null {
  const drawing = new Drawing(mats);
  for (let at = 0; at < rows.length;) {
    const [facade, high, base, tint, green, n] = rows.subarray(at, at + 6), ring: number[][] = [];
    for (let i = 0, x = 0, y = 0; i < n; i++) { x += rows[at + 6 + i * 2]; y += rows[at + 7 + i * 2]; ring.push([x / 10, y / 10]); }
    if (facade >= HILL_HOUSE) { (facade >= GABLE_HOUSE ? gableHouse : hillHouse)(drawing, rows.subarray(at, at + 6 + n * 4)); at += 6 + n * 4; continue; }
    at += 6 + n * 2;
    const h = high / 10, z = base / 10, random = tint / 255, next = generator(tint * 7919 + high * 31 + n + 1);
    if (facade >= FACADE.length) { canopy(drawing, ring, z, h, random); continue; }
    const top = z + h + 0.6, parapet = h > 6 ? 0.9 : 0.4, wall = drawing.paint(FACADE[facade], random), cap = drawing.paint('concrete', random * 0.6);
    const roof = drawing.paint(green ? 'roof_green' : 'roof_grey', random);
    let run = 0, area = 0;
    ring.forEach((a, i) => {
      const b = ring[(i + 1) % n], length = Math.hypot(b[0] - a[0], b[1] - a[1]), e = [(b[1] - a[1]) / (length || 1), (a[0] - b[0]) / (length || 1)];
      const s = [run * 64, (run + length) * 64], t = storeys(facade, h + 0.6 + parapet) * 64;
      area += a[0] * b[1] - a[1] * b[0];
      drawing.face([[a[0], a[1], z], [b[0], b[1], z], [b[0], b[1], top + parapet], [a[0], a[1], top + parapet]], wall, [[s[0], 0], [s[1], 0], [s[1], t], [s[0], t]], [0.42, 0.42, 0.72, 0.72], 0.26);
      // Parapet: inner face and coping.
      const k = 0.22, c: P3 = [a[0] - e[0] * k, a[1] - e[1] * k, top + parapet], d: P3 = [b[0] - e[0] * k, b[1] - e[1] * k, top + parapet];
      drawing.face([[d[0], d[1], top], [c[0], c[1], top], c, d], cap, [], [0.5, 0.5, 0.85, 0.85]);
      drawing.face([[a[0], a[1], top + parapet], [b[0], b[1], top + parapet], d, c], cap, [], [1]);
      run += length;
    });
    drawing.top(ring, top, roof, 0.86);
    area = Math.abs(area) / 2;
    if (area < 60 || h < 6) continue;
    // Stair head, tanks and air units, kept away from the edge.
    const longest = ring.map((a, i) => [Math.hypot(ring[(i + 1) % n][0] - a[0], ring[(i + 1) % n][1] - a[1]), i]).sort((a, b) => b[0] - a[0])[0][1], p = ring[longest], q = ring[(longest + 1) % n], turn = Math.atan2(q[1] - p[1], q[0] - p[0]);
    const cx = ring.reduce((t, v) => t + v[0], 0) / n, cy = ring.reduce((t, v) => t + v[1], 0) / n, count = 1 + +(area > 120) + +(area > 250) + +(area > 700) * 2 + +(area > 1500) * 3;
    for (let i = 0; i < count; i++) {
      const corner = ring[Math.floor(next() * n)], share = i ? 0.15 + next() * 0.4 : 0.12, x = cx + (corner[0] - cx) * share, y = cy + (corner[1] - cy) * share;
      if (clearance(ring, x, y) < 2.3) continue;
      if (i === 0) drawing.box(x, y, top, 2.8 + next() * 1.6, 3 + next() * 2.4, 2.7, turn, cap);
      else drawing.box(x, y, top + 0.15, 0.9 + next() * 1.6, 0.8 + next(), 0.9 + next() * 0.8, turn, drawing.paint('metal', next()));
    }
  }
  return drawing.geometry();
}
/** Distance to the outline, negative outside. */
function clearance(ring: number[][], x: number, y: number) {
  let inside = false, best = Infinity;
  ring.forEach((a, i) => {
    const b = ring[(i + 1) % ring.length], dx = b[0] - a[0], dy = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1)));
    best = Math.min(best, Math.hypot(x - a[0] - dx * t, y - a[1] - dy * t));
    if (a[1] > y !== b[1] > y && x < (dx * (y - a[1])) / dy + a[0]) inside = !inside;
  });
  return inside ? best : -best;
}
function canopy(drawing: Drawing, ring: number[][], z: number, h: number, random: number) {
  const paint = drawing.paint('concrete', random), top = z + h + 0.6;
  ring.forEach((a, i) => { const b = ring[(i + 1) % ring.length]; drawing.face([[a[0], a[1], top - 0.35], [b[0], b[1], top - 0.35], [b[0], b[1], top], [a[0], a[1], top]], paint, [], [0.7]); });
  drawing.top(ring, top, paint, 1);
  const cx = ring.reduce((t, v) => t + v[0], 0) / ring.length, cy = ring.reduce((t, v) => t + v[1], 0) / ring.length;
  if (ring.length <= 8) ring.forEach((a) => drawing.box(a[0] + (cx - a[0]) * 0.08, a[1] + (cy - a[1]) * 0.08, z, 0.22, 0.22, h + 0.3, 0, paint));
}

/** EARTH is a courtyard wall of rammed earth on a stone footing under the same tiled coping. FIELD is piled up from rough stones, STRAW is a mud and stone wall under a coping of straw, RUBBLE the same wall under tiles, BRICK a red brick wall under a stone coping, LAVA a FIELD wall of dark lava stones. */
const HERITAGE = 0, FORTRESS = 1, RETAINING = 3, EARTH = 4, FIELD = 5, STRAW = 6, ALLEY = 7, PARAPET = 8, FENCE = 9, MURAL = 10, PICKET = 11, RUBBLE = 12, BRICK = 13, LAVA = 14;
/** Village walls have no straight edge: a point every `step` metres. */
function finer(line: number[][], step: number) {
  return line.flatMap((p, i) => {
    const q = line[i + 1], n = q ? Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / step)) : 1;
    return Array.from({ length: n }, (_, k) => (q ? p.map((v, j) => v + ((q[j] - v) * k) / n) : p));
  });
}
const noise = (p: number[], k: number) => { const s = Math.sin(p[0] * 12.99 + p[1] * 78.23 + k * 37.7) * 43758.5; return s - Math.floor(s); };
/** Wall of loose lava stones: every stone of the last course has its own height, width and tilt, so the skyline is broken. */
function looseWall(drawing: Drawing, line: number[][], point: (i: number, out: number, up: number) => P3, h: number, half: number) {
  const stone = drawing.paint('lavastone', 0.5), foot = half + 0.12, cap = (i: number) => h - 0.1 + 0.22 * noise(line[i], 1);
  let run = 0;
  for (let i = 0; i + 1 < line.length; i++) {
    const length = Math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]), u0 = (run % 60) * 460, u1 = u0 + length * 460, top = cap(i), tilt = (noise(line[i], 5) - 0.5) * 0.11, out = [1, -1].map((s) => half * (0.62 + 0.42 * noise(line[i], s + 3)));
    const rim = (k: number, s: number): P3 => point(i + k, s * out[s === 1 ? 0 : 1], top + (k ? tilt : -tilt)), waist = (k: number, s: number): P3 => point(i + k, s * (half * 0.96), h - 0.34);
    for (const s of [1, -1]) {
      const [a, b, u, v] = s === 1 ? [0, 1, u0, u1] : [1, 0, u1, u0];
      drawing.face([point(i + a, s * foot, -0.4), point(i + b, s * foot, -0.4), waist(b, s), waist(a, s)], stone, [[u, -184], [v, -184], [v, (h - 0.34) * 460], [u, (h - 0.34) * 460]], [0.4, 0.4, 0.62, 0.62]);
      drawing.face([waist(a, s), waist(b, s), rim(b, s), rim(a, s)], stone, [[u, (h - 0.34) * 460], [v, (h - 0.34) * 460], [v, top * 460], [u, top * 460]], [0.6, 0.6, 0.8, 0.8]);
    }
    drawing.face([rim(0, 1), rim(1, 1), rim(1, -1), rim(0, -1)], stone, [[u0, 0], [u1, 0], [u1, half * 920], [u0, half * 920]], [0.95]);
    for (const k of [0, 1]) { const s = k ? 1 : -1; drawing.face([waist(k, s), waist(k, -s), rim(k, -s), rim(k, s)], stone, [[0, 0], [half * 920, 0], [half * 920, 250], [0, 250]], [0.5]); }
    run += length;
  }
  for (const end of [0, line.length - 1]) { const s = end ? 1 : -1; drawing.face([point(end, foot * s, -0.4), point(end, -foot * s, -0.4), point(end, -half * 0.96 * s, h - 0.34), point(end, half * 0.96 * s, h - 0.34)], stone, [[0, -184], [half * 920, -184], [half * 920, h * 460], [0, h * 460]], [0.5]); }
}
/** Wall of rough stones: battered faces, an uneven top, and for STRAW a thick rounded coping. */
function roughWall(drawing: Drawing, line: number[][], point: (i: number, out: number, up: number) => P3, h: number, half: number, straw: boolean) {
  const stone = drawing.paint('fieldstone', 0.5), thatch = drawing.paint('thatch', 0.5), body = straw ? h - 0.3 : h;
  const top = line.map((p) => body + (straw ? 0 : (noise(p, 1) - 0.5) * 0.24)), bulge = (i: number, s: number) => half * (0.86 + 0.2 * noise(line[i], s + 3));
  const arc = [[half + 0.2, body - 0.1], [half + 0.24, body + 0.02], [half * 0.72, body + 0.22], [0, body + 0.3]], sag = (i: number) => (noise(line[i], 7) - 0.5) * 0.07;
  let run = 0;
  for (let i = 0; i + 1 < line.length; i++) {
    const length = Math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]), u0 = (run % 60) * 460, u1 = u0 + length * 460;
    for (const s of [1, -1]) {
      const [a, b, u, v] = s === 1 ? [i, i + 1, u0, u1] : [i + 1, i, u1, u0];
      drawing.face([point(a, s * (half + 0.12), -0.4), point(b, s * (half + 0.12), -0.4), point(b, s * bulge(b, s), top[b]), point(a, s * bulge(a, s), top[a])], stone, [[u, -184], [v, -184], [v, top[b] * 460], [u, top[a] * 460]], [0.4, 0.4, 0.68, 0.68]);
      if (straw) for (let k = 0; k + 1 < arc.length; k++) {
        const [o0, z0] = arc[k], [o1, z1] = arc[k + 1];
        drawing.face([point(a, s * o0, z0 + sag(a)), point(b, s * o0, z0 + sag(b)), point(b, s * o1, z1 + sag(b)), point(a, s * o1, z1 + sag(a))], thatch, [[u, k * 72], [v, k * 72], [v, k * 72 + 72], [u, k * 72 + 72]], [0.55 + k * 0.15]);
      }
      else drawing.face([point(a, s * bulge(a, s), top[a]), point(b, s * bulge(b, s), top[b]), point(b, 0, top[b] + 0.07), point(a, 0, top[a] + 0.07)], stone, [[u, 0], [v, 0], [v, half * 460], [u, half * 460]], [0.95]);
    }
    run += length;
  }
  for (const end of [0, line.length - 1]) {
    const s = end ? 1 : -1;
    drawing.face([point(end, (half + 0.12) * s, -0.4), point(end, -(half + 0.12) * s, -0.4), point(end, -half * 0.9 * s, top[end]), point(end, half * 0.9 * s, top[end])], stone, [[0, -184], [half * 920, -184], [half * 920, body * 460], [0, body * 460]], [0.5]);
    if (straw) drawing.face([...arc.map(([o, z]) => point(end, o * s, z + sag(end))), ...arc.slice(0, -1).reverse().map(([o, z]) => point(end, -o * s, z + sag(end)))], thatch, [], [0.6]);
  }
}
/** Walls from [style, height dm, thickness cm, parapet dm, points, x0, y0, z0, dx, dy, dz, ...]. */
export function drawWalls(rows: Int16Array, mats: string[]): THREE.BufferGeometry | null {
  const drawing = new Drawing(mats);
  for (let at = 0; at < rows.length;) {
    const [style, high, thick, crest, count] = rows.subarray(at, at + 5), read: number[][] = [], rough = style === FIELD || style === STRAW || style === LAVA;
    for (let i = 0, x = 0, y = 0, z = 0; i < count; i++) { x += rows[at + 5 + i * 3]; y += rows[at + 6 + i * 3]; z += rows[at + 7 + i * 3]; read.push([x / 10, y / 10, z / 10]); }
    at += 5 + count * 3;
    if (style === ALLEY) { hillSteps(drawing, read, high / 10, crest > 0); continue; }
    if (style === PARAPET) { hillParapet(drawing, read, crest); continue; }
    if (style === MURAL) { hillMural(drawing, read, high / 10, crest); continue; }
    if (style === PICKET) { picketFence(drawing, read); continue; }
    if (style === FENCE) { hillFence(drawing, read, crest > 0); continue; }
    const line = rough ? finer(read, style === LAVA ? 0.52 : 0.9) : read, n = line.length;
    const h = high / 10, half = thick / 200, parapet = crest / 10, stone = drawing.paint(style === 2 ? 'concrete' : style === RUBBLE ? 'fieldstone' : style === BRICK ? 'brickred' : 'ashlar', 0.4 + (n % 5) * 0.08), slab = drawing.paint('stone', 0.5), tile = drawing.paint('roofpat', 0.5), ridge = drawing.paint('ridgetile', 0.5);
    // Offset direction at every point, so that the faces of neighbouring lengths meet.
    const side = line.map((_, i) => { const a = line[Math.max(0, i - 1)], b = line[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, (a[0] - b[0]) / l]; });
    const point = (i: number, out: number, up: number): P3 => [line[i][0] + side[i][0] * out, line[i][1] + side[i][1] * out, line[i][2] + up];
    const grain = style === HERITAGE ? 256 * 2.6 : style === FORTRESS ? 256 * 1.3 : style === RUBBLE ? 460 : 256, tiled = style === HERITAGE || style === EARTH || style === RUBBLE, body = tiled ? h - 0.42 : h, footing = Math.min(0.5, body * 0.4), mud = style === EARTH ? drawing.paint('mud', 0.35 + (n % 5) * 0.1) : stone, batter = style === FORTRESS || style === RETAINING ? h * 0.07 : 0;
    if (style === LAVA) { looseWall(drawing, line, point, h, half); continue; }
    if (rough) { roughWall(drawing, line, point, h, half, style === STRAW); continue; }
    let run = 0;
    for (let i = 0; i + 1 < n; i++) {
      const length = Math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]), u0 = (run % 40) * grain / 4, u1 = u0 + length * grain / 4;
      const strip = (s: 1 | -1, o0: number, z0: number, o1: number, z1: number, paint: Paint, uv: number[][], sky: number[]) => {
        const [a, b] = s === 1 ? [i, i + 1] : [i + 1, i];
        drawing.face([point(a, s * o0, z0), point(b, s * o0, z0), point(b, s * o1, z1), point(a, s * o1, z1)], paint, uv, sky);
      };
      const faceUv = (z0: number, z1: number) => [[u0, z0 * grain], [u1, z0 * grain], [u1, z1 * grain], [u0, z1 * grain]].map(([u, v]) => [u * 4 > 32000 ? 32000 : u * 4, v]);
      const metres = length / 0.3, row = (run / 0.3) % 1;
      for (const s of [1, -1] as const) {
        if (style === EARTH) {
          strip(s, half + 0.05, -0.5, half + 0.03, footing, stone, faceUv(-0.5, footing), [0.38, 0.38, 0.5, 0.5]);
          strip(s, half + 0.03, footing, half, footing + 0.02, slab, [], [0.5]);
          strip(s, half, footing, half, body, mud, faceUv(footing, body), [0.45, 0.45, 0.62, 0.62]);
        } else strip(s, half + batter, -0.5, half, body, stone, faceUv(-0.5, body), [0.38, 0.38, 0.62, 0.62]);
        if (tiled) {
          strip(s, half, body, half + 0.2, body + 0.1, slab, [], [0.4]);
          strip(s, half + 0.24, body + 0.08, half + 0.24, body + 0.16, drawing.paint('tile', 0.4), [], [0.6]);
          strip(s, half + 0.24, body + 0.16, 0.09, body + 0.5, tile, [[0, row * 64], [0, (row + metres) * 64], [3.2 * 128, (row + metres) * 64], [3.2 * 128, row * 64]], [0.95]);
          strip(s, 0.09, body + 0.48, 0.07, body + 0.68, ridge, [], [0.9]);
        } else if (parapet) {
          const lane = Math.max(0.35, half * 0.36);
          if (s === 1) {
            strip(1, half, body, half, body + parapet, stone, faceUv(0, parapet), [0.6, 0.6, 0.9, 0.9]);
            strip(-1, -(half - lane), body, -(half - lane), body + parapet, stone, faceUv(0, parapet), [0.6, 0.6, 0.9, 0.9]);
            drawing.face([point(i, half + 0.06, body + parapet), point(i + 1, half + 0.06, body + parapet), point(i + 1, half - lane - 0.06, body + parapet + 0.12), point(i, half - lane - 0.06, body + parapet + 0.12)], slab, [], [1]);
          }
        }
      }
      if (tiled) drawing.face([point(i, 0.07, body + 0.68), point(i + 1, 0.07, body + 0.68), point(i + 1, -0.07, body + 0.68), point(i, -0.07, body + 0.68)], tile, [], [1]);
      else if (style === BRICK) {
        for (const s of [1, -1] as const) { strip(s, half + 0.05, body, half + 0.05, body + 0.1, slab, [], [0.7]); strip(s, half, body, half + 0.05, body, slab, [], [0.4]); }
        drawing.face([point(i, half + 0.05, body + 0.1), point(i + 1, half + 0.05, body + 0.1), point(i + 1, -half - 0.05, body + 0.1), point(i, -half - 0.05, body + 0.1)], slab, [], [0.95]);
      } else drawing.face([point(i, half, body), point(i + 1, half, body), point(i + 1, -half, body), point(i, -half, body)], slab, [], [0.95]);
      run += length;
    }
    for (const end of [0, n - 1]) {
      const s = end ? 1 : -1, outline = [[-half - batter, -0.5], [half + batter, -0.5], [half, body], [-half, body]].map(([o, z]) => point(end, o * -s, z));
      drawing.face(outline, stone, [], [0.5]);
      if (tiled) drawing.face([point(end, (half + 0.24) * -s * -1, body + 0.1), point(end, (half + 0.24) * -s, body + 0.1), point(end, 0, body + 0.66)], drawing.paint('tile', 0.4), [], [0.7]);
    }
  }
  return drawing.geometry();
}
