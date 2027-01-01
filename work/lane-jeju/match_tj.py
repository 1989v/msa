"""the model from the solved camera of each photo, beside the photo"""
import sys,os; os.environ['SID']='tour-126658'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from prev import *; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import prev
prev.col.update(strata=(168,162,150),strataturf=(120,130,84),rustbed=(190,132,92),tuff=(88,90,92),timber=(120,80,55),glass=(70,120,125),fieldstone=(150,146,136),steel=(150,155,160),red=(200,40,40),blue=(40,70,160),dark=(40,42,46),roof_green=(60,130,90),roof_grey=(150,150,150),blackmetal=(60,60,60))
D=os.path.dirname(os.path.abspath(__file__)); Q=np.load(D+'/tj_cams.npy',allow_pickle=True).item()['Q']; WH=dict(B4=(1920,1440),B7=(1920,1440),r=(1920,1434),C5=(1920,2560),e=(1920,1283),C4=(1920,1440))
L_={x['id']:x for x in json.load(open('landmarks.json'))}; V=[];F=[];C=[];n=0
for k in sys.argv[2].split(','):
    if k not in L_: continue
    v,f,c=load([k]); v=v+[0,0,L_[k].get('z',-174.18)+174.18]; V.append(v); F.append(f+n); C.append(c); n+=len(v)
V=np.concatenate(V); F=np.concatenate(F); C=np.concatenate(C); w=V[F]; N=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; R=RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); O=[]; q_=np.load(D+'/tj_c4.npy'); Q=dict(Q); Q['C4']=[*q_[:5],0,q_[5]]
for k in sys.argv[3].split(','):
    x,y,z,a,b,_,f=Q[k]; z+=float(os.environ.get('UP','3')) if k=='e' else 0; W,H=WH[k]; w0=900; h0=int(w0*H/W); c=[x,y,z,x+np.sin(a)*np.cos(b)*100,y+np.cos(a)*np.cos(b)*100,z+np.sin(b)*100,float(np.degrees(2*np.arctan(W/2/f)))]
    p=D+'/ref/tj/w/'+k+'.jpg'; O.append(cv2.hconcat([shot(R,F,N,C,c,w0,h0,sun=(.35,-.75,.6)).copy(),cv2.resize(cv2.imread(p),(w0,h0))]))
cv2.imwrite(sys.argv[1],cv2.vconcat(O))
