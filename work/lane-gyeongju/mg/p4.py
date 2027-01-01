import json
F='../../src/pages/place/tour3d/diorama/'
def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:100]); s=s.replace(a,b)
    open(n,'w').write(s)
ed(F+'hillside.ts',[
("colour = code >> 7, z","colour = (code >> 7) & 31, gallery = code >> 12, z"),
("length < 9 && next() < 0.16)","length < 9 && next() < (gallery ? 0.6 : 0.16))"),
(" * [8, storeys, floor dm, seed, roof | roof colour << 3 | wall colour << 7, corners,"," * [8, storeys, floor dm, seed, roof | roof colour << 3 | wall colour << 7 | many wall pictures << 12, corners,"),
("/** Cuts a line into bays;","""/** Painted retaining wall on the upper side of a lane, a strip of grass behind it and a steel railing on top. The pictures are plain shapes: waves, discs, flowers, peaks, stripes and hills. */
export function hillMural(draw: Drawing, line: number[][], high: number, seed: number) {
  const next = random(seed * 7919 + 17), half = 0.14, deep = 1.3, metal = draw.paint('metal', 0.75), cement = draw.paint('concrete', 0.6), grass = draw.paint('lawn', 0.5);
  const paint = (number: number, tone = next()) => draw.paint('housepaint', (number + 0.08 + tone * 0.84) / WALLS), pick = (list: number[]) => list[Math.floor(next() * list.length)];
  const ground = [0, 9, 1, 4, 3, 5, 0, 8], tints = [0, 1, 2, 4, 5, 9, 10, 11, 12, 15];
  along(line, 5, (point, length) => {
    const base = pick(ground), others = tints.filter((t) => t !== base), kind = Math.floor(next() * 6), wall = paint(base), at = (u: number, h: number, layer: number) => point(u / length, half + 0.006 * layer, h);
    const shape = (points: [number, number][], by: Paint, layer: number) => draw.face(points.map(([u, h]) => at(Math.max(0, Math.min(length, u)), Math.max(0.05, Math.min(high - 0.05, h)), layer)), by, [], [0.6]);
    const disc = (u: number, h: number, r: number, by: Paint, layer: number) => shape(Array.from({ length: 12 }, (_, k) => [u + Math.cos((k / 6) * Math.PI) * r, h + Math.sin((k / 6) * Math.PI) * r]), by, layer);
    const uv = [[0, 0], [length * UNIT, 0], [length * UNIT, high * UNIT], [0, high * UNIT]];
    draw.face([point(0, half, -0.6), point(1, half, -0.6), point(1, half, high), point(0, half, high)], wall, uv, [0.4, 0.4, 0.75, 0.75]);
    draw.face([point(1, -deep, -0.6), point(0, -deep, -0.6), point(0, -deep, high - 0.1), point(1, -deep, high - 0.1)], cement, uv, [0.5]);
    for (const [u, s] of [[0, 1], [1, -1]]) { const end = [point(u, -deep, -0.6), point(u, half, -0.6), point(u, half, high), point(u, -deep, high - 0.1)]; draw.face(s === 1 ? end : end.reverse(), cement, [], [0.5]); }
    draw.face([point(0, half, high), point(1, half, high), point(1, -half, high), point(0, -half, high)], cement, [], [1]);
    draw.face([point(0, -half, high - 0.05), point(1, -half, high - 0.05), point(1, -deep, high - 0.1), point(0, -deep, high - 0.1)], grass, [], [0.95]);
    if (kind === 0) for (let b = 0; b < 3; b++) {   // waves
      const by = paint(pick(others)), h = high * (0.62 - b * 0.2), phase = next() * 6;
      for (let k = 0; k < 10; k++) { const [u, v] = [(k * length) / 10, ((k + 1) * length) / 10], wave = (x: number) => h + Math.sin(x * 2.2 + phase) * 0.14; shape([[u, 0], [v, 0], [v, wave(v)], [u, wave(u)]], by, b + 1); }
    }
    else if (kind === 1) for (let b = 0; b < 11; b++) disc(0.3 + next() * (length - 0.6), 0.35 + next() * (high - 0.7), 0.12 + next() * 0.24, paint(pick(others)), 1 + b * 0.2);
    else if (kind === 2) for (let b = 0; b < 3; b++) {   // flowers
      const u = (length * (b + 0.5)) / 3, h = high * (0.5 + next() * 0.16), r = 0.2 + next() * 0.08, petal = paint(pick([2, 5, 11, 15, 4].filter((t) => t !== base)));
      shape([[u - 0.03, 0.05], [u + 0.03, 0.05], [u + 0.03, h], [u - 0.03, h]], paint(10), 1);
      for (let k = 0; k < 5; k++) disc(u + Math.cos(k * 1.2566) * r, h + Math.sin(k * 1.2566) * r, r * 0.72, petal, 2 + k * 0.1);
      disc(u, h, r * 0.5, paint(5), 3);
    }
    else if (kind === 3) for (let b = 0; b < 6; b++) { const u = (length * (b + 0.5)) / 6, w = length / 8; shape([[u - w, 0.05], [u + w, 0.05], [u, high * (0.45 + next() * 0.42)]], paint(pick(others)), 1 + b * 0.2); }
    else if (kind === 4) for (let b = 0; b < 9; b++) shape([[(length * b) / 9, 0.05], [(length * (b + 1)) / 9, 0.05], [(length * (b + 1)) / 9, high * (0.35 + next() * 0.55)], [(length * b) / 9, high * 0.3]], paint(pick(others)), 1);
    else for (let b = 0; b < 4; b++) disc((length * (b + 0.5)) / 4, 0.1, 0.55 + next() * 0.35, paint(pick(others)), 1 + b * 0.2);
    // Railing.
    for (let k = 0; k < 4; k++) draw.box(...(point(k / 4, 0, high) as [number, number, number]), 0.05, 0.05, 0.95, 0, metal);
    for (const h of [0.35, 0.65, 0.93]) for (const s of [1, -1]) { const [p, q] = s === 1 ? [0, 1] : [1, 0]; draw.face([point(p, s * 0.02, high + h), point(q, s * 0.02, high + h), point(q, s * 0.02, high + h + 0.045), point(p, s * 0.02, high + h + 0.045)], metal, [], [0.8]); }
  });
}
/** Cuts a line into bays;"""),
])
ed(F+'drawn.ts',[
("import { hillFence, hillHouse, hillParapet, hillSteps }","import { hillFence, hillHouse, hillMural, hillParapet, hillSteps }"),
("PARAPET = 8, FENCE = 9;","PARAPET = 8, FENCE = 9, MURAL = 10;"),
("    if (style === FENCE)","    if (style === MURAL) { hillMural(drawing, read, high / 10, crest); continue; }\n    if (style === FENCE)"),
])
ed('village.py',[
("flat=.36,as_=None):","flat=.36,as_=None,gallery=False):"),
("|pick(walls)<<7; d=","|pick(walls)<<7|int(gallery)<<12; d="),
("near,kind,mark=0,fall=.16,gap=1.3,least=2):","near,kind,mark=0,fall=.16,gap=1.3,least=2,up=False,wide=0.):"),
("    \"\"\"fence or parapet on the side of a lane where the ground falls away.","    \"\"\"fence or parapet on the side of a lane where the ground falls away, or with `up` a wall where it rises."),
("p=c+f*off*s\n","p=c+f*off*(-s if up else s)\n"),
("rows3(rows,p[w],z[w],kind,mark); n+=1","w_=w if not up or s>0 else w[::-1]; rows3(rows,p[w_],z[w_],kind,mark+n if up else mark,wide); n+=1"),
])
s=open('place.py').read()
for a,b in [
("    if sp.get('hillside'):\n","    if sp.get('hillside'):\n        [p.update(kind='service') for p in d['paths'] if p['kind']=='living_street']   # the lane that goes round the hill, not the outline of a square\n"),
("('walls','sheets','flat') if k in hill},as_=","('walls','sheets','flat','gallery') if k in hill},as_="),
("[(land.block(occ,city,rel,x['b'],x['q'],painted(x['q'].mean(0))),allr.append(x['q'])) for x in fresh];","[(hill and lot(x) or land.block(occ,city,rel,x['b'],x['q'],painted(x['q'].mean(0))),allr.append(x['q'])) for x in fresh];"),
]:
    assert s.count(a)==1,a[:80]; s=s.replace(a,b)
open('place.py','w').write(s)
