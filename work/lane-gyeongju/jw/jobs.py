"""camera jobs of the solved photos for the shooter: jobs.py <season:hour> name…"""
import sys,os,json,numpy as np; S=os.environ['S']; J=json.load(open(S+'/jw/ba.json')); C=json.load(open(S+'/jw/cams.json')); C['009']=[-7.5,-55.8,-.7,59,13.2,-3.5,763]; C['061']=[37.2,-72,1.4,21.2,3,.7,839]; C['007']=[40.2,-71,.8,-21,8.7,-.3,503]
WH={**J['wh'],'009':(720,497),'006':(720,497),'030':(640,426),'012':(1280,853),'005':(720,453),'061':(940,627),'007':(720,500)}
def job(n,sh):
    p=(J['cam'].get(n) or C[n]); y,t=np.radians(p[3:5]); d=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)])*60; c=np.array(p[:3])-[0,0,.73]; w,h=WH[n]; return f"v{n}=!{','.join(f'{v:.2f}' for v in(*c,*(c+d)))}:{sh}:{np.degrees(2*np.arctan(h/2/p[6])):.1f}"
if __name__=='__main__': print(' '.join(job(n,sys.argv[1]) for n in sys.argv[2:]))
