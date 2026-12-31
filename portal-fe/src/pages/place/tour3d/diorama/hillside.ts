import type { Drawing, Paint, P3 } from './drawn';

/** Colours of painted walls and sheet roofs stand in the shader (families 38 and 39): the tint of a face is its number there plus a shade 0-1. */
const WALLS = 16, SHEETS = 16;
const BRICK = 16, FRONT_DOORS = [9, 10, 14, 15, 13], TANKS = [9, 9, 9, 5], GREEN_FLOOR = 8, GREY_FLOOR = 9;
/** Roofs: flat with a parapet, flat with a railing, sheet metal with a ridge, sheet metal falling to one side. */
const RAILED = 1, RIDGED = 2, LEANING = 3;
/** Houses away from the middle: openings lie flat on the wall. */
const PLAIN = 9;
const STOREY = 2.65, UNIT = 256;
const random = (seed: number) => () => { seed = (seed * 48271 + 13) % 2147483647; return seed / 2147483647; };

/**
 * One small house of a hillside village from
 * [8, storeys, floor dm, seed, roof | roof colour << 3 | wall colour << 7 | many wall pictures << 12, corners, x0, y0, dx, dy, ..., openings per side, ground dm per corner].
 * Openings: 0 a blank party wall, else 1 windows, 2 windows and the door, plus 4 for every storey the slope behind the house hides.
 */
export function hillHouse(draw: Drawing, row: Int16Array) {
  const [, storeys, floor, seed, code, n] = row, ring: number[][] = [], next = random(seed * 977 + row[6] * 31 + row[7] * 17 + 1);
  for (let i = 0, x = 0, y = 0; i < n; i++) { x += row[6 + i * 2]; y += row[7 + i * 2]; ring.push([x / 10, y / 10]); }
  const sides = row.subarray(6 + n * 2, 6 + n * 3), ground = row.subarray(6 + n * 3, 6 + n * 4);
  const roof = code & 7, sheetNumber = (code >> 3) & 15, colour = (code >> 7) & 31, gallery = code >> 12, z = floor / 10, top = z + storeys * STOREY + 0.12, shade = next();
  const painted = (number: number, tone = shade) => draw.paint('housepaint', (number + 0.08 + tone * 0.84) / WALLS), sheeted = (number: number, tone = shade) => draw.paint('sheetroof', (number + 0.08 + tone * 0.84) / SHEETS);
  const wall = colour === BRICK ? draw.paint('brickred', shade) : painted(colour), cement = draw.paint('concrete', 0.25 + shade * 0.5), glass = draw.paint('glass', next()), metal = draw.paint('metal', 0.6), leaf = draw.paint(next() < 0.66 ? 'white' : 'blackmetal', next()), floorPaint = sheeted(sheetNumber < 5 ? GREEN_FLOOR : GREY_FLOOR);
  const flat = roof <= RAILED, low = roof === RAILED ? 0.14 : 0.35 + shade * 0.4, plain = row[0] === PLAIN;
  // The upper storey of some houses steps back behind a terrace.
  const terrace = flat && !plain && n === 4 && storeys > 1 && next() < 0.45 ? setBack(ring, sides, storeys) : null;
  shell(ring, 0, terrace ? storeys - 1 : storeys, terrace ? 0.14 : low, terrace ? true : roof === RAILED);
  if (terrace) shell(terrace, storeys - 1, storeys, low, false);

  function shell(ring: number[][], from: number, storeys: number, low: number, railed: boolean) {
  const z = floor / 10 + from * STOREY, top = floor / 10 + storeys * STOREY + 0.12;
  ring.forEach((a, i) => {
    const b = ring[(i + 1) % n], length = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (length < 0.1) return;
    const t = [(b[0] - a[0]) / length, (b[1] - a[1]) / length], e = [t[1], -t[0]];
    const at = (u: number, h: number, out = 0): P3 => [a[0] + t[0] * u + e[0] * out, a[1] + t[1] * u + e[1] * out, h];
    const panel = (u0: number, u1: number, h0: number, h1: number, paint: Paint, out = 0, sky = [0.5, 0.5, 0.72, 0.72]) => {
      if (u1 - u0 > 0.01 && h1 - h0 > 0.01) draw.face([at(u0, h0, out), at(u1, h0, out), at(u1, h1, out), at(u0, h1, out)], paint, [[u0 * UNIT, (h0 - z) * UNIT], [u1 * UNIT, (h0 - z) * UNIT], [u1 * UNIT, (h1 - z) * UNIT], [u0 * UNIT, (h1 - z) * UNIT]], sky);
    };
    /** A thin slab standing out from the wall: front, top, bottom and both ends. */
    const ledge = (u0: number, u1: number, h0: number, h1: number, out: number, paint: Paint) => {
      panel(u0, u1, h0, h1, paint, out);
      draw.face([at(u0, h1, out), at(u1, h1, out), at(u1, h1), at(u0, h1)], paint, [], [0.9]);
      draw.face([at(u0, h0), at(u1, h0), at(u1, h0, out), at(u0, h0, out)], paint, [], [0.3]);
      draw.face([at(u0, h0), at(u0, h0, out), at(u0, h1, out), at(u0, h1)], paint, [], [0.6]);
      draw.face([at(u1, h0, out), at(u1, h0), at(u1, h1), at(u1, h1, out)], paint, [], [0.6]);
    };
    const under = Math.min(ground[i], ground[(i + 1) % n]) / 10 - 0.6;
    if (!from && under < z) panel(0, length, under, z, z - under > 1.1 ? cement : wall, 0, [0.35, 0.35, 0.5, 0.5]);
    const kind = sides[i] & 3, first = sides[i] >> 2, barred = next() < 0.2;
    for (let s = from; s < storeys; s++) {
      const h = floor / 10 + s * STOREY, up = s === storeys - 1 ? top : h + STOREY, places = !kind || s < first || length < 1.7 ? 0 : Math.max(1, Math.floor((length - 0.5) / 2.35));
      if (!places) { panel(0, length, h, up, wall); continue; }
      if (!plain && kind === 1 && s === first && length > 3.4 && length < 9 && next() < (gallery ? 0.6 : 0.16)) { panel(0, length, h, up, wall); picture(length, h, panel, at); continue; }
      const step = length / places, door = kind === 2 && s === first ? Math.floor(next() * places) : -1;
      let edge = 0;
      for (let k = 0; k < places; k++) {
        const isDoor = k === door, small = !isDoor && next() < 0.24, w = isDoor ? 0.92 : small ? 0.6 : Math.min(1.7, step * (0.5 + next() * 0.14)), c = step * (k + 0.5) + (next() - 0.5) * (step - w - 0.5) * 0.5;
        const u0 = c - w / 2, u1 = c + w / 2, h0 = h + (isDoor ? 0.04 : small ? 1.35 : 0.88), h1 = h + (isDoor ? 2.06 : small ? 1.95 : 2.08);
        panel(edge, u0, h, up, wall); panel(u0, u1, h, h0, wall); panel(u0, u1, h1, up, wall); edge = u1;
        if (plain) { panel(u0, u1, h0, h1, isDoor ? painted(9, next()) : glass, 0, [0.5]); if (!isDoor) panel(c - 0.04, c + 0.04, h0, h1, leaf, 0.02); continue; }
        const r = 0.09;   // the opening is set into the wall
        draw.face([at(u0, h0), at(u0, h1), at(u0, h1, -r), at(u0, h0, -r)].reverse(), wall, [], [0.4]);
        draw.face([at(u1, h0), at(u1, h1), at(u1, h1, -r), at(u1, h0, -r)], wall, [], [0.4]);
        draw.face([at(u0, h1), at(u1, h1), at(u1, h1, -r), at(u0, h1, -r)].reverse(), wall, [], [0.25]);
        draw.face([at(u0, h0), at(u1, h0), at(u1, h0, -r), at(u0, h0, -r)], cement, [], [0.6]);
        if (isDoor) {
          panel(u0, u1, h0, h1, painted(FRONT_DOORS[Math.floor(next() * FRONT_DOORS.length)], next()), -r, [0.4]);
          panel(u0 + 0.2, u1 - 0.2, h0 + 1.15, h1 - 0.22, glass, -r + 0.012, [0.5]);
          for (const [p, q] of [[u0, u0 + 0.06], [u1 - 0.06, u1]]) panel(p, q, h0, h1, metal, -r + 0.02);
          panel(u1 - 0.19, u1 - 0.13, h0 + 0.85, h0 + 1.05, metal, -r + 0.03);
          const shelter = sheeted([0, 1, 2, 5][Math.floor(next() * 4)], next()), y0 = h1 + 0.16;
          draw.face([at(u0 - 0.2, y0, 0.75), at(u1 + 0.2, y0, 0.75), at(u1 + 0.2, y0 + 0.22), at(u0 - 0.2, y0 + 0.22)], shelter, [[0, 0], [w * UNIT, 0], [w * UNIT, 200], [0, 200]], [0.9]);
          panel(u0 - 0.2, u1 + 0.2, y0 - 0.06, y0, shelter, 0.75);
          draw.face([at(u0 - 0.2, y0 + 0.16), at(u1 + 0.2, y0 + 0.16), at(u1 + 0.2, y0 - 0.06, 0.75), at(u0 - 0.2, y0 - 0.06, 0.75)], shelter, [], [0.25]);
          if (z - under > 0.35) ledge(u0 - 0.25, u1 + 0.25, h0 - 0.2, h0, 0.7, cement);
        } else {
          panel(u0, u1, h0, h1, glass, -r, [0.5]);
          const f = 0.055, d = -r + 0.025;
          panel(u0, u1, h0, h0 + f, leaf, d); panel(u0, u1, h1 - f, h1, leaf, d); panel(u0, u0 + f, h0 + f, h1 - f, leaf, d); panel(u1 - f, u1, h0 + f, h1 - f, leaf, d);
          if (!small) panel(c - f / 2, c + f / 2, h0 + f, h1 - f, leaf, d);
          ledge(u0 - 0.06, u1 + 0.06, h0 - 0.07, h0, 0.07, cement);
          if (barred && !small) for (let b = 1; b < 7; b++) { const x = u0 + ((u1 - u0) * b) / 7; panel(x - 0.012, x + 0.012, h0, h1, leaf, 0.03); }
        }
      }
      panel(edge, length, h, up, wall);
      if (!plain && s && length > 3 && next() < 0.3) ledge(length * 0.5 - 0.42, length * 0.5 + 0.42, h + 0.12, h + 0.7, 0.32, leaf);   // outdoor unit under a window
    }
    if (!plain && kind && next() < 0.45) { const u = 0.14; panel(u, u + 0.09, under + 0.6, top - 0.1, metal, 0.09); draw.face([at(u, under + 0.6), at(u, under + 0.6, 0.09), at(u, top - 0.1, 0.09), at(u, top - 0.1)], metal, [], [0.5]); draw.face([at(u + 0.09, under + 0.6, 0.09), at(u + 0.09, under + 0.6), at(u + 0.09, top - 0.1), at(u + 0.09, top - 0.1, 0.09)], metal, [], [0.5]); }
    if (!flat) return;
    // Parapet with a coping; where it is low a railing stands on it.
    const k = 0.13;
    if (!plain && kind) ledge(0, length, top - 0.2, top - 0.04, 0.2, wall);   // the slab of the roof stands out over the wall
    panel(0, length, top, top + low, wall);
    draw.face([at(length, top, -k), at(0, top, -k), at(0, top + low, -k), at(length, top + low, -k)], wall, [], [0.5, 0.5, 0.85, 0.85]);
    draw.face([at(-0.02, top + low, 0.03), at(length + 0.02, top + low, 0.03), at(length, top + low, -k - 0.03), at(0, top + low, -k - 0.03)], cement, [], [1]);
    if (railed && !plain) {
      const posts = Math.max(1, Math.round(length / 1.4)), bar = (u0: number, u1: number, h0: number, h1: number) => { panel(u0, u1, h0, h1, leaf, -0.04); draw.face([at(u1, h0, -0.08), at(u0, h0, -0.08), at(u0, h1, -0.08), at(u1, h1, -0.08)], leaf, [], [0.7]); draw.face([at(u0, h1, -0.04), at(u1, h1, -0.04), at(u1, h1, -0.08), at(u0, h1, -0.08)], leaf, [], [1]); };
      for (let p = 0; p < posts; p++) bar((length * p) / posts, (length * p) / posts + 0.045, top + low, top + 1);
      for (const h of [0.45, 0.7, 0.97]) bar(0, length, top + h, top + h + 0.04);
    }
  });
    if (flat) draw.top(ring, top, floorPaint, 0.84);
  }
  /** Plain fields of colour on a wall without windows: bands, discs or a row of peaks. */
  function picture(length: number, h: number, panel: (u0: number, u1: number, h0: number, h1: number, paint: Paint, out?: number, sky?: number[]) => void, at: (u: number, h: number, out?: number) => P3) {
    const tints = [0, 2, 5, 11, 9, 10, 12, 4], kind = Math.floor(next() * 3), tone = () => painted(tints[Math.floor(next() * tints.length)], next());
    if (kind === 0) for (let b = 0; b < 4; b++) panel(0.25, length - 0.25, h + 0.35 + b * 0.42, h + 0.77 + b * 0.42, tone(), 0.012);
    else if (kind === 1) for (let b = 0; b < Math.floor(length * 1.6); b++) {
      const r = 0.16 + next() * 0.24, u = r + 0.2 + next() * (length - 2 * r - 0.4), v = h + 0.7 + next() * 1.3, paint = tone();
      draw.face(Array.from({ length: 10 }, (_, k) => at(u + Math.cos((k / 5) * Math.PI) * r, v + Math.sin((k / 5) * Math.PI) * r, 0.012 + b * 0.002)), paint, [], [0.6]);
    } else for (let b = 0, count = Math.floor(length / 0.9); b < count; b++) {
      const w = (length - 0.4) / count, u = 0.2 + b * w; draw.face([at(u, h + 0.2, 0.012), at(u + w, h + 0.2, 0.012), at(u + w / 2, h + 0.8 + next() * 1.1, 0.012)], tone(), [], [0.6]);
    }
  }

  // Axes of the roof: along the longest side and across it.
  const longest = ring.map((a, i) => { const b = ring[(i + 1) % n]; return [Math.hypot(b[0] - a[0], b[1] - a[1]), i]; }).sort((p, q) => q[0] - p[0])[0][1], a = ring[longest], b = ring[(longest + 1) % n], turn = Math.atan2(b[1] - a[1], b[0] - a[0]), t = [Math.cos(turn), Math.sin(turn)], across = [-t[1], t[0]];
  const u = ring.map((p) => p[0] * t[0] + p[1] * t[1]), v = ring.map((p) => p[0] * across[0] + p[1] * across[1]), u0 = Math.min(...u), u1 = Math.max(...u), v0 = Math.min(...v), v1 = Math.max(...v), depth = v1 - v0;
  const place = (p: number, q: number, h: number): P3 => [t[0] * p + across[0] * q, t[1] * p + across[1] * q, h];
  if (flat) {
    if (terrace) return;
    const cu = (u0 + u1) / 2, cv = (v0 + v1) / 2, room = (u1 - u0) * depth;
    if (!plain && storeys > 1 && room > 42 && next() < 0.6) {
      const p = place(cu + (u1 - u0) * 0.22, cv + depth * 0.08, top);
      draw.box(p[0], p[1], top, 2.3, 2.5, 2.25, turn, wall); draw.box(p[0], p[1], top + 2.25, 2.6, 2.8, 0.12, turn, cement);
    }
    if (room > 16 && next() < 0.55) tank(draw, place(cu - (u1 - u0) * (0.18 + next() * 0.12), cv + (next() - 0.5) * depth * 0.4, top), 0.48 + next() * 0.14, turn, painted(TANKS[Math.floor(next() * TANKS.length)], next()), metal);
    return;
  }
  const sheet = sheeted(sheetNumber), dark = sheeted(sheetNumber, 0), o = 0.26, g = 0.16, thick = 0.07;
  const slope = (q0: number, h0: number, q1: number, h1: number) => {   // one sheet from its eave (q0) up to q1
    const s = q1 > q0 ? 1 : -1, [p0, p1] = s === 1 ? [u0 - g, u1 + g] : [u1 + g, u0 - g], run = Math.hypot(q1 - q0, h1 - h0) * UNIT;
    draw.face([place(p0, q0, h0), place(p1, q0, h0), place(p1, q1, h1), place(p0, q1, h1)], sheet, [[p0, 0], [p1, 0], [p1, run], [p0, run]].map(([p, y]) => [(p - u0) * UNIT, y]), [0.96]);
    draw.face([place(p0, q0, h0 - thick), place(p1, q0, h0 - thick), place(p1, q0, h0), place(p0, q0, h0)], dark, [], [0.6]);
    draw.face([place(p1, q0, h0 - thick), place(p0, q0, h0 - thick), place(p0, q1, h1 - thick), place(p1, q1, h1 - thick)], dark, [], [0.3]);
    draw.face([place(p1, q0, h0 - thick), place(p1, q1, h1 - thick), place(p1, q1, h1), place(p1, q0, h0)], dark, [], [0.6]);
    draw.face([place(p0, q1, h1 - thick), place(p0, q0, h0 - thick), place(p0, q0, h0), place(p0, q1, h1)], dark, [], [0.6]);
  };
  /** The walls go on up to the sheet: `height` gives its underside over a point across the house, `bend` where it changes direction. */
  const head = (height: (q: number) => number, bend: number | null) => ring.forEach((_, i) => {
    const j = (i + 1) % n, marks = [0, 1];
    if (bend !== null && (v[i] - bend) * (v[j] - bend) < 0) marks.splice(1, 0, (bend - v[i]) / (v[j] - v[i]));
    const length = Math.hypot(u[j] - u[i], v[j] - v[i]) * UNIT;
    for (let k = 0; k + 1 < marks.length; k++) {
      const [p, q] = marks.slice(k, k + 2).map((f) => ({ f, x: u[i] + (u[j] - u[i]) * f, y: v[i] + (v[j] - v[i]) * f })), hp = height(p.y), hq = height(q.y);
const corners: [number, number, number, number][] = [[p.x, p.y, top, p.f], [q.x, q.y, top, q.f]];
      if (hq - top > 0.02) corners.push([q.x, q.y, hq, q.f]);
      if (hp - top > 0.02) corners.push([p.x, p.y, hp, p.f]);
      if (corners.length > 2) draw.face(corners.map(([x, y, h]) => place(x, y, h)), wall, corners.map(([, , h, f]) => [f * length, (h - z) * UNIT]), [0.6]);
    }
  });
  if (roof === RIDGED) {
    const pitch = 0.24 + shade * 0.08, ridge = (v0 + v1) / 2, high = top + (depth / 2) * pitch + 0.04;
    slope(v0 - o, top - o * pitch + 0.04, ridge, high); slope(v1 + o, top - o * pitch + 0.04, ridge, high);
    head((q) => top + (depth / 2 - Math.abs(q - ridge)) * pitch, ridge);
    for (const s of [1, -1]) {
      const cap = [place(u0 - g, ridge - s * 0.17, high - 0.02), place(u1 + g, ridge - s * 0.17, high - 0.02), place(u1 + g, ridge, high + 0.05), place(u0 - g, ridge, high + 0.05)];
      draw.face(s === 1 ? cap : cap.reverse(), dark, [], [1]);
    }
  } else {
    const fall = Math.max(0.35, depth * (0.12 + shade * 0.05)), up = (q: number) => { let sum = 0, k = 0; ring.forEach((_, i) => { if (Math.abs(v[i] - q) < depth / 2) { sum += ground[i]; k++; } }); return k ? sum / k : 0; };
    const back = up(v1) >= up(v0), eave = back ? v0 : v1, ridge = back ? v1 : v0, s = back ? 1 : -1, rise = (fall / depth) * o;
    slope(eave - s * o, top - rise + 0.04, ridge + s * o, top + fall + rise + 0.04);
    head((q) => top + (fall * (q - eave)) / (ridge - eave), null);
  }
}
/** Ring of the top storey, moved back from the side with the door; the lot has to be deep enough. */
function setBack(ring: number[][], sides: Int16Array, storeys: number) {
  const front = sides.findIndex((s) => (s & 3) === 2);
  if (front < 0 || sides[front] >> 2 >= storeys - 1) return null;
  const at = (i: number) => ring[(front + i) % 4], [a, b, c, d] = [at(0), at(1), at(2), at(3)], depth = Math.min(Math.hypot(d[0] - a[0], d[1] - a[1]), Math.hypot(c[0] - b[0], c[1] - b[1]));
  if (depth < 4.6) return null;
  const k = 1.7 / depth, back = ring.map((p) => p);
  back[front] = [a[0] + (d[0] - a[0]) * k, a[1] + (d[1] - a[1]) * k];
  back[(front + 1) % 4] = [b[0] + (c[0] - b[0]) * k, b[1] + (c[1] - b[1]) * k];
  return back;
}
/** Round plastic water tank on a steel stand. */
function tank(draw: Drawing, [x, y, z]: P3, r: number, turn: number, paint: Paint, metal: Paint) {
  const foot = 0.45, high = r * 1.9, sides = 12, at = (k: number, q: number, h: number): P3 => [x + Math.cos((k / sides) * 2 * Math.PI) * q, y + Math.sin((k / sides) * 2 * Math.PI) * q, z + h];
  for (const [i, j] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) draw.box(x + (Math.cos(turn) * i - Math.sin(turn) * j) * r * 0.62, y + (Math.sin(turn) * i + Math.cos(turn) * j) * r * 0.62, z, 0.07, 0.07, foot, turn, metal);
  draw.box(x, y, z + foot - 0.06, r * 1.7, r * 1.7, 0.06, turn, metal);
  for (let k = 0; k < sides; k++) {
    draw.face([at(k, r * 0.94, foot), at(k + 1, r * 0.94, foot), at(k + 1, r, foot + high), at(k, r, foot + high)], paint, [], [0.5, 0.5, 0.8, 0.8]);
    draw.face([at(k, r, foot + high), at(k + 1, r, foot + high), at(k + 1, r * 0.3, foot + high + r * 0.34), at(k, r * 0.3, foot + high + r * 0.34)], paint, [], [0.95]);
    draw.face([at(k, r * 0.3, foot + high + r * 0.34), at(k + 1, r * 0.3, foot + high + r * 0.34), at(0, 0, foot + high + r * 0.36)], paint, [], [1]);
  }
}

/** An alley: concrete treads where the way is steep, a slab where it is not. A far one is a plain slope. */
export function hillSteps(draw: Drawing, line: number[][], width: number, far: boolean) {
  const tread = draw.paint('concrete', 0.55), riser = draw.paint('concrete', 0.3), half = width / 2;
  for (let i = 0; i + 1 < line.length; i++) {
    const [a, b] = [line[i], line[i + 1]], length = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (length < 0.2) continue;
    const t = [(b[0] - a[0]) / length, (b[1] - a[1]) / length], e = [t[1], -t[0]], rise = b[2] - a[2], count = !far && Math.abs(rise) / length > 0.13 ? Math.max(1, Math.round(Math.abs(rise) / 0.17)) : 1, sign = Math.sign(rise) || 1;
    const at = (u: number, out: number, h: number): P3 => [a[0] + t[0] * u + e[0] * out, a[1] + t[1] * u + e[1] * out, h];
    for (let k = 0; k < count; k++) {
      const u0 = (length * k) / count, u1 = (length * (k + 1)) / count, plain = count === 1, h0 = plain ? a[2] : a[2] + (rise * (k + (sign > 0 ? 1 : 0))) / count, h1 = plain ? b[2] : h0, drop = 0.5;
      draw.face([at(u0, half, h0), at(u1, half, h1), at(u1, -half, h1), at(u0, -half, h0)], tread, [], [0.9]);
      draw.face([at(u0, half, h0 - drop), at(u1, half, h1 - drop), at(u1, half, h1), at(u0, half, h0)], riser, [], [0.5]);
      draw.face([at(u1, -half, h1 - drop), at(u0, -half, h0 - drop), at(u0, -half, h0), at(u1, -half, h1)], riser, [], [0.5]);
      if (!plain) { const u = sign > 0 ? u0 : u1, [p, q] = sign > 0 ? [-half, half] : [half, -half]; draw.face([at(u, p, h0 - drop), at(u, q, h0 - drop), at(u, q, h0), at(u, p, h0)], riser, [], [0.55]); }
    }
  }
}

type Point = (i: number, out: number, up: number) => P3;
/** Painted parapet with small notches along the main street, on a concrete footing that holds the street up. */
export function hillParapet(draw: Drawing, line: number[][], number: number) {
  const paint = draw.paint('housepaint', (number + 0.6) / WALLS), cement = draw.paint('concrete', 0.3), half = 0.13;
  along(line, 1.5, (point, length) => {
    for (const s of [1, -1]) {
      const [p, q] = s === 1 ? [0, 1] : [1, 0], uv = [[0, 0], [length * UNIT, 0], [length * UNIT, UNIT], [0, UNIT]];
      draw.face([point(p, s * (half + 0.05), -2.2), point(q, s * (half + 0.05), -2.2), point(q, s * (half + 0.05), 0.22), point(p, s * (half + 0.05), 0.22)], cement, uv, [0.4, 0.4, 0.65, 0.65]);
      draw.face([point(p, s * half, 0.22), point(q, s * half, 0.22), point(q, s * half, 0.72), point(p, s * half, 0.72)], paint, uv, [0.6, 0.6, 0.75, 0.75]);
    }
    draw.face([point(0, half, 0.72), point(1, half, 0.72), point(1, -half, 0.72), point(0, -half, 0.72)], paint, [], [1]);
    for (const [p, q] of [[0.08, 0.92]]) {
      for (const s of [1, -1]) { const [u, v] = s === 1 ? [p, q] : [q, p]; draw.face([point(u, s * half, 0.72), point(v, s * half, 0.72), point(v, s * half, 0.92), point(u, s * half, 0.92)], paint, [], [0.8]); }
      draw.face([point(p, half, 0.92), point(q, half, 0.92), point(q, -half, 0.92), point(p, -half, 0.92)], paint, [], [1]);
      draw.face([point(p, -half, 0.72), point(p, half, 0.72), point(p, half, 0.92), point(p, -half, 0.92)], paint, [], [0.7]);
      draw.face([point(q, half, 0.72), point(q, -half, 0.72), point(q, -half, 0.92), point(q, half, 0.92)], paint, [], [0.7]);
    }
  });
}
/** Brown steel fence on the open side of an alley, or the plain handrail of steps. */
export function hillFence(draw: Drawing, line: number[][], handrail: boolean) {
  const paint = handrail ? draw.paint('metal', 0.7) : draw.paint('housepaint', 14.4 / WALLS), cement = draw.paint('concrete', 0.3);
  along(line, 1.5, (point, length) => {
    const strip = (p: number, q: number, h0: number, h1: number, half: number, by: Paint, capped = true) => {
      for (const s of [1, -1]) { const [u, v] = s === 1 ? [p, q] : [q, p]; draw.face([point(u, s * half, h0), point(v, s * half, h0), point(v, s * half, h1), point(u, s * half, h1)], by, [], [0.6]); }
      if (capped) draw.face([point(p, half, h1), point(q, half, h1), point(q, -half, h1), point(p, -half, h1)], by, [], [1]);
    };
    if (handrail) { strip(0, 0.05 / length, -0.3, 0.92, 0.025, paint); strip(0, 1, 0.88, 0.93, 0.025, paint); strip(0, 1, 0.45, 0.49, 0.02, paint); return; }
    strip(0, 1, -1.4, 0.12, 0.1, cement);
    strip(0, 0.07 / length, 0.12, 1.12, 0.035, paint); strip(0, 1, 0.98, 1.06, 0.03, paint); strip(0, 1, 0.24, 0.29, 0.02, paint);
    for (let k = 1; k < 7; k++) strip(k / 7, k / 7 + 0.022 / length, 0.29, 0.98, 0.011, paint, false);
  });
}
/** Painted retaining wall on the upper side of a lane, a strip of grass behind it and a steel railing on top. The pictures are plain shapes: waves, discs, flowers, peaks, stripes and hills. */
export function hillMural(draw: Drawing, line: number[][], high: number, seed: number) {
  const next = random(seed * 7919 + 17), half = 0.14, deep = 1.3, metal = draw.paint('metal', 0.75), cement = draw.paint('concrete', 0.6), grass = draw.paint('lawn', 0.5);
  const paint = (number: number, tone = next()) => draw.paint('housepaint', (number + 0.08 + tone * 0.84) / WALLS), pick = (list: number[]) => list[Math.floor(next() * list.length)];
  const ground = [0, 9, 1, 4, 3, 5, 0, 8], tints = [0, 1, 2, 4, 5, 9, 10, 11, 12, 15];
  along(line, 7, (point, length) => {
    const base = pick(ground), plain = next() < 0.3, three = Array.from({ length: 3 }, () => pick(tints.filter((t) => t !== base))), kind = plain ? 6 : Math.floor(next() * 6), wall = paint(base), at = (u: number, h: number, layer: number) => point(u / length, half + 0.006 * layer, h);
    const shape = (points: [number, number][], by: Paint, layer: number) => draw.face(points.map(([u, h]) => at(Math.max(0, Math.min(length, u)), Math.max(0.05, Math.min(high - 0.05, h)), layer)), by, [], [0.6]);
    const disc = (u: number, h: number, r: number, by: Paint, layer: number) => shape(Array.from({ length: 12 }, (_, k) => [u + Math.cos((k / 6) * Math.PI) * r, h + Math.sin((k / 6) * Math.PI) * r]), by, layer);
    const uv = [[0, 0], [length * UNIT, 0], [length * UNIT, high * UNIT], [0, high * UNIT]];
    draw.face([point(0, half, -0.6), point(1, half, -0.6), point(1, half, high), point(0, half, high)], wall, uv, [0.4, 0.4, 0.75, 0.75]);
    draw.face([point(1, -deep, -0.6), point(0, -deep, -0.6), point(0, -deep, high - 0.1), point(1, -deep, high - 0.1)], cement, uv, [0.5]);
    for (const [u, s] of [[0, 1], [1, -1]]) { const end = [point(u, -deep, -0.6), point(u, half, -0.6), point(u, half, high), point(u, -deep, high - 0.1)]; draw.face(s === 1 ? end : end.reverse(), cement, [], [0.5]); }
    draw.face([point(0, half, high), point(1, half, high), point(1, -half, high), point(0, -half, high)], cement, [], [1]);
    draw.face([point(0, -half, high - 0.05), point(1, -half, high - 0.05), point(1, -deep, high - 0.1), point(0, -deep, high - 0.1)], grass, [], [0.95]);
    if (kind === 0) for (let b = 0; b < 3; b++) {   // waves
      const by = paint(pick(three)), h = high * (0.62 - b * 0.2), phase = next() * 6;
      for (let k = 0; k < 10; k++) { const [u, v] = [(k * length) / 10, ((k + 1) * length) / 10], wave = (x: number) => h + Math.sin(x * 2.2 + phase) * 0.14; shape([[u, 0], [v, 0], [v, wave(v)], [u, wave(u)]], by, b + 1); }
    }
    else if (kind === 1) for (let b = 0; b < 6; b++) disc(0.5 + next() * (length - 1), 0.5 + next() * (high - 1), 0.2 + next() * 0.38, paint(pick(three)), 1 + b * 0.2);
    else if (kind === 2) for (let b = 0; b < 3; b++) {   // flowers
      const u = (length * (b + 0.5)) / 3, h = high * (0.5 + next() * 0.16), r = 0.2 + next() * 0.08, petal = paint(pick([2, 5, 11, 15, 4].filter((t) => t !== base)));
      shape([[u - 0.03, 0.05], [u + 0.03, 0.05], [u + 0.03, h], [u - 0.03, h]], paint(10), 1);
      for (let k = 0; k < 5; k++) disc(u + Math.cos(k * 1.2566) * r, h + Math.sin(k * 1.2566) * r, r * 0.72, petal, 2 + k * 0.1);
      disc(u, h, r * 0.5, paint(5), 3);
    }
    else if (kind === 3) for (let b = 0; b < 3; b++) { const u = (length * (b + 0.5)) / 3, w = length / 4.4; shape([[u - w, 0.05], [u + w, 0.05], [u, high * (0.45 + next() * 0.42)]], paint(pick(three)), 1 + b * 0.2); }
    else if (kind === 4) for (let b = 0; b < 3; b++) shape([[(length * b) / 3, 0.05], [(length * (b + 1)) / 3, 0.05], [(length * (b + 1)) / 3, high * (0.4 + next() * 0.5)], [(length * b) / 3, high * 0.25]], paint(three[b]), 1);
    else if (kind === 5) for (let b = 0; b < 4; b++) disc((length * (b + 0.5)) / 4, 0.1, 0.55 + next() * 0.35, paint(pick(three)), 1 + b * 0.2);
    // Railing.
    for (let k = 0; k < 4; k++) draw.box(...(point(k / 4, 0, high) as [number, number, number]), 0.05, 0.05, 0.95, 0, metal);
    for (const h of [0.35, 0.65, 0.93]) for (const s of [1, -1]) { const [p, q] = s === 1 ? [0, 1] : [1, 0]; draw.face([point(p, s * 0.02, high + h), point(q, s * 0.02, high + h), point(q, s * 0.02, high + h + 0.045), point(p, s * 0.02, high + h + 0.045)], metal, [], [0.8]); }
  });
}
/** Cuts a line into bays; `point` takes the share of the bay, metres to the right and metres up. */
export function along(line: number[][], step: number, bay: (point: Point, length: number) => void) {
  for (let i = 0; i + 1 < line.length; i++) {
    const [a, b] = [line[i], line[i + 1]], whole = Math.hypot(b[0] - a[0], b[1] - a[1]), count = Math.max(1, Math.round(whole / step));
    if (whole < 0.2) continue;
    const e = [(b[1] - a[1]) / whole, (a[0] - b[0]) / whole];
    for (let k = 0; k < count; k++) bay((share, out, up) => { const f = (k + share) / count; return [a[0] + (b[0] - a[0]) * f + e[0] * out, a[1] + (b[1] - a[1]) * f + e[1] * out, a[2] + (b[2] - a[2]) * f + up]; }, whole / count);
  }
}
