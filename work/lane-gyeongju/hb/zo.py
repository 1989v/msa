import sys,os; sys.path.insert(0,os.environ['S']+'/hb'); from cam import *; from PIL import Image,ImageDraw,ImageFont
B=load(); p=np.load(os.environ['S']+'/hb/c/s86.npy')
def pj(P): x,y,z,yaw,f,cx,hy=p; d=np.atleast_2d(np.asarray(P,float))-[x,y,z]; a=np.radians(yaw); F=np.array([np.cos(a),np.sin(a),0]); R=np.array([np.sin(a),-np.cos(a),0]); w=d@F; return np.c_[cx+f*(d@R)/w,hy-f*d[:,2]/w],w
x0,y0,x1,y1,k=[int(v) for v in sys.argv[1:6]]; im=Image.open(os.environ['S']+'/hb/o/L86.jpg').convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*k,(y1-y0)*k),3); d=ImageDraw.Draw(im); ft=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',17)
col=[(255,0,0),(255,230,0),(0,255,255),(255,0,255),(0,255,0),(255,140,0),(255,255,255)]; far=float(sys.argv[6]); hmin=float(sys.argv[7])
rows=[]
for i,(q,h) in B.items():
    g=max(3.5,float(hz.at(*q.mean(0)))+hz.z0) if max(abs(q.mean(0)))<450 else ground(q.mean(0)); u,w=pj(np.c_[q,np.full(len(q),g+h)])
    if w.min()<20 or h<hmin or w.min()>far or u[:,0].max()<x0 or u[:,0].min()>x1: continue
    rows.append((w.min(),i,q,g,h))
for n,(w,i,q,g,h) in enumerate(sorted(rows,key=lambda r:-r[0])):
    c=col[n%7]; u,_=pj(np.c_[q,np.full(len(q),g+h)]); v,_=pj(np.c_[q,np.full(len(q),g)]); u=(u-[x0,y0])*k; v=(v-[x0,y0])*k; a,b=u[:,0].argmin(),u[:,0].argmax(); d.line([tuple(v[a]),tuple(u[a]),tuple(u[b]),tuple(v[b])],fill=c,width=2); m=(u[a]+u[b])/2; d.text((m[0]-22,m[1]-18-(n%3)*14),i[-5:]+f' {h:.0f}',fill=c,font=ft)
im.save(os.environ['S']+'/hb/c/zo.jpg')
