import json,sys,numpy as np
c=json.load(open('~/.cache/msa-diorama/lane-gyeongju/dg/cam2.json'))[1]; x,y,z,yaw,pit,f,CU,CV=c[:8]; f*=1000; CU*=1000; CV*=1000
cy,sy=np.cos(yaw),np.sin(yaw); cp,sp=np.cos(pit),np.sin(pit)
fw=np.array([cy*cp,sy*cp,-sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw)
def at(u,v,h): d=fw*f+rt*(u-CU)+up*(CV-v); t=(h-z)/d[2]; return np.array([x,y,z])+d*t
def pr(P): d=np.asarray(P,float)-[x,y,z]; w=d@fw; return np.stack([CU+f*(d@rt)/w,CV-f*(d@up)/w],-1)
