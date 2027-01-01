import os
p=os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py'); s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("h0=np.array(rel.at(*(f+n*26).T))-sea;","HEAD=np.exp(-((u_-325)/88.)**6); MID=np.exp(-((u_-612)/66.)**6); BROCK=[np.array(a['ring']).round(1).tolist() for a in json.load(open(os.path.expanduser('~/.cache/msa-diorama/osmx/tour-127336.json')))['areas'] if a['osm'] in('way/1171727240','way/1172133454')]; h0=np.array(rel.at(*(f+n*26).T))-sea;")
one("mt=mt*(1-BIG)+.07*BIG","mt=mt*(1-BIG)+.07*BIG; mt=mt*(1-HEAD)+.22*HEAD; mt=mt*(1-MID)+.05*MID")
one("fo=fo*(1-BIG)+4.*BIG;","fo=fo*(1-BIG)+4.*BIG; fo=fo*(1-HEAD)+10*HEAD; fo=fo*(1-MID)+8*MID;")
one("top=np.maximum(top,sea+7);","top=np.maximum(top,sea+7+16*HEAD+6.5*MID); top=gaussian_filter1d(top,3);")
one("bk=np.where((f[:,1]<-455)&(f[:,0]>-60),70,bk)","bk=np.where((f[:,1]<-440)&(f[:,0]>-70),62,bk)")
one("rows=36,","rows=31,"); one("cell=2.6,","cell=2.7,"); one("rough=1.5,bed","rough=1.15,bed"); one("surf=1.0,","surf=0.,lace=1.5,rock=BROCK,")
one("p.area>30 and p.centroid.x>-470]","p.area>9 and p.centroid.x>-470]")
one("reef=[r_ for r_ in rocks if not(-245<np.mean(r_,0)[0]<-60 and -490<np.mean(r_,0)[1]<-370)],","reef=rocks,")
one("seed=9)))\nml","foam=[[[-79,-386],[-83,-402],[-80,-420],[-72,-436],[-67,-454],[-61,-469]],.9,round(sea+.12,2)],seed=9)))\nml")
one("blocks=[[out+inn[::-1],30,.5,2.,round(sea+4,1)]],seed=4","blocks=[[out+inn[::-1],30,.5,2.,round(sea+4,1)]],foam=[out+[[-122,-452],[-118,-464],[-112,-475]],1.5,round(sea+.12,2)],seed=4")
one("[20,-545,75],","[20,-545,75],[85,-505,70],[50,-470,60],[110,-470,60],[0,-500,55],[240,-400,70],")
open(p,'w').write(s)
