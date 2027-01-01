import os
p=os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/src/pages/place/tour3d/diorama/drawn.ts'); s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
one("/** Wall of rough stones: battered faces,",'''/** Wall of loose lava stones: every stone of the last course has its own height, width and tilt, so the skyline is broken. */
function looseWall(drawing: Drawing, line: number[][], point: (i: number, out: number, up: number) => P3, h: number, half: number) {
  const stone = drawing.paint('lavastone', 0.5), foot = half + 0.12, cap = (i: number) => h - 0.2 + 0.42 * noise(line[i], 1) ** 1.4;
  let run = 0;
  for (let i = 0; i + 1 < line.length; i++) {
    const length = Math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]), u0 = (run % 60) * 460, u1 = u0 + length * 460, top = cap(i), tilt = (noise(line[i], 5) - 0.5) * 0.16, out = [1, -1].map((s) => half * (0.62 + 0.42 * noise(line[i], s + 3)));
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
/** Wall of rough stones: battered faces,''')
one("half: number, straw: boolean, lava: boolean) {","half: number, straw: boolean) {")
one("drawing.paint(lava ? 'lavastone' : 'fieldstone', 0.5), thatch","drawing.paint('fieldstone', 0.5), thatch")
one("const line = rough ? finer(read, 0.9) : read","const line = rough ? finer(read, style === LAVA ? 0.52 : 0.9) : read")
open(p,'w').write(s)
