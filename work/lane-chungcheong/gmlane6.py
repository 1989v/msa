import os
R=os.environ['LANE_ROOT']+'/portal-fe/'
def ed(f,*P):
    t=open(R+f).read()
    for a,b in P: assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
    open(R+f,'w').write(t)
ed('src/pages/place/tour3d/diorama/surface.glsl.ts',("return c*mix(.34,1.,smoothstep(.0,.9,z)); }\n  if(k<76.5)","return c*(k>75.1?.46:1.)*mix(.34,1.,smoothstep(.0,.9,z)); }\n  if(k<76.5)"),("k<75.5?.30:","k<75.1?.30:k<75.5?.14:"),("mix(.52,1.36,R01(a.x*.6+b.y*.4,.38,.62))","mix(.62,1.24,R01(a.x*.6+b.y*.4,.30,.70))"))
ed('src/pages/place/tour3d/diorama/palette.ts',("lanestock: 24, ","lanestock: 24, lanecrate: 24, "),("lanestock: 74.3, ","lanestock: 74.3, lanecrate: 75.2, "),("lanestock: [200, 190, 170], ","lanestock: [200, 190, 170], lanecrate: [176, 140, 98], "))
ed('scripts/diorama/parts.py',("'lanestock','muteyellow'","'lanestock','lanecrate','muteyellow'"))
ed('scripts/diorama/pack.py',("'lanejeon','lanestock'}","'lanejeon','lanestock','lanecrate'}"))
ed('scripts/diorama/gwangjang.py',("'lanecard' if j else 'lanestock')","'lanecrate' if j else 'lanestock')"),("sack(m,u,0,0,w*.48,.11,.19,'mutewhite',k,8)","sack(m,u,0,0,w*.48,.11,.19,'lanestock',k,8)"))
