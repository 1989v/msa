"""tri.py name=u18,u21[,v21top] ...: crossing of two sight lines; height of a top from either picture"""
import sys,os,json; sys.path[:0]=[os.environ['S']+'/sj']; import pc,numpy as np
A=json.load(open(pc.S+'/c18.json')); B=json.load(open(pc.S+'/c21.json'))
for a in sys.argv[1:]:
    n,q=a.split('='); q=[float(v) if v else None for v in q.split(',')]; u,w=q[:2]; vt=q[2] if len(q)>2 else None; v18=q[3] if len(q)>3 else 520
    d1=pc.ray(A,u,v18)[:2]; d2=pc.ray(B,w,vt or 700)[:2]; M=np.c_[d1,-d2]; s,t=np.linalg.solve(M,np.array(B[:2])-A[:2]); g=np.array(A[:2])+d1*s; o=''
    if vt: o+=f' top21 {B[2]+pc.ray(B,w,vt)[2]*t:.1f}'
    if len(q)>3: o+=f' at18 {A[2]+pc.ray(A,u,v18)[2]*s:.1f}'
    print(n,g.round(1).tolist(),f'd18 {s:.0f} d21 {t:.0f}',o)
