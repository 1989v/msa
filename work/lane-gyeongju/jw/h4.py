import sys,os,json; sys.path.insert(0,os.environ['S']+'/jw'); import cams; from cams import *
wh,O,SK=PH['009']; O.update(BrR=(703,291),BR=(714,327)); O.pop('KrR'); 
p=fit('009',[(-30,-90,50),(-60,-120,50),(-40,-140,55),(0,-80,60)],.9,4.,fs=.4)
def gz(x,y): return float(sky.r.raw(np.array([x]),np.array([y]))[0]-sky.z0)
print('ground at camera',gz(*p[:2]))
for n,uv in dict(top_l=(400,393),top_m=(560,393),top_r=(720,393),cornice=(227,250),ridge=(80,163),foot=(400,497)).items():
    o,d=ray(p,uv,wh); print(n,'az',round(float(np.degrees(np.arctan2(d[1],d[0]))),1),'el',round(float(np.degrees(np.arcsin(d[2]))),1),[(round(t),(o+d*t).round(1).tolist()) for t in(15,25,35,45,60,75)])
c=json.load(open(os.environ['S']+'/jw/cams.json')); c['009']=p.tolist(); json.dump(c,open(os.environ['S']+'/jw/cams.json','w'))
print('dem along the line from the camera to the hall'); a=np.array([49,-8.])-p[:2]; L=np.hypot(*a); print([(round(t),round(gz(*(p[:2]+a/L*t)),1)) for t in range(0,int(L),8)])
