import type { Drawing, Paint, P3 } from './drawn';
import { along } from './hillside';

/** Colours of clay tiles stand in the shader (family 40): the tint of a face is the number plus a shade 0-1. Painted walls share the table of family 38. */
const CLAYS = 8, WALLS = 16;
/** Houses away from the middle: openings lie flat on the wall. */
const PLAIN = 11;
const STOREY = 2.75, UNIT = 256, TOWER_CORNERS = 8;
/** What a side of the house has: nothing, windows, windows and the door; the last is hidden inside a neighbouring wing and is not drawn. */
const BLANK = 0, DOOR = 2, INSIDE = 3;
const random = (seed: number) => () => { seed = (seed * 48271 + 13) % 2147483647; return seed / 2147483647; };

/**
 * One white house under a steep tiled gable, or a wing of it, from
 * [10, storeys below the eaves, floor dm, seed, tile colour | wall colour << 3 | shutters << 8 | balcony << 9 | dormers << 10 | timber frame << 12 | chimney << 13, corners, x0, y0, dx, dy, ..., openings per side, ground dm per corner].
 * With four corners the ridge runs along the first side. Eight corners make a round tower with a pointed roof.
 */
export function gableHouse(draw: Drawing, row: Int16Array) {
  const [, storeys, floor, seed, code, n] = row, ring: number[][] = [], next = random(seed * 977 + row[6] * 31 + row[7] * 17 + 1);
  for (let i = 0, x = 0, y = 0; i < n; i++) { x += row[6 + i * 2]; y += row[7 + i * 2]; ring.push([x / 10, y / 10]); }
  const sides = row.subarray(6 + n * 2, 6 + n * 3), ground = row.subarray(6 + n * 3, 6 + n * 4), plain = row[0] === PLAIN;
  const clay = code & 7, colour = (code >> 3) & 31, shuttered = (code >> 8) & 1, balcony = (code >> 9) & 1, dormers = (code >> 10) & 3, framed = (code >> 12) & 1, chimney = (code >> 13) & 1, shade = next();
  const tile = draw.paint('claytile', (clay + 0.08 + shade * 0.84) / CLAYS), wall = draw.paint('housepaint', (colour + 0.08 + shade * 0.84) / WALLS), white = draw.paint('white', 0.6), cement = draw.paint('concrete', 0.35), dark = draw.paint('timber', 0.35 + shade * 0.4), gutter = draw.paint('blackmetal', 0.6), glass = draw.paint('glass', next());
  const z = floor / 10, eave = z + storeys * STOREY, sideAt = (i: number) => {
    const a = ring[i], b = ring[(i + 1) % n], length = Math.hypot(b[0] - a[0], b[1] - a[1]), t = [(b[0] - a[0]) / length, (b[1] - a[1]) / length], e = [t[1], -t[0]];
    const at = (u: number, h: number, out = 0): P3 => [a[0] + t[0] * u + e[0] * out, a[1] + t[1] * u + e[1] * out, h];
    /** Flat piece of the wall from its corners [along, height]. */
    const piece = (points: [number, number][], paint: Paint, out = 0, sky = [0.72]) => draw.face(points.map(([u, h]) => at(u, h, out)), paint, points.map(([u, h]) => [u * UNIT, (h - z) * UNIT]), sky);
    const panel = (u0: number, u1: number, h0: number, h1: number, paint: Paint, out = 0, sky = [0.5, 0.5, 0.72, 0.72]) => { if (u1 - u0 > 0.01 && h1 - h0 > 0.01) piece([[u0, h0], [u1, h0], [u1, h1], [u0, h1]], paint, out, sky); };
    /** A block standing out from the wall between two distances. */
    const block = (u0: number, u1: number, h0: number, h1: number, out: number, paint: Paint, from = 0) => {
      panel(u0, u1, h0, h1, paint, out);
      draw.face([at(u0, h1, out), at(u1, h1, out), at(u1, h1, from), at(u0, h1, from)], paint, [], [0.9]);
      draw.face([at(u0, h0, from), at(u1, h0, from), at(u1, h0, out), at(u0, h0, out)], paint, [], [0.3]);
      draw.face([at(u0, h0, from), at(u0, h0, out), at(u0, h1, out), at(u0, h1, from)], paint, [], [0.6]);
      draw.face([at(u1, h0, out), at(u1, h0, from), at(u1, h1, from), at(u1, h1, out)], paint, [], [0.6]);
      if (from) draw.face([at(u1, h0, from), at(u0, h0, from), at(u0, h1, from), at(u1, h1, from)], paint, [], [0.5]);
    };
    /** Window or glazed door set into the wall, with a frame, glazing bars, a sill and shutters. The hole itself is left by the caller. */
    const opening = (u0: number, u1: number, h0: number, h1: number, isDoor: boolean, leaves: boolean) => {
      const w = u1 - u0, c = (u0 + u1) / 2;
      if (plain) { panel(u0, u1, h0, h1, glass, 0, [0.5]); panel(c - 0.04, c + 0.04, h0, h1, white, 0.02); return; }
      const r = 0.12, d = -r + 0.035, f = 0.07;
      draw.face([at(u0, h0), at(u0, h1), at(u0, h1, -r), at(u0, h0, -r)].reverse(), wall, [], [0.45]);
      draw.face([at(u1, h0), at(u1, h1), at(u1, h1, -r), at(u1, h0, -r)], wall, [], [0.45]);
      draw.face([at(u0, h1), at(u1, h1), at(u1, h1, -r), at(u0, h1, -r)].reverse(), wall, [], [0.3]);
      draw.face([at(u0, h0), at(u1, h0), at(u1, h0, -r), at(u0, h0, -r)], cement, [], [0.6]);
      panel(u0, u1, h0, h1, glass, -r, [0.5]);
      for (const [p, q, g, h] of [[u0, u1, h0, h0 + f], [u0, u1, h1 - f, h1], [u0, u0 + f, h0 + f, h1 - f], [u1 - f, u1, h0 + f, h1 - f], [c - f / 2, c + f / 2, h0 + f, h1 - f]]) panel(p, q, g, h, white, d);
      const rows = isDoor ? 3 : 2;
      for (let k = 1; k < rows; k++) { const h = h0 + ((h1 - h0) * k) / rows; panel(u0 + f, u1 - f, h - 0.016, h + 0.016, white, d - 0.008); }
      if (!isDoor) block(u0 - 0.08, u1 + 0.08, h0 - 0.08, h0, 0.09, cement);
      if (leaves) for (const s of [0, 1]) {
        const p = s ? u1 + 0.04 : u0 - 0.04 - w * 0.46, q = p + w * 0.46; block(p, q, h0 - 0.03, h1 + 0.03, 0.05, dark);
        for (let k = 1; k < 7; k++) { const h = h0 + ((h1 - h0) * k) / 7; panel(p + 0.05, q - 0.05, h - 0.02, h + 0.035, gutter, 0.055, [0.4]); }
      }
    };
    return { length, at, piece, panel, block, opening };
  };
  if (n === TOWER_CORNERS) { tower(); return; }

  const eaves = sideAt(0), long = eaves.length, deep = sideAt(1).length, half = deep / 2, pitch = Math.min(framed ? 1.05 : 0.8 + shade * 0.16, 5.4 / half), ridge = eave + half * pitch;
  const lowest = [1, 3].filter((i) => sides[i] !== INSIDE).sort((p, q) => ground[p] + ground[(p + 1) % n] - ground[q] - ground[(q + 1) % n])[0];
  for (let i = 0; i < n; i++) {
    const kind = sides[i] & 3, first = sides[i] >> 2, side = sideAt(i), { length, at, piece, panel, block, opening } = side, gable = i % 2 === 1;
    if (kind === INSIDE) continue;
    const under = Math.min(ground[i], ground[(i + 1) % n]) / 10 - 0.6;
    if (under < z) { panel(0, length, under, z, cement, 0.04, [0.35, 0.35, 0.5, 0.5]); draw.face([at(0, z, 0.04), at(length, z, 0.04), at(length, z), at(0, z)], cement, [], [0.8]); }
    const beams: [number, number, number, number][] = [];
    for (let s = 0; s < storeys; s++) {
      const h = z + s * STOREY, up = h + STOREY, places = kind === BLANK || s < first || length < 1.9 ? 0 : Math.max(1, Math.floor((length - 0.6) / 2.7));
      if (framed) beams.push([0, length, up - 0.2, up]);
      if (!places) { panel(0, length, h, up, wall); continue; }
      const step = length / places, door = kind === DOOR && s === first ? Math.floor(next() * places) : -1, leaves = !!shuttered && step > 2.3;
      let edge = 0;
      for (let k = 0; k < places; k++) {
        const isDoor = k === door, tall = !isDoor && !gable && s === first && next() < 0.22, small = !isDoor && !tall && next() < 0.14, w = isDoor ? 1.05 : small ? 0.62 : Math.min(1.45, step * 0.44), c = step * (k + 0.5), u0 = c - w / 2, u1 = c + w / 2, h0 = h + (isDoor || tall ? 0.06 : small ? 1.25 : 0.88), h1 = h + 2.16;
        panel(edge, u0, h, up, wall); panel(u0, u1, h, h0, wall); panel(u0, u1, h1, up, wall); edge = u1;
        if (framed) { if (k) beams.push([step * k - 0.09, step * k + 0.09, h, up]); beams.push([u0 - 0.18, u0 - 0.02, h, up], [u1 + 0.02, u1 + 0.18, h, up]); }
        if (!isDoor || plain) { opening(u0, u1, h0, h1, isDoor || tall, leaves && !small); continue; }
        const r = 0.14;
        draw.face([at(u0, h0), at(u0, h1), at(u0, h1, -r), at(u0, h0, -r)].reverse(), wall, [], [0.4]); draw.face([at(u1, h0), at(u1, h1), at(u1, h1, -r), at(u1, h0, -r)], wall, [], [0.4]); draw.face([at(u0, h1), at(u1, h1), at(u1, h1, -r), at(u0, h1, -r)].reverse(), wall, [], [0.3]);
        panel(u0, u1, h0, h1, dark, -r, [0.5]); panel(c - 0.16, c + 0.16, h0 + 0.5, h1 - 0.25, glass, -r + 0.012, [0.5]);
        for (const [p, q] of [[u0, u0 + 0.07], [u1 - 0.07, u1]]) panel(p, q, h0, h1, white, -r + 0.03);
        block(u0 - 0.45, u1 + 0.45, Math.min(under + 0.4, h - 0.5), h + 0.02, 1.5, cement);
        // Tiled hood on two posts.
        const o = 1.55, p0 = u0 - 0.55, p1 = u1 + 0.55, h2 = h1 + 0.62, h3 = h1 + 0.02, run = Math.hypot(o, h2 - h3) * UNIT;
        draw.face([at(p0, h3 + 0.12, o), at(p1, h3 + 0.12, o), at(p1, h2 + 0.12), at(p0, h2 + 0.12)], tile, [[UNIT, UNIT], [UNIT + (p1 - p0) * UNIT, UNIT], [UNIT + (p1 - p0) * UNIT, UNIT + run], [UNIT, UNIT + run]], [0.92]);
        draw.face([at(p1, h3, o), at(p0, h3, o), at(p0, h2), at(p1, h2)], white, [], [0.3]); panel(p0, p1, h3, h3 + 0.12, white, o);
        draw.face([at(p0, h3, o), at(p0, h3 + 0.12, o), at(p0, h2 + 0.12), at(p0, h2)], white, [], [0.6]); draw.face([at(p1, h3 + 0.12, o), at(p1, h3, o), at(p1, h2), at(p1, h2 + 0.12)], white, [], [0.6]);
        for (const p of [p0 + 0.12, p1 - 0.26]) block(p, p + 0.14, h, h3 + 0.08, o - 0.08, white, o - 0.22);
      }
      panel(edge, length, h, up, wall);
    }
    // Balcony before the upper storey or the attic on the gable that looks down the slope.
    const deck = (h: number) => {
      const w = Math.min(length - 0.8, 4), u0 = length / 2 - w / 2, u1 = length / 2 + w / 2, o = 1.25;
      block(u0, u1, h - 0.16, h, o, white);
      for (const top of [0.12, 0.92]) block(u0 + 0.03, u1 - 0.03, h + top, h + top + 0.07, o - 0.04, dark, o - 0.11);
      for (let k = 0, count = Math.round(w / 0.17); k <= count; k++) { const u = u0 + 0.05 + ((w - 0.16) * k) / count; panel(u, u + 0.06, h + 0.12, h + 0.95, dark, o - 0.05); draw.face([at(u + 0.06, h + 0.12, o - 0.1), at(u, h + 0.12, o - 0.1), at(u, h + 0.95, o - 0.1), at(u + 0.06, h + 0.95, o - 0.1)], dark, [], [0.5]); }
      for (const [u, s] of [[u0 + 0.03, 1], [u1 - 0.03, -1]]) for (const top of [0.12, 0.5, 0.92]) { const q = [at(u, h + top, 0), at(u, h + top, o), at(u, h + top + 0.07, o), at(u, h + top + 0.07, 0)]; draw.face(s === 1 ? q : [...q].reverse(), dark, [], [0.6]); draw.face(s === 1 ? [...q].reverse() : q, dark, [], [0.5]); }
    };
    if (gable) {
      const c = length / 2, left = (h: number) => (h - eave) / pitch, right = (h: number) => length - left(h), high = !!balcony && i === lowest && !plain, w = high ? 1.7 : framed ? 1.2 : 1.1, h0 = eave + (high ? 0.08 : 0.72), h1 = eave + (high ? 2.1 : 1.82), room = (ridge - h1) / pitch > w / 2 + 0.2 && length > 4.5;
      if (!room) piece([[0, eave], [length, eave], [c, ridge]], wall);
      else {
        const u0 = c - w / 2, u1 = c + w / 2;
        piece([[0, eave], [length, eave], [right(h0), h0], [left(h0), h0]], wall); piece([[left(h0), h0], [u0, h0], [u0, h1], [left(h1), h1]], wall); piece([[u1, h0], [right(h0), h0], [right(h1), h1], [u1, h1]], wall); piece([[left(h1), h1], [right(h1), h1], [c, ridge]], wall);
        opening(u0, u1, h0, h1, high, !!shuttered && (ridge - h1) / pitch > w * 1.05); if (high) deck(eave + 0.02);
        if (framed) beams.push([u0 - 0.2, u0 - 0.02, eave, Math.min(ridge, eave + (u0 - 0.2) * pitch)], [u1 + 0.02, u1 + 0.2, eave, eave + (length - u1 - 0.2) * pitch], [left(h1 + 0.1), right(h1 + 0.1), h1 + 0.1, h1 + 0.28]);
      }
      if (framed) for (let u = 1.35; u < length - 0.8; u += 1.35) if (Math.abs(u - c) > w / 2 + 0.5) beams.push([u - 0.09, u + 0.09, eave, eave + Math.min(u - 0.09, length - u - 0.09) * pitch]);
    } else if (balcony && !plain && storeys > 1 && i === 0 && kind) deck(z + (storeys - 1) * STOREY + 0.04);
    if (framed) {
      for (const u of [0, length - 0.2]) beams.push([u, u + 0.2, z, eave]);
      beams.push([0, length, z, z + 0.2]);
      for (const [u0, u1, h0, h1] of beams) if (h1 - h0 > 0.1 && u1 - u0 > 0.05) plain ? panel(u0, u1, h0, h1, dark, 0.03) : block(u0, u1, h0, h1, 0.035, dark);
      // Braces lean from the foot of the outer posts.
      for (let s = 0; s < storeys; s++) for (const [u, v] of [[0.2, 0.95], [length - 0.2, length - 0.95]]) if (s >= first) { const h = z + s * STOREY + 0.2, q: [number, number][] = [[u, h + 0.1], [u, h + 0.36], [v, h + 2.3], [v, h + 2.04]]; piece(v > u ? [q[0], q[3], q[2], q[1]] : q, dark, 0.03); }
    }
    if (!plain && !gable && next() < 0.8) { const u = 0.12; block(u, u + 0.09, Math.max(under + 0.6, z - 0.4), eave - 0.05, 0.12, gutter, 0.03); }
  }

  // The roof: two slabs of tile over the walls.
  const o = framed ? 0.7 : 0.55, thick = 0.2, ends = [sides[3] === INSIDE ? 0 : 0.42, sides[1] === INSIDE ? 0 : 0.42], over = 0.12;
  for (const i of [0, 2]) {
    const side = sideAt(i), [e0, e1] = i === 0 ? ends : [ends[1], ends[0]], roof = (q: number) => eave + over + q * pitch, at = (u: number, q: number, down = 0): P3 => side.at(u, roof(q) - down, -q), u0 = -e0, u1 = long + e1, run = Math.hypot(half + o, (half + o) * pitch) * UNIT;
    draw.face([at(u0, -o), at(u1, -o), at(u1, half), at(u0, half)], tile, [[UNIT, UNIT], [UNIT + (u1 - u0) * UNIT, UNIT], [UNIT + (u1 - u0) * UNIT, UNIT + run], [UNIT, UNIT + run]], [0.96]);
    draw.face([at(u0, -o, thick), at(u1, -o, thick), at(u1, -o), at(u0, -o)], dark, [], [0.6]);
    draw.face([at(u1, -o, thick), at(u0, -o, thick), at(u0, half, thick), at(u1, half, thick)], white, [], [0.35]);
    // Boards along the edge of the gable.
    for (const [u, end, s] of [[u0, e0, 0], [u1, e1, 1]]) {
      if (!end) continue;
      const drop = plain ? thick : 0.32, q = [at(u, -o, drop), at(u, half, drop), at(u, half), at(u, -o)];
      draw.face(s ? q : [...q].reverse(), framed ? white : dark, [], [0.65]);
      if (!plain) { const v = u + (s ? -0.06 : 0.06), b = [at(v, -o, drop), at(v, half, drop), at(v, half, thick), at(v, -o, thick)]; draw.face(s ? [...b].reverse() : b, dark, [], [0.4]); }
    }
    if (plain) continue;
    side.block(u0 + 0.05, u1 - 0.05, roof(-o) - 0.16, roof(-o) - 0.04, o + 0.12, gutter, o + 0.01);
    const cap = [at(u0 - 0.02, half - 0.15), at(u1 + 0.02, half - 0.15), side.at(u1 + 0.02, roof(half) + 0.09, -half), side.at(u0 - 0.02, roof(half) + 0.09, -half)];
    draw.face([side.at(u0 - 0.02, roof(half - 0.15) + 0.05, -half + 0.15), side.at(u1 + 0.02, roof(half - 0.15) + 0.05, -half + 0.15), cap[2], cap[3]], tile, [], [1]);
    if (i === ((sides[2] & 3) === DOOR ? 2 : 0)) for (let k = 0; k < dormers; k++) dormer(side, long * ((k + 0.5) / dormers), at, roof);
  }
  if (chimney && !plain) {
    const p = sideAt(0).at(long * (0.24 + next() * 0.1), 0, -half + 0.7), q = ring[1], turn = Math.atan2(q[1] - ring[0][1], q[0] - ring[0][0]), brick = next() < 0.4 ? draw.paint('brickred', 0.6) : wall;
    draw.box(p[0], p[1], ridge - 1.4, 0.72, 0.6, 2.1, turn, brick); draw.box(p[0], p[1], ridge + 0.7, 0.86, 0.74, 0.1, turn, cement);
  }

  /** A window that stands out of the slope under its own small gable. */
  function dormer(side: ReturnType<typeof sideAt>, u: number, at: (u: number, q: number, down?: number) => P3, roof: (q: number) => number) {
    const w = 1.5, q0 = half * 0.3, base = roof(q0), head = base + 1.2, top = Math.min(head + 0.62, roof(half) - 0.05), a = u - w / 2, b = u + w / 2, back = (h: number) => Math.min(half, q0 + (h - base) / pitch), put = (p: number, q: number, h: number): P3 => side.at(p, h, -q);
    if (top < head + 0.2) return;
    draw.face([put(a, q0, base), put(b, q0, base), put(b, q0, head), put(u, q0, top), put(a, q0, head)], wall, [], [0.8]);
    draw.face([put(b, q0, base), put(b, back(head), head), put(b, q0, head)], wall, [], [0.6]); draw.face([put(a, q0, base), put(a, q0, head), put(a, back(head), head)], wall, [], [0.6]);
    const out = -q0 + 0.03; side.panel(u - 0.5, u + 0.5, base + 0.22, base + 1.12, white, out); for (const s of [0, 1]) side.panel(u - 0.43 + s * 0.45, u - 0.02 + s * 0.45, base + 0.29, base + 1.05, glass, out + 0.01, [0.5]);
    const fall = (top - head) / (w / 2), v = 0.24, low = head - v * fall, front = q0 - 0.28;
    for (const s of [-1, 1]) {
      const p = u + s * (w / 2 + v), q = [put(p, front, low + 0.06), put(u, front, top + 0.06), put(u, back(top), top + 0.06), put(p, back(low), low + 0.06)], uv = [[UNIT, UNIT], [UNIT, UNIT * 2], [UNIT * 2, UNIT * 2], [UNIT * 2, UNIT]];
      draw.face(s < 0 ? [...q].reverse() : q, tile, s < 0 ? [...uv].reverse() : uv, [0.92]);
      const edge = [put(p, front, low - 0.1), put(u, front, top - 0.1), put(u, front, top + 0.06), put(p, front, low + 0.06)]; draw.face(s < 0 ? edge : [...edge].reverse(), dark, [], [0.6]);
      const soffit = [put(p, front, low - 0.02), put(u, front, top - 0.02), put(u, q0, top - 0.02), put(p, q0, low - 0.02)]; draw.face(s < 0 ? soffit : [...soffit].reverse(), white, [], [0.35]);
    }
  }
  /** Eight-sided stair tower with narrow windows and a pointed roof. */
  function tower() {
    const cx = ring.reduce((s, p) => s + p[0], 0) / n, cy = ring.reduce((s, p) => s + p[1], 0) / n, r = Math.hypot(ring[0][0] - cx, ring[0][1] - cy), peak = eave + r * 2.1, grow = (p: number[], k: number, h: number): P3 => [cx + (p[0] - cx) * k, cy + (p[1] - cy) * k, h];
    for (let i = 0; i < n; i++) {
      const side = sideAt(i), { length, panel, opening } = side, under = Math.min(ground[i], ground[(i + 1) % n]) / 10 - 0.6;
      panel(0, length, under, z, cement, 0.02);
      for (let s = 0; s < storeys; s++) {
        const h = z + s * STOREY, up = h + STOREY, w = Math.min(0.72, length * 0.5), u0 = length / 2 - w / 2, u1 = length / 2 + w / 2;
        if (i % 2 || plain) { panel(0, length, h, up, wall); continue; }
        panel(0, u0, h, up, wall); panel(u1, length, h, up, wall); panel(u0, u1, h, h + 0.8, wall); panel(u0, u1, h + 2.2, up, wall); opening(u0, u1, h + 0.8, h + 2.2, false, false);
      }
      const a = ring[i], b = ring[(i + 1) % n], k = 1 + 0.4 / r, low = eave - 0.1;
      draw.face([grow(a, k, low), grow(b, k, low), [cx, cy, peak]], tile, [[UNIT, UNIT], [UNIT + length * k * UNIT, UNIT], [UNIT + (length * k * UNIT) / 2, UNIT + r * 2.4 * UNIT]], [0.95]);
      draw.face([grow(b, k, low), grow(a, k, low), grow(a, 0.98, low), grow(b, 0.98, low)], white, [], [0.35]);
      draw.face([grow(a, k, low - 0.12), grow(b, k, low - 0.12), grow(b, k, low), grow(a, k, low)], dark, [], [0.6]);
    }
    if (!plain) draw.box(cx, cy, peak - 0.1, 0.09, 0.09, 0.9, 0, gutter);
  }
}

/** White picket fence of a front garden. */
export function picketFence(draw: Drawing, line: number[][]) {
  const white = draw.paint('white', 0.7);
  along(line, 1.6, (point, length) => {
    const strip = (p: number, q: number, h0: number, h1: number, from: number, to: number, top: number) => {
      const m = (p + q) / 2;
      draw.face([point(p, to, h0), point(q, to, h0), point(q, to, h1), ...(top ? [point(m, to, h1 + top)] : []), point(p, to, h1)], white, [], [0.75]);
      draw.face([point(q, from, h0), point(p, from, h0), point(p, from, h1), ...(top ? [point(m, from, h1 + top)] : []), point(q, from, h1)], white, [], [0.65]);
    };
    strip(0, 0.09 / length, -0.5, 1.02, -0.045, 0.045, 0.05); strip(0, 1, 0.28, 0.36, -0.03, 0.01, 0); strip(0, 1, 0.68, 0.76, -0.03, 0.01, 0);
    const count = Math.max(3, Math.round(length / 0.16));
    for (let k = 1; k < count; k++) strip(k / count - 0.045 / length, k / count + 0.045 / length, 0.1, 0.86, 0.01, 0.03, 0.08);
  });
}
