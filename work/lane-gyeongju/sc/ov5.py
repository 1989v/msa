import sys,os; S=os.environ['S']; sys.path[:0]=[S+'/sc',S]; import ov; from ov import *
o_=json.load(open(S+'/sc/osm.json')); CO=[(str(w['id']),np.array(w['q'],float)+[230,-8]) for w in o_['ways'] if w['t'].get('natural')=='coastline' or w['t'].get('man_made') in('breakwater','pier','bridge')]
def draw(cam,name,im0,roads=()):
    ov.p=cam; ov.im=im0.copy(); 
    for k,q in CO: ov.pl(dense(q,4.),0,(0,0,255),2)
    for q,z,c in roads: ov.pl(dense(q,3.),z,c,2)
    cv2.imwrite(S+'/sc/'+name,cv2.resize(ov.im,None,fx=.5,fy=.5))
if __name__=='__main__':
    im0=ov.im.copy(); print([(k,q.min(0).round().tolist(),q.max(0).round().tolist()) for k,q in CO]); draw(p,'ov5.jpg',im0)
