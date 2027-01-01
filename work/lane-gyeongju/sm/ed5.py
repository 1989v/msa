s=open('seomun.py').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
sub("""    def wheel(x,w,R=.33):
        for s in(-1,1): W=T((x,s*w,R),rx=np.pi/2 if s<0 else -np.pi/2); t=M(); n=14 if fine else 8; lathe(t,[(R*1.16,-.01),(0,-.01)],n,I['blackmetal'],cap=False); lathe(t,[(R*.98,-.02),(R,.02),(R*.94,.045),(R*.70,.05)],n,I['jetgrey'],cap=False); lathe(t,[(R*.70,.05),(R*.62,.03),(R*.22,.055),(0,.055)],n if not fine else 10,I['zincsteel'],smooth=False,cap=False); m.merge(t,W)
""","""    def wheel(x,w,R=.33,arch=True):
        for s in(-1,1):
            W=T((x,s*w,R),rx=np.pi/2 if s<0 else -np.pi/2); t=M(); n=12 if fine else 8
            if arch: lathe(t,[(R*1.15,-.005),(R*.8,-.005)],n,I['blackmetal'],cap=False)
            lathe(t,[(R,-.12),(R,.03),(R*.70,.05)],n,I['jetgrey'],cap=False); lathe(t,[(R*.70,.05),(R*.24,.02),(0,.03)],n,I['zincsteel'],smooth=False,cap=False); m.merge(t,W)
""")
sub("grid(m,G,c,smooth=True,rnd=r,flip=True)\n        for R,f in((ring[0],1),(ring[-1],-1))","grid(m,G,c,smooth=True,rnd=r)\n        for R,f in((ring[0],1),(ring[-1],-1))")
sub("[gl([(1.12,s*.852,1.24),(2.18,s*.852,1.24),(2.02,s*.80,1.80),(1.12,s*.80,1.80)]) for s in(-1,1)]","[gl([(1.16,s*.846,1.22),(2.16,s*.846,1.22),(1.98,s*.846,1.78),(1.16,s*.846,1.78)]) for s in(-1,1)]")
sub("wheel(1.72,.70,.34); wheel(-1.35,.70,.34)","wheel(1.72,.72,.34,False); wheel(-1.35,.72,.34,False)")
sub("(e*1.86,w*1.72,.16)","(e*1.66,w*1.66,.16)")
sub("bx(m,(e*.905,s*w*.66,.68+up*.8),(.20,.34,.12),'cleanwhite',rnd=.9); bx(m,(-e*.955,s*w*.62,.84+up*.9),(.13,.44,.13),'postred',rnd=.7)","bx(m,(e*.912,s*w*.60,.645+up*.85),(.17,.36,.085),'cleanwhite',rnd=.9); bx(m,(-e*.945,s*w*.60,.84+up*.9),(.16,.46,.12),'postred',rnd=.7)")
sub("bx(m,(e*.985,0,.50+up*.6),(.06,.84,.16),'blackmetal')","bx(m,(e*.985,0,.50+up*.7),(.07,.86,.10),'blackmetal')")
sub("wheel(-.60*e,w*.93,.325+up*.15); wheel(.63*e,w*.93,.325+up*.15)","wheel(-.60*e,w*.955,.325+up*.15); wheel(.63*e,w*.935,.325+up*.15)")
open('seomun.py','w').write(s)
