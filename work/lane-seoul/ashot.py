import json,numpy as np,subprocess,os,sys
D={l['id']:l for l in json.load(open('landmarks.json'))}
def v(id_,name,a,d,s,h,z,back=0.,hz=''):
    """a: metres to the right of the door axis, d: metres before the centre"""
    l=D[id_]; c=np.array(l['from'][1:3],float); t=np.radians(l['turn']); f=np.array([np.cos(t),np.sin(t)]); R=np.array([-f[1],f[0]]); p=c+f*d+R*a; q=c+f*back+R*s; return f'{name}={p[0]:.2f},{p[1]:.2f},{h},{q[0]:.2f},{q[1]:.2f},{z}{hz}'
J=['home=home',v('amsa-hut-5','front',.6,10.5,0,1.7,1.35),v('amsa-hut-3','side',-12.5,3.5,0,1.9,1.9),v('amsa-hut-3','near',1.0,7.2,.2,1.6,1.3)]+sys.argv[3:]
r=subprocess.run([os.path.expanduser('~/.cache/msa-diorama/tools/')+sys.argv[1],*(['tour-126519',os.environ['S']+'/'+sys.argv[2]] if sys.argv[1]=='cycle.sh' else [os.environ['S']+'/'+sys.argv[2],'tour-126519']),*J],capture_output=True,text=True,env=dict(os.environ,FORCE='1')); print((r.stdout+r.stderr)[-500:])
