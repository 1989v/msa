import json,numpy as np,subprocess,os,sys
l=next(l for l in json.load(open('landmarks.json')) if l['id']=='heunginjimun'); c=np.array(l['from'][1:3]); t=np.radians(l['turn']); f=-np.array([np.cos(t),np.sin(t)]); R=np.array([-f[1],f[0]])
def j(name,a,d,s,hz='',h=2.0,z=7.5,e=6.1): p=c+f*d+R*a; q=c+f*e+R*s; return f'{name}={p[0]:.1f},{p[1]:.1f},{h},{q[0]:.1f},{q[1]:.1f},{z}{hz}'
J=[j('b1',17,48,1,':6:16'),j('b2',17,48,1),j('e1',-24,44,2,':6:16'),j('cl',4,20,6,':6:16',2,4),'home=home',j('c1',-46,-52,-6,'',22,2,-24),j('o1',-24,-58,-6,'',2.5,5,-34)]
r=subprocess.run([os.path.expanduser('~/.cache/msa-diorama/tools/')+sys.argv[1],*( ['tour-126514',os.environ['S']+'/'+sys.argv[2]] if sys.argv[1]=='cycle.sh' else [os.environ['S']+'/'+sys.argv[2],'tour-126514']),*J],capture_output=True,text=True,env=dict(os.environ,FORCE='1')); print((r.stdout+r.stderr)[-300:])
