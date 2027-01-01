import sys,re; F=sys.argv[1]+'/portal-fe/src/pages/place/tour3d/diorama/'; D=sys.argv[1]+'/portal-fe/scripts/diorama/'
def ed(n,R,base=F):
    s=open(base+n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:100]); s=s.replace(a,b)
    open(base+n,'w').write(s)
ed('hillside.ts',[
("""  const flat = roof <= RAILED, low = roof === RAILED ? 0.14 : 0.35 + shade * 0.4;

  ring.forEach((a, i) => {""","""  const flat = roof <= RAILED, low = roof === RAILED ? 0.14 : 0.35 + shade * 0.4, plain = row[0] === PLAIN;
  // The upper storey of some houses steps back behind a terrace.
  const terrace = flat && !plain && n === 4 && storeys > 1 && next() < 0.45 ? setBack(ring, sides, storeys) : null;
  shell(ring, 0, terrace ? storeys - 1 : storeys, terrace ? 0.14 : low, terrace ? true : roof === RAILED);
  if (terrace) shell(terrace, storeys - 1, storeys, low, false);

  function shell(ring: number[][], from: number, storeys: number, low: number, railed: boolean) {
  const z = floor / 10 + from * STOREY, top = floor / 10 + storeys * STOREY + 0.12;
  ring.forEach((a, i) => {"""),
("    if (under < z) panel(","    if (!from && under < z) panel("),
("    for (let s = 0; s < storeys; s++) {\n      const h = z + s * STOREY,","    for (let s = from; s < storeys; s++) {\n      const h = floor / 10 + s * STOREY,"),
("      let from = 0;\n","      let edge = 0;\n"),
("small = !isDoor && next() < 0.2,","small = !isDoor && next() < 0.24,"),
("panel(from, u0, h, up, wall);","panel(edge, u0, h, up, wall);"),("panel(u0, u1, h1, up, wall); from = u1;","panel(u0, u1, h1, up, wall); edge = u1;"),
("        const r = 0.09;   // the opening is set into the wall\n","        if (plain) { panel(u0, u1, h0, h1, isDoor ? painted(9, next()) : glass, 0, [0.5]); if (!isDoor) panel(c - 0.04, c + 0.04, h0, h1, leaf, 0.02); continue; }\n        const r = 0.09;   // the opening is set into the wall\n"),
("          ledge(u0 - 0.06, u1 + 0.06, h0 - 0.07, h0, 0.07, cement);\n","          ledge(u0 - 0.06, u1 + 0.06, h0 - 0.07, h0, 0.07, cement);\n          if (barred && !small) for (let b = 1; b < 7; b++) { const x = u0 + ((u1 - u0) * b) / 7; panel(x - 0.012, x + 0.012, h0, h1, leaf, 0.03); }\n"),
("      panel(from, length, h, up, wall);\n      if (s && length","      panel(edge, length, h, up, wall);\n      if (!plain && s && length"),
("const kind = sides[i] & 3, first = sides[i] >> 2;","const kind = sides[i] & 3, first = sides[i] >> 2, barred = next() < 0.2;"),
("      if (!places) { panel(0, length, h, up, wall); continue; }\n","      if (!places) { panel(0, length, h, up, wall); continue; }\n      if (!plain && kind === 1 && s === first && length > 3.4 && next() < 0.16) { panel(0, length, h, up, wall); picture(length, h, panel, at); continue; }\n"),
("    if (kind && next() < 0.45) {","    if (!plain && kind && next() < 0.45) {"),
("    const k = 0.13;\n","    const k = 0.13;\n    if (!plain && kind) ledge(0, length, top - 0.2, top - 0.04, 0.2, wall);   // the slab of the roof stands out over the wall\n"),
("    if (roof === RAILED) {\n      const posts","    if (railed && !plain) {\n      const posts"),
("    }\n  });\n\n  // Axes of the roof","    }\n  });\n    if (flat) draw.top(ring, top, floorPaint, 0.84);\n  }\n  /** Plain fields of colour on a wall without windows: bands, discs or a row of peaks. */\n  function picture(length: number, h: number, panel: (u0: number, u1: number, h0: number, h1: number, paint: Paint, out?: number, sky?: number[]) => void, at: (u: number, h: number, out?: number) => P3) {\n    const tints = [0, 2, 5, 11, 9, 10, 12, 4], kind = Math.floor(next() * 3), tone = () => painted(tints[Math.floor(next() * tints.length)], next());\n    if (kind === 0) for (let b = 0; b < 4; b++) panel(0.25, length - 0.25, h + 0.35 + b * 0.42, h + 0.77 + b * 0.42, tone(), 0.012);\n    else if (kind === 1) for (let b = 0; b < Math.floor(length * 1.6); b++) {\n      const r = 0.16 + next() * 0.24, u = r + 0.2 + next() * (length - 2 * r - 0.4), v = h + 0.7 + next() * 1.3, paint = tone();\n      draw.face(Array.from({ length: 10 }, (_, k) => at(u + Math.cos((k / 5) * Math.PI) * r, v + Math.sin((k / 5) * Math.PI) * r, 0.012 + b * 0.002)), paint, [], [0.6]);\n    } else for (let b = 0, count = Math.floor(length / 0.9); b < count; b++) {\n      const w = (length - 0.4) / count, u = 0.2 + b * w; draw.face([at(u, h + 0.2, 0.012), at(u + w, h + 0.2, 0.012), at(u + w / 2, h + 0.8 + next() * 1.1, 0.012)], tone(), [], [0.6]);\n    }\n  }\n\n  // Axes of the roof"),
("  if (flat) {\n    draw.top(ring, top, sheeted(sheetNumber < 5 ? GREEN_FLOOR : GREY_FLOOR), 0.84);\n    const cu","  if (flat) {\n    if (terrace) return;\n    const cu"),
("    if (storeys > 1 && room > 42 && next() < 0.6) {","    if (!plain && storeys > 1 && room > 42 && next() < 0.6) {"),
("leaf = draw.paint(next() < 0.72 ? 'white' : 'blackmetal', next());","leaf = draw.paint(next() < 0.66 ? 'white' : 'blackmetal', next()), floorPaint = sheeted(sheetNumber < 5 ? GREEN_FLOOR : GREY_FLOOR);"),
("const STOREY = 2.65, UNIT = 256;","/** Houses away from the middle: openings lie flat on the wall. */\nconst PLAIN = 9;\nconst STOREY = 2.65, UNIT = 256;"),
("/** Round plastic water tank on a steel stand. */","""/** Ring of the top storey, moved back from the side with the door; the lot has to be deep enough. */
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
/** Round plastic water tank on a steel stand. */"""),
])
s=open(F+'hillside.ts').read()
s+='''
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
/** Brown steel fence on the open side of an alley. */
export function hillFence(draw: Drawing, line: number[][]) {
  const paint = draw.paint('housepaint', 14.4 / WALLS), cement = draw.paint('concrete', 0.3);
  along(line, 1.5, (point, length) => {
    const strip = (p: number, q: number, h0: number, h1: number, half: number, by: Paint) => {
      for (const s of [1, -1]) { const [u, v] = s === 1 ? [p, q] : [q, p]; draw.face([point(u, s * half, h0), point(v, s * half, h0), point(v, s * half, h1), point(u, s * half, h1)], by, [], [0.6]); }
      draw.face([point(p, half, h1), point(q, half, h1), point(q, -half, h1), point(p, -half, h1)], by, [], [1]);
    };
    strip(0, 1, -1.4, 0.12, 0.1, cement);
    strip(0, 0.07 / length, 0.12, 1.12, 0.035, paint); strip(0, 1, 0.98, 1.06, 0.03, paint); strip(0, 1, 0.24, 0.29, 0.02, paint);
    for (let k = 1; k < 8; k++) strip(k / 8, k / 8 + 0.022 / length, 0.29, 0.98, 0.011, paint);
  });
}
/** Cuts a line into bays; `point` takes the share of the bay, metres to the right and metres up. */
function along(line: number[][], step: number, bay: (point: Point, length: number) => void) {
  for (let i = 0; i + 1 < line.length; i++) {
    const [a, b] = [line[i], line[i + 1]], whole = Math.hypot(b[0] - a[0], b[1] - a[1]), count = Math.max(1, Math.round(whole / step));
    if (whole < 0.2) continue;
    const e = [(b[1] - a[1]) / whole, (a[0] - b[0]) / whole];
    for (let k = 0; k < count; k++) bay((share, out, up) => { const f = (k + share) / count; return [a[0] + (b[0] - a[0]) * f + e[0] * out, a[1] + (b[1] - a[1]) * f + e[1] * out, a[2] + (b[2] - a[2]) * f + up]; }, whole / count);
  }
}
'''
open(F+'hillside.ts','w').write(s)
ed('drawn.ts',[
("import { hillHouse, hillSteps } from './hillside';","import { hillFence, hillHouse, hillParapet, hillSteps } from './hillside';"),
("STRAW = 6, ALLEY = 7;","STRAW = 6, ALLEY = 7, PARAPET = 8, FENCE = 9;"),
("    if (style === ALLEY) { hillSteps(drawing, read, high / 10, crest); continue; }\n","    if (style === ALLEY) { hillSteps(drawing, read, high / 10, crest); continue; }\n    if (style === PARAPET) { hillParapet(drawing, read, crest); continue; }\n    if (style === FENCE) { hillFence(drawing, read); continue; }\n"),
])
ed('container.ts',[("  sea?: boolean;\n","  sea?: boolean;\n  /** The open ground between the houses is concrete, as in a village of steps and alleys. */\n  town?: boolean;\n")])
ed('scene.ts',[("  surface.uniforms.uSea.value = header.sea ? 1 : 0;\n","  surface.uniforms.uSea.value = header.sea ? 1 : 0;\n  surface.uniforms.uTown.value = header.town ? 1 : 0;\n")])
HP=['150,190,212','152,204,184','230,186,182','232,222,198','228,228,224','222,184,82','178,172,202','224,190,164','90,168,176','62,116,176','92,168,120','212,104,140','190,134,62','164,166,168','98,68,54','130,54,46']
SR=['76,136,188','54,54,58','72,142,126','104,95,88','204,104,58','114,164,198','104,68,54','196,196,190','66,120,90','140,138,132','96,172,132','40,96,160','84,86,92','172,60,50','214,176,70','90,110,120']
v=lambda T:','.join('vec3(%s)'%','.join(x+'.' for x in t.split(',')) for t in T)
s=open(F+'surface.glsl.ts').read()
s=re.sub(r'const vec3 HOUSE\[16\]=vec3\[16\]\(.*\);\n',lambda m:'const vec3 HOUSE[16]=vec3[16](%s);\n'%v(HP),s); s=re.sub(r'const vec3 SHEET\[16\]=vec3\[16\]\(.*\);\n',lambda m:'const vec3 SHEET[16]=vec3[16](%s);\n'%v(SR),s)
for a,b in [("uCut,uMirL; uniform mat4","uCut,uMirL,uTown; uniform mat4"),
 ("  float gr=smoothstep(-px,px,da.g+j*1.4); vec3 gc=sward(","  if(uTown>.5){ vec3 k=mix(L(vec3(124.,122.,118.)),L(vec3(150.,147.,141.)),n1.z)*(.80+.34*mix(n2.z,.5,R01(px,.03,.3))); k=mix(k,L(vec3(92.,90.,86.)),R01(n0.y,.52,.80)*.6); c=mix(c,k,max(smoothstep(-px,px,db.r),1.-smoothstep(-px,px,db.g))); }\n  float gr=smoothstep(-px,px,da.g+j*1.4); vec3 gc=sward("),
 ("R01(n1.x,.60,.88)*.35); c*=.90+.20*n2.z; gH=n2.y*.003;","R01(n1.x,.62,.90)*.16); c*=.90+.20*n2.z; gH=n2.y*.003;"),
 ("R01(n1.x,.62,.86)*.45); c=mix(c,c*.7,R01(n0.y,.5,.8)*.35);","R01(n1.x,.70,.92)*.32); c=mix(c,c*.72,R01(n0.y,.5,.8)*.3);")]:
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
open(F+'surface.glsl.ts','w').write(s)
