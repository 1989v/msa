import sys; F=sys.argv[1]+'/portal-fe/src/pages/place/tour3d/diorama/'
def ed(n,R):
    s=open(F+n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(F+n,'w').write(s)
ed('hillside.ts',[
("[[p0 * UNIT, 0], [p1 * UNIT, 0], [p1 * UNIT, run], [p0 * UNIT, run]].map(([x, y]) => [((x % 16384) + 16384) % 16384 > 0 ? x - u0 * UNIT : x, y])","[[p0, 0], [p1, 0], [p1, run], [p0, run]].map(([p, y]) => [(p - u0) * UNIT, y])"),
("""    for (const s of [1, -1]) draw.face([place(u0 - g, ridge, high + 0.05), place(u0 - g, ridge - s * 0.17, high - 0.02), place(u1 + g, ridge - s * 0.17, high - 0.02), place(u1 + g, ridge, high + 0.05)].sort(() => 0)[s === 1 ? 'slice' : 'reverse'](), dark, [], [1]);
""","""    for (const s of [1, -1]) {
      const cap = [place(u0 - g, ridge - s * 0.17, high - 0.02), place(u1 + g, ridge - s * 0.17, high - 0.02), place(u1 + g, ridge, high + 0.05), place(u0 - g, ridge, high + 0.05)];
      draw.face(s === 1 ? cap : cap.reverse(), dark, [], [1]);
    }
"""),
("        draw.face([at(u0, h1), at(u1, h1), at(u1, h1, -r), at(u0, h1, -r)].reverse(), wall, [], [0.25]);\n","        draw.face([at(u0, h1), at(u1, h1), at(u1, h1, -r), at(u0, h1, -r)].reverse(), wall, [], [0.25]);\n        draw.face([at(u0, h0), at(u1, h0), at(u1, h0, -r), at(u0, h0, -r)], cement, [], [0.6]);\n"),
])
ed('drawn.ts',[
("import * as THREE from 'three';\n","import * as THREE from 'three';\nimport { hillHouse, hillSteps } from './hillside';\n"),
("interface Paint {","export interface Paint {"),("type P3 =","export type P3 ="),("class Drawing {","export class Drawing {"),
("/** Ordinary buildings from [facade, height, base, random, green roof, corners, x0, y0, dx, dy, ...] in decimetres. */","/** Ordinary buildings from [facade, height, base, random, green roof, corners, x0, y0, dx, dy, ...] in decimetres. A record that starts with 8 is a house of hillside.ts. */"),
("    at += 6 + n * 2;\n","    if (facade === HILL_HOUSE) { hillHouse(drawing, rows.subarray(at, at + 6 + n * 4)); at += 6 + n * 4; continue; }\n    at += 6 + n * 2;\n"),
("const FACADE = [","const HILL_HOUSE = 8;\nconst FACADE = ["),
("const HERITAGE = 0, FORTRESS = 1, RETAINING = 3, EARTH = 4, FIELD = 5, STRAW = 6;","const HERITAGE = 0, FORTRESS = 1, RETAINING = 3, EARTH = 4, FIELD = 5, STRAW = 6, ALLEY = 7;"),
("    at += 5 + count * 3;\n","    at += 5 + count * 3;\n    if (style === ALLEY) { hillSteps(drawing, read, high / 10, crest); continue; }\n"),
])
ed('palette.ts',[
("  timber: 24" if False else "  lawn: 31,","  housepaint: 38, sheetroof: 39, lawn: 31,"),
("  timber: [86, 70, 57],","  housepaint: [214, 206, 190], sheetroof: [62, 128, 196], timber: [86, 70, 57],"),
])
HP=['146,198,224','146,212,194','238,178,178','240,228,194','234,234,228','238,222,128','188,178,214','240,196,158','74,180,186','58,122,196','84,184,128','222,104,146','222,146,68','180,178,170','120,76,58','150,52,46']
SR=['48,122,196','62,62,66','64,164,146','122,114,104','222,112,52','112,172,212','146,84,62','196,196,190','58,140,100','150,148,142','96,172,132','40,96,160','84,86,92','172,60,50','214,176,70','90,110,120']
v=lambda T:','.join('vec3(%s)'%','.join(x+'.' for x in t.split(',')) for t in T)
ed('surface.glsl.ts',[
("  gRough=.45; return c; }`;","""  if(kd==38){ int i=int(r*16.); float s=fract(r*16.); c=L(HOUSE[i])*mix(.84,1.10,s); c=mix(c,c*vec3(.70,.67,.62),R01(st.y,.50,.82)*.55*(1.-aN.z)); c=mix(c,L(vec3(150.,144.,134.)),R01(n1.x,.60,.88)*.35); c*=.90+.20*n2.z; gH=n2.y*.003; gHs=1.; gRough=.86; return c*.80; }
  if(kd==39){ int i=int(r*16.); float s=fract(r*16.), u=vQ.x/.22, e=abs(fract(u)-.5)*2., f=(1.-R01(fwidth(u),.25,.9))*step(.001,abs(vQ.x)+abs(vQ.y)); c=L(SHEET[i])*mix(.82,1.12,s); c*=mix(1.,mix(.72,1.10,smoothstep(.25,.55,e)),f); c=mix(c,L(vec3(120.,104.,90.)),R01(n1.x,.62,.86)*.45); c=mix(c,c*.7,R01(n0.y,.5,.8)*.35); gH=smoothstep(.25,.55,e)*.022*f; gHs=1.; gRough=.55; return c*.80*(.88+.24*n2.z); }
  gRough=.45; return c; }`;"""),
("vec3 gN=vec3(0.,0.,1.);\n","vec3 gN=vec3(0.,0.,1.);\nconst vec3 HOUSE[16]=vec3[16](%s);\nconst vec3 SHEET[16]=vec3[16](%s);\n"%(v(HP),v(SR))),
])
D=sys.argv[1]+'/portal-fe/scripts/diorama/parts.py'; s=open(D).read(); a="MATS+=['timber','stucco','oldbark','frond','fern','duff','paint','door','aggregate','slate','maroon']"; assert s.count(a)==1; open(D,'w').write(s.replace(a,a+"\nMATS+=['housepaint','sheetroof']"))
