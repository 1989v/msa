import sys,os,time; sys.path[:0]=[os.getcwd(),os.environ['S']]
import steelmuseum as Q, look; look.PAL=look.pal(); look.PAL.update(look.GR)
O='/private/tmp/claude-501/s/530539955265/scratchpad/'
tr=lambda S:sum(len(f)-2 for m in S.m.values() for f in m.f)
w=sys.argv[1:]
if 'tram' in w:
    a,b=Q._tram(False),Q._tram(True); f=Q._farewell(False); fl=Q._farewell(True); print('tram',tr(a),tr(b),'people',tr(f),tr(fl)); a.g('b').merge(f.m['b']); L=look.Look(a,ground=-.02)
    look.strip([L.shot((-11.5,-5.2,1.75),(-3.2,-.6,1.55),46,(1100,620),sun=(-.3,-.8,.7)),L.shot((-2.6,-7.2,1.6),(-.6,-1.6,1.3),42,(800,620),sun=(-.3,-.8,.7))],O+'t.jpg')
    L=look.Look(b,ground=-.02); L.shot((-11.5,-5.2,1.75),(-3.2,-.6,1.55),46,(1100,620)).save(O+'tl.jpg')
if 'bridge' in w:
    a,b=Q._stream(False),Q._stream(True); print('bridge',tr(a),tr(b)); L=look.Look(a,ground=-2.9)
    look.strip([L.shot((12.4,-9.0,2.1),(7.5,0,-.3),52,(1000,620),sun=(.6,-.5,.7)),L.shot((9.9,-8.4,2.0),(0,2.5,-.2),58,(1000,620),sun=(.6,-.5,.7))],O+'b.jpg')
if 'sheep' in w:
    a,b=Q.beast(False),Q.beast(True); print('sheep',tr(a),tr(b)); L=look.Look(a); look.strip([L.shot((-2.6,-2.6,1.5),(0,-.1,.6),30,(700,600)),L.shot((.9,-3.6,1.4),(0,-.1,.6),30,(700,600)),look.Look(b).shot((-2.6,-2.6,1.5),(0,-.1,.6),30,(700,600))],O+'s.jpg')
