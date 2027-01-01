import sys,os; sys.path[:0]=[os.environ['S'],os.environ['S']+'/sc','.']; from solve import *
C=np.load(os.environ['S']+'/sc/cams.npz'); WH=(900,675); D=np.array([.6907,.7231]); N=np.array([-D[1],D[0]]); A=np.array([-404.7,-437.6])
def loc(q): d=np.asarray(q)[:2]-A; return np.round([d@D,d@N],1)
for z in(4.,):
    for k,px in(('c40',dict(fl=(375,487),fr=(507,484),padfl=(363,505),padfr=(522,502),padbl=(390,414),padbr=(508,410),ripl=(300,565),ripr=(575,540))),('c37',dict(fl=(439,487),fr=(515,487),padfl=(431,497),padfr=(523,497),ripl=(396,522),ripr=(550,518))),('c38',dict())):
        p=C[k][0]; print(k,p.round(1))
        for n,uv in px.items(): q=at_z(p,uv,0. if n[:3]=='rip' else z if n[:3]!='pad' else 3.4,WH); print('  ',n,np.round(q,1),'along/across',loc(q))
c=np.array([228.5,225.1]); print('centre',loc(c))
def height(k,uv,al,ac):
    p=C[k][0]; q=A+D*al+N*ac; d=q-p[:2]; r=np.hypot(*d); # height on the vertical through q whose picture row is v
    from scipy.optimize import brentq
    return round(brentq(lambda z:proj(p,np.array([[*q,z]]),WH)[0,1]-uv[1],-20,200),1),proj(p,np.array([[*q,60.]]),WH)[0].round(0)
for al in(900,910,914,920):
    print(al,'saddle37',height('c37',(474,175),al,0),'top37',height('c37',(474,162),al,0),'saddle38',height('c38',(466,160),al,0),'top38',height('c38',(466,136),al,0),'plat37',height('c37',(474,221),al,0),'plat38',height('c38',(466,238),al,0))
