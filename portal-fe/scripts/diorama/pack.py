"""site.pkl / near/*.pkl -> welded, quantised buffers for pack.mjs. Vertex 16 B: position u16x3, material id in 11 bits, random in the 5 above them, octahedral normal i8x2, sky u8, bounce u8, uv i16x2"""
import pickle, json, sys, os, glob, numpy as np
from scipy.spatial.transform import Rotation as Ro
from parts import MATS
WORK=os.environ.get('DIORAMA_WORK','work'); TX=json.load(open(f'{WORK}/tex.json'))['tex']; TX.setdefault('willow',TX['leaf']); TX.setdefault('jadeleaf',TX['door_leaf']); TX.setdefault('jadetrans',TX['door_trans'])
REP=dict(raf=(1/3.2,1/.72,1),buy=(1/1.4,1/.52,1),brband=(.25,1,0),wingband=(.25,1,0))
SC=dict(tile=(128,512),tilec=(128,512),roofpat=(128,64),soffitpat=(128,512)); SC.update(tileb=SC['tile'],tilecb=SC['tilec'],roofpatb=SC['roofpat'],darktile=SC['roofpat'],tilej=SC['tile'],tilecj=SC['tilec'],roofpatj=SC['roofpat'],tilet=SC['tile'],tilect=SC['tilec'],roofpatt=SC['roofpat']); PICTURED={'tree0','tree1','tree2','tree3','tree5'}; METRIC={'tanstone','wetpave','studplaster','ashlar','fieldstone','brickwall','plank','ridgetile','granite','brickred','brownbrick','greybrick','rosebrick','ashbrick','churchbrick','paletile','mosaic','thatch','reed','sagoe','pinkwall','bloomr','bloomp','bloomv','bloomy','bloomw','blossom','oldbark','frond','redwoodtwig','azaleasprig','boxsprig','goldsprig','redsprig','hedgesprig','bloomm','pinetuft','fern','petal','lotuspad','claytile','ocherbrick','blockpaver','redpaver','sprig','bogwood','stepgrate','greypaver','oldgranite','ledger','glazetile','halltile'}
METRIC|={'redwoodbark','redwoodspray','plazastone','darkgranite','domeglass','whiteglass','palmblade','redblade','falls','spray','colonnade','mossrock','turftuff','tuffbed','lavastone','whitesett','tansett','redpave','charbrick','redwoodbark','flakebark','litter','seongdol','jeondol','yeojang'}
METRIC|={'ribbons','netting','paveblock','whitenet','moor','brake','blackpine','tideconcrete','aquaglass','greenglass','smokeglass','surffroth','pebbleglass','pebbledark','lakedeck','hothouse','hothousefar','hotroof','hotvent','parkblock','guideblock','whitewalk','tealdeck'}
METRIC|={'streampaver','streamband','streamwall','steelglass'}
METRIC|={'deepglass','crownglass','resortpool','frostglass','burntbrick','iceglass','azureglass','stormglass','breaker','tidestone','bayglass','boardcast','weathersteel','millsteel','wetashlar','shadenet','mintglass','coatedglass','umberbrick'}
METRIC|={'shale','maplesprig','sunpine','ashpaver','ashstone','darkpaver'}
METRIC|={'bambooculm','bamboopole','bambooleaf','bamboolitter','grovepath','mumbloom','poppybloom'}
METRIC|={'reedcard','reedleaf','reedtop','reededge','tidemud','siltwater','glasswort','paddy'}
METRIC|={'youngpine'}
METRIC|={'longgranite','duskglass','courtpave','shadegranite'}
METRIC|={'parkglass','parkdeep','parkdark','parktall','waveglass','bronzeglass','vaultglass','palefacet','midnight'}
SC.update(tilev=SC['tile'],tilecv=SC['tilec'])
METRIC|={'bamboosun','bambooshade','hilllitter','hillpath'}
METRIC|={'barkmulch', 'marigold', 'pinkbloom', 'bedleaf'}
METRIC|={'zelkleaf', 'zelkbark', 'ferrysail', 'agedpad', 'scarp','rainbronze'}
METRIC|={'weldtuff'}
METRIC|={'alupanel','panelcast'}
METRIC|={'pearlglass','finslot','silverpanel','slatealu','milkglass','lampglass','goldglass','mallglass'}
METRIC|={'tealfront','azurefront','bluefront','greenfront','mintfront','inkfront','tealglaze','clearfront'}
METRIC|={'stackrock','reefbed'}
METRIC|={'litbrick','oldbrick'}
METRIC|={'seapine','pineshade','coastleaf'}
METRIC|={'nightsail'}
METRIC|={'bankgranite','towerglass','hotelglass','bronzeband','bronzegrid','whiteladder'}
METRIC|={'lanesteel','lanepot','laneprint','lanetarp','lanepack','lanecard','lanefoil','lanewood','lanejeon','lanestock','lanecrate'}
METRIC|={'pinkashlar','motleybrick','fleckshingle','fleckhip','patchshingle'}
METRIC|={'arenaglass','walkglass'}
METRIC|={'sootbrick','paintbrick','stainwhite'}
class Pack:
    def __init__(s): s.b=[]; s.off=0; s.H=dict(v=3,meshes=[]); s.tris=0; s.inst=0
    def put(s,a,st=None): b=a.tobytes(); pad=(-len(b))%4; s.b.append(b+b'\0'*pad); o=s.off; s.off+=len(b)+pad; return dict(o=o,n=int(a.shape[0]),s=int(st or a.itemsize*(a.shape[1] if a.ndim>1 else 1)))
    def verts(s,L,lo,k):
        p,u,n,m=L['p'],L['u'].astype(float),L['n'],L['m']; U=np.zeros((len(p),2)); per=np.zeros(len(p),bool)
        for i in np.unique(m):
            nm=MATS[i]; w=m==i; x=u[w]
            if nm in REP: a,b,f=REP[nm]; x=np.c_[x[:,0]*a,1-x[:,1]*b if f else x[:,1]*b]
            t=TX.get(nm)
            if t:
                if t['rot']: x=np.c_[x[:,1],1-x[:,0]]
                if not t['wrap']: x=np.clip(x,.004,.996); x=np.c_[t['x']+x[:,0]*t['w'],x[:,1]]
                else: per[w]=True
                U[w]=x*512
            elif nm in SC: U[w]=x*SC[nm]
            elif nm in METRIC: U[w]=x*256
            elif nm.startswith('facade'): U[w]=x*64
        U3=U.reshape(-1,3,2); q=per[::3]; U3[q]-=(np.floor(U3.min(1)/512)*512)[q][:,None]; U=np.clip(np.round(U3.reshape(-1,2)),-32768,32767).astype(np.int16)
        a=n/np.maximum(np.abs(n).sum(1),1e-9)[:,None]; o=np.where(a[:,2:3]<0,(1-np.abs(a[:,1::-1]))*np.where(a[:,:2]>=0,1,-1),a[:,:2]); g=lambda x:np.clip(np.round(x*63.75)*4,0,255)
        V=np.zeros(len(p),dtype=[('p','<u2',3),('m','u1'),('r','u1'),('n','i1',2),('a','u1'),('b','u1'),('u','<i2',2)]); V['p']=np.round((p-lo)/k*65535); m=np.asarray(m).astype(int); V['m']=m&255; V['r']=np.clip(np.round(L['r']*31),0,31).astype(int)*8|m>>8; V['n']=np.clip(np.round(o*127),-127,127); V['a']=g(L['vs']); V['b']=g(L['vg']); V['u']=U; return V
    def weld(s,V): w,iv=np.unique(V,return_inverse=True); ix=iv.ravel().astype(np.uint32).reshape(-1,3); return w,ix[(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2])]
    def scale(s,e): return 65.535*2 if 20<e<130 else float(max(e*1.0001,1e-4))   # 2 mm steps for a building, finer for a single member
    def mesh(s,name,L,T=None,node=None,whole=None):
        p=L['p']; lo=np.floor(p.min(0)*100)/100; k=s.scale(float((p.max(0)-lo).max())); w,ix=s.weld(s.verts(L,lo,k))
        if not len(ix): return
        h=dict(name=name,v=s.put(w,16),i=s.put(ix.ravel()),lo=[round(float(x),4) for x in lo],s=round(k,5))
        if node is not None: h['node']=node
        if T is not None: h['inst']=s.insts(T,whole); s.inst+=len(ix)*len(T)
        else: s.tris+=len(ix)
        s.H['meshes'].append(h)
    def batch(s,name,B):
        """halls in their own axes, joined; the viewer turns each run of vertices into place. 1 cm steps"""
        k=655.35; W_=[];I_=[];R_=[]; nv=0
        for L,(x,y,z,a) in B: w,ix=s.weld(s.verts(L,np.array([-300,-300,-20.]),k)); W_.append(w); I_.append(ix+nv); R_.append([len(w),round(x,2),round(y,2),round(z,2),round(a,4)]); nv+=len(w)
        if W_: s.H['meshes'].append(dict(name=name,v=s.put(np.concatenate(W_),16),i=s.put(np.concatenate(I_).ravel()),lo=[-300,-300,-20],s=k,runs=R_)); s.tris+=sum(map(len,I_))
    def insts(s,T,whole=None):
        A=T[:,:3,:3]; k=np.linalg.norm(A,axis=1); neg=np.linalg.det(A)<0; k[neg,0]*=-1; q=Ro.from_matrix(A/k[:,None,:]).as_quat(); q*=np.where(q[:,3:]<0,-1,1); t=T[:,:3,3]; w=t if whole is None else whole[:,:3,3]; lo,hi=w.min(0),w.max(0); e=float(max((hi-lo).max(),1e-3)); V=np.zeros(len(T),dtype=[('t','<u2',3),('s','<f2',3),('q','<i2',4)]); V['t']=np.round((t-lo)/e*65535); V['s']=k; V['q']=np.round(q*4095)*8; return dict(b=s.put(V,20),lo=[round(float(x),4) for x in lo],s=round(e,5))
    def add(s,D,node=None):
        for n,L in D['mesh'].items(): s.mesh(n,L,None,node)
        for n,T in D['inst'].items():
            L=D['lib'][n]
            if n[:5] in PICTURED:   # the viewer draws these from pictures (trees.py) and needs only where they stand
                if n.endswith('h'): continue
                L={k:v[:3] for k,v in L.items()}
            k=n.split('@')[0]; s.mesh(n,L,T,node,np.concatenate([t for m,t in D['inst'].items() if m.split('@')[0]==k]) if '@' in n else None)   # the parts of one kind, name@part, keep to one grid: the surface draws its chance for each piece from the stored position
        if D.get('batch'): s.batch('halls',D['batch'])
    def rows(s,name,r):
        if r: s.H[name]=s.put(np.array(r,dtype='<i2'),2)
    def save(s,path): open(path+'.bin','wb').write(b''.join(s.b)); json.dump(s.H,open(path+'.json','w'),ensure_ascii=False)
def load(path):
    """a baked model with its material numbers in today's order. The list may have been put together anew since it was baked, so a number only means the name it had then"""
    D=pickle.load(open(path,'rb')); t=np.array([MATS.index(n) for n in D['mats']]); seen=set()
    for M in ([D['o'],*(n['far'] for n in D['nodes'])] if 'o' in D else [D]):
        for L in [*M['mesh'].values(),*M['lib'].values(),*(b[0] for b in M.get('batch') or [])]:
            if id(L) not in seen: seen.add(id(L)); L['m']=t[np.asarray(L['m']).astype(int)]
    return D
def site(sid):
    d=f'{WORK}/{sid}'; D=load(f'{d}/site.pkl'); B=Pack(); B.add(D['o']); B.rows('city',D['city']); B.rows('walls',D['walls'])
    B.H.update(id=sid,mats=MATS,R=D['R'],relief=D['relief'],**({'sea':True} if D.get('sea') else {}),**({'sunk':D['sunk']} if D.get('sunk') else {}),**({'mown':True} if D['spec'].get('mown') else {}),**({'town':True} if (D['spec'].get('hillside') or {}).get('gable') is None and D['spec'].get('hillside') else {}),**({'meadow':True} if D['spec'].get('meadow') else {}),**({k_:D['spec'][k_] for k_ in('deep','hour','pinetone','turf','pondtone','autumn','silt') if D['spec'].get(k_)}),nodes=[dict(id=n['id'],name=n['name'],c=[round(float(x),2) for x in n['c']],a=round(n['a'],5),r=round(n['r'],1),v=n['v'],**({'e':n['plain']} if n.get('plain') else {}),h=round(float(max((L['p'][:,2].max() for L in n['far']['mesh'].values()),default=4)),1),parts=[[k,*[round(float(x),2) for x in (*p,*q)]] for k,p,q in n['parts']]) for n in D['nodes']],bare=[n['id'] for n in D['nodes'] if not n['near']],view=[round(float(x),1) for x in D['view']],seen=round(float(D['seen']),2))
    for i,n in enumerate(D['nodes']): B.add(n['far'],i)
    if D['o'].get('homes'): K=sorted(set(D['o']['homes'].values())); B.H['homes']=dict(types=K,of=[K.index(D['o']['homes'][i]) if i in D['o']['homes'] else -1 for i in range(len(D['o']['batch']))])
    B.save(f'{d}/base'); print(sid,'base tris',B.tris,'inst',B.inst)
def near(ids=None):
    for f in sorted(glob.glob(f'{WORK}/near/*.pkl')):
        n=f[:-4]
        if ids is not None and os.path.basename(n) not in ids or os.path.exists(n+'.json') and os.path.getmtime(n+'.json')>os.path.getmtime(f): continue
        N=Pack(); N.add(load(f)); N.save(n); print('near',os.path.basename(n),N.tris+N.inst)
if __name__=='__main__': [site(x) for x in sys.argv[1:]]; near()
