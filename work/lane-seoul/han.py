"""helpers for tiled houses made of joined bars: every bar is given by the edges of its roof in a frame turned with the house"""
from regionkit import *
P0=dict(steps=0,paint='plain',base=.75,col=2.7,head='beam')
class House(T):
    def __init__(s,C,F,face,wood='aged'): super().__init__(); s.wood=wood; s.at=frame(C,F); s.F=F; s.face=face; s.walls=[]
    def bar(s,a0,a1,b0,b1,to,nx,ny,roof='mat',ov=1.1,**v):
        """to: the side it looks to, S = the front of the frame, E = its left hand"""
        turn=s.F+dict(S=0,N=180,E=90,W=-90)[to]; w,d=(a1-a0,b1-b0) if to in'SN' else (b1-b0,a1-a0); x=1.25 if roof=='mat' else ov
        return {**P0,**dict(at=s.at((a0+a1)/2,(b0+b1)/2),w=round(w-2*x,2),d=round(d-2*ov,2),nx=nx,ny=ny,roof=roof,over=ov,turn=turn,front='D'*nx,back='W'*nx,side='W'*ny,ext=(w,d)),**v}
    def add(s,id,name,main,*wings,**k):
        m=dict(main); w,d=m.pop('ext'); a=(m['turn']+180)%180; s.X.append(dict(id=E+id,rect=[*m['at'],round(w,2),round(d,2),round(a-90,2)])); A=[]
        for u in wings: u=dict(u); u.pop('ext'); u['turn']=round(s.face+u['turn']-m['turn'],2); u.setdefault('stair',0); A.append(u)
        m['turn']=round((m['turn']+180)%360-180,2); s.H[E+id]={**m,**({'wood':s.wood} if s.wood else {}),**({'name':name} if name else {}),**({'also':A} if A else {}),**k}
    def line(s,*q,h=2.2): s.walls.append(dict(line=[s.at(*p) for p in q],h=h))
    def ring(s,a0,a1,b0,b1): return ring(s.at,a0,a1,b0,b1)
    def tree(s,*L): return [[*s.at(a,b),k,z] for a,b,k,z in L]
