import os
R=os.environ['LANE_ROOT']+'/portal-fe/'
p=R+'src/pages/place/tour3d/diorama/surface.glsl.ts'; t=open(p).read()
def s(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a[:80]); t=t.replace(a,b)
def line(head,new):
    global t; L=t.split('\n'); i=[k for k,l in enumerate(L) if l.startswith(head)]; assert len(i)==1,(head,i); L[i[0]:i[0]+1]=new.strip('\n').split('\n'); t='\n'.join(L)
line('    if(N.z>.5){ vec2 p=vP.xy+m.xy','''
    if(N.z>.5){ vec2 p=vP.xy+m.xy/max(m.z,.25)*1.02; float n=1.-R01(px,.002,.010), w=texture(uNz,p*.19).x*.75+texture(uNz,p*.47+.3).y*.25, b=texture(uNz,vec2(q.x*.8,q.y*37.)).x, s=texture(uNz,vP.xy*.37+.2).y; c*=(.80+.12*s)*mix(1.,mix(.93,1.07,R01(b,.3,.7)),n); c*=1.+vec3(1.02,.94,.80)*smoothstep(.49,.70,w)*.70; c*=1.-.40*smoothstep(.56,.32,w); return c*low; }   // brushed top: soft pools of the bulbs above it
''')
line('    float n=1.-R01(px,.003,.02), b=texture(uNz,vec2(q.x*9.7','''
    float n=1.-R01(px,.002,.010), b=texture(uNz,vec2(q.x*41.,q.y*.9)+r).x, g=texture(uNz,vec2(q.x*.34+m.x*.22+r,q.y*.05+.3)).y, d=texture(uNz,vec2(q.x*.9+r,q.y*.7)+.4).z, e=abs(fract(q.x/.60+.5)-.5)*.60; c*=mix(1.,mix(.95,1.05,R01(b,.3,.7)),n)*mix(.62,1.34,smoothstep(.34,.66,g))*mix(.92,1.06,d); c*=1.-.60*(1.-smoothstep(.0015,.004+px,e)); c*=1.+.35*(1.-smoothstep(.002,.004+px,abs(e-.008))); return c*low; }   // front sheets: soft upright bands of what stands across the lane, a seam each .6 m
''')
s("  if(k>77.5){ vec2 p=(vP.xy+vP.z*vec2(.73,.41));","  if(k>77.5){ vec2 p=vP.xy+floor(vP.z*33.)*vec2(.37,.53);")
s("p*1.9+r).y*.55+texture(uNz,p*5.3+.3).x*.45, s=","p*3.1+r).y*.5+texture(uNz,p*8.3+.3).x*.5, s=")
s("c=mix(c,L(vec3(128.,70.,28.)),R01(w,.47,.66)*mix(.45,.80,f));","c=mix(c,L(vec3(136.,84.,40.)),R01(w,.47,.64)*mix(.45,.72,f));")
s("c*=N.z<.4?.80:1.; return c*(.90+.2*n2.x); }","c*=mix(.34,1.,smoothstep(-.55,.45,N.z)); return c*(.90+.2*n2.x); }")
s("vec2 p=q*7.3+v.xy*.3;","vec2 p=q*15.+v.xy*.3;")
s("else c*=.9;\n    c*=(.80+.36*n2.x);","else c*=.9;\n    c*=(k>74.2?.50:1.)*(.80+.36*n2.x);")
s("k<74.5?.26:","k<74.2?.28:k<74.5?.13:"); s("k<76.5?.42:k<77.5","k<76.5?.24:k<77.5"); open(p,'w').write(t)
p=R+'src/pages/place/tour3d/diorama/palette.ts'; t=open(p).read()
s("lanejeon: 24, ","lanejeon: 24, lanestock: 24, "); s("lanejeon: 78, ","lanejeon: 78, lanestock: 74.3, "); s("lanejeon: [212, 158, 72], ","lanejeon: [206, 160, 84], lanestock: [200, 190, 170], "); s("lanesteel: [158, 148, 132]","lanesteel: [152, 149, 142]"); open(p,'w').write(t)
p=R+'scripts/diorama/parts.py'; t=open(p).read(); s("'lanejeon','muteyellow'","'lanejeon','lanestock','muteyellow'"); open(p,'w').write(t)
p=R+'scripts/diorama/pack.py'; t=open(p).read(); s("'lanewood','lanejeon'}","'lanewood','lanejeon','lanestock'}"); open(p,'w').write(t)
p=R+'scripts/diorama/gwangjang.py'; t=open(p).read()
s("grid(m,P-[0,0,.012],I['lanetarp']","grid(m,P-[0,0,.035],I['lanetarp']")
a=t.index("    elif n[:3]=='sp_':"); b=t.index("    elif n=='w_packs':"); g=t[a:b]; assert "'lanepack'" in g
g=g.replace("'lanepack'","'lanestock'").replace("        x=-.5\n","""        x=-.5; w=0.
        if int(n[3:])>3:   # cartons, tubs and tied bags in place of packets
            while x<.44: j=int(k.integers(4)); w=min((.30,.24,.20,.26)[j],.5-x); u=x+w/2; h=k.uniform(.16,.24); carton(m,u,0,0,w*.97,.22,h,float(k.random()),'lanecard' if j else 'lanestock') if j<2 else basin(m,u,0,0,w*.46,.13,('packblue','packgreen')[j%2],9) if j==2 else sack(m,u,0,0,w*.48,.11,.19,'mutewhite',k,8); x+=w+.01
            return m
""")
t=t[:a]+g+t[b:]
s("K.put(f'sp_{int(k.integers(4))}'","K.put(f'sp_{int(k.integers(7))}'")
s("p=(.24,.22,.22,.10,.08,.14)","p=(.30,.22,.22,.07,.05,.14)"); s("p=(.26,.24,.20,.12,.10,.08)","p=(.32,.24,.20,.08,.06,.10)")
open(p,'w').write(t)
