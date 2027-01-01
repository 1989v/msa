import re
p='lotteworld.py'; t=open(p).read()
def r(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:90]; t=t.replace(a,b) if n==0 else t.replace(a,b,n)
# slot windows: two dark strips either side of a broad red mullion
a=t.index("    z0,z1=13.4,35.2; bump(g,W,x-1.55"); b=t.index("    for s in(-1,1): q=np.array([(x+s*2.8,38.65)",a)
t=t[:a]+"""    z0,z1=13.4,35.2; bump(g,W,x-1.5,x+1.5,z0,z1,.30,RED); [quad(g,W,(x+e*.72-.33,-.33,z0+.4),(x+e*.72+.33,-.33,z0+.4),(x+e*.72+.33,-.33,z1-.4),(x+e*.72-.33,-.33,z1-.4),'parksoffit') for e in(-1,1)]
    if not lite: [quad(g,W,(x-1.1,-.36,z-.05),(x+1.1,-.36,z-.05),(x+1.1,-.36,z+.05),(x-1.1,-.36,z+.05),RED) for z in np.arange(z0+1.4,z1-.6,1.02)]
"""+t[b:]
a=t.index("    for i in range(0,len(south)-2,2):"); b=t.index("    L=LineString(ARC); s=np.r_[0",a)
t=t[:a]+"""    for i in range(0,len(south)-2,2):       # low down the next fold runs on across the recess, its edge cut at a slant
        W,l=face(south[i+2],south[i+3]); u_,h_=9.6,10.6; poly(g,W,[(-u_,12.9),(0,12.9),(0,12.9+h_)],0.,WHITE); g.add(np.array([(0,0,12.9+h_),(-u_,0,12.9),(-u_,4.2,12.9),(0,4.2,12.9+h_)])@W[:3,:3].T+W[:3,3],[[0,1,2,3],[3,2,1,0]],None,I[WHITE],.5)
"""+t[b:]
r("[[(x/1.083,a/1.3) for a in av] for x in X]","[[((x-LEN/2)/1.083,a/1.3) for a in av] for x in X]")
r("flat(g,q[:-1],32.9,PANE); ","k_=12 if lite else 24; g.add(np.r_[[(*c,33.9)],np.c_[q[:-1],np.full(24,32.9)]],[[0,1+i,1+(i+1)%24] for i in range(24)],[[(0,0),(np.cos(E_[i])*14,np.sin(E_[i])*5),(np.cos(E_[i+1])*14,np.sin(E_[i+1])*5)] for i in range(24)],I[PANE],.5,True); ".replace("k_=12 if lite else 24; ",""))
r("[(1.5,HT+.4),(1.75,HT+2.5),(1.8,HT+5.2),(1.45,HT+7.),(.8,HT+7.8),(.0,HT+8.)]","[(1.5,HT+.4),(1.8,HT+2.),(1.85,HT+5.6),(1.7,HT+6.5),(1.2,HT+7.),(.0,HT+7.1)]")
r("(1.05,-.10,123.8),(-1.05,-.10,123.8),'parkdark')","(1.05,-.10,123.8),(-1.05,-.10,123.8),'parksoffit')")
r("P=mass(STORE,72.6,roof='stonepanel',rim=3.6)","P=mass(STORE,72.6,roof='taupetimber',rim=3.6)")
r("hgt=7.8*np.sqrt(max(.10,1-(2*u-1)**2*.80))","hgt=7.8*np.sqrt(max(.0,1-((u-.42)/.585)**2))")
r("band(D,9.4,zu,zu-1.4,CL,'pavesand')","band(D,9.4,zu,zu-1.4,CL,'beigepaver')"); r("6.5,'pavesand'); flat(","6.5,'beigepaver'); flat(")
# theatre: a shadow line beside every moulding
a=t.index("def _theatre(lite):"); b=t.index("# ---------------------------------------------------------------- bridge to the island"); s=t[a:b]
s=s.replace("def _theatre(lite):\n    S=H.Scene(); g=S.g('theatre'); D='parkdark'\n","""def _theatre(lite):
    S=H.Scene(); g=S.g('theatre'); D='parkdark'
    def raised(g,W,x0,x1,z0,z1,p,mat,y=0.,cap=True):
        bump(g,W,x0,x1,z0,z1,p,mat,y,cap)
        if mat==STONE and not lite and p>=.1: e=.05+p*.16; quad(g,W,(x0-e,y-.012,z0-e*1.5),(x1+e,y-.012,z0-e*1.5),(x1+e,y-.012,z1),(x0-e,y-.012,z1),'stonepanel')
""")
h,body=s.split("    def mass(",1); body=body.replace("bump(","raised("); s=h+"    def mass("+body; t=t[:a]+s+t[b:]
open(p,'w').write(t)
p=__import__('os').environ['S']+'/lo/mats2.py'; m=open(p).read(); m=m.replace("(188,164,134)","(174,154,136)").replace("arenagreen=(24,80.15,(44,116,80))","arenagreen=(24,80.15,(62,104,80))").replace("(58,72,78)","(34,44,50)"); open(p,'w').write(m)
p=__import__('os').environ['S']+'/lo/storybook.glsl'; m=open(p).read(); m=m.replace("h=max(vec2(.045),aa*.55)","h=max(vec2(.032),aa*.55)").replace("*(.045/h),vec2(.09),far)","*(.032/h),vec2(.064),far)").replace("L(vec3(166.,172.,170.)),ln*.80); gMirror=.15*(1.-ln)","L(vec3(128.,136.,136.)),ln*.80); gMirror=.10*(1.-ln)"); open(p,'w').write(m)
p=__import__('os').environ['S']+'/lo/lw.py'; m=open(p).read()
m=m.replace("190,5.6,.0,(.85,1.15))","190,5.6,.0,(1.15,1.5))").replace("# rows along the road between the hall and the lake","# rows along the road between the hall and the lake\nn5+=grow(jam.buffer(19.).difference(jam.buffer(11.5)).difference(unary_union([own.buffer(1.5),LAKE.buffer(40)])).intersection(shapely.box(-90,-140,175,-60)),70,6.,.0,(1.35,1.75))")
m=m.replace("grow(park.difference(unary_union([LAKE.buffer(8),paths,houses,brid])),950,4.6","grow(park.difference(unary_union([LAKE.buffer(8),paths,houses,brid])),1250,4.")
m=m.replace("),16,4.2,.5,(.7,1.),None)","),34,4.,.5,(.8,1.3),None)")
open(p,'w').write(m)
