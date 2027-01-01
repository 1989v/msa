"""ground positions of pixels in the solved pictures: a18 (roof photograph), a22 (panorama); z = height of the sheet"""
import os,sys,json,numpy as np; sys.path[:0]=[os.environ['S']+'/sj']; import pc
C18=json.load(open(pc.S+'/c18.json')); C22=json.load(open(pc.S+'/c22.json')); C21=json.load(open(pc.S+'/c21.json'))
def a18(u,v,z=4.8): return pc.ground(C18,u,v,z)
def a22(u,v,z=4.8):
    x,y,h,b0,F,v0,s,k=C22; t=u/F; b=b0-t; d=F*k*(h-z)/(v-v0-s*t); return np.array([x+d*np.cos(b),y+d*np.sin(b)])
def h22(u,v,p):   # height of something seen at u,v that stands at p
    x,y,h,b0,F,v0,s,k=C22; d=np.hypot(p[0]-x,p[1]-y); return h-(v-v0-s*u/F)*d/F/k
def h18(u,v,p): r=pc.ray(C18,u,v); return C18[2]+r[2]*np.hypot(p[0]-C18[0],p[1]-C18[1])
