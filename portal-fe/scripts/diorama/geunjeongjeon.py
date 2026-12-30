"""Geunjeongjeon hall and terraces, measured from the 1930 plan and solved photographs (see SOURCES)."""
import numpy as np
from kit import T
def scene():
    """near version in the axes of the measured survey, with its longitude, latitude and turn"""
    import gjj_hall as hall, gjj_yard as yard
    SC=hall.build(); yard.build(); SC.inst.pop('tuft',None); SC.inst.pop('rafter_far',None); SC.m.pop('soil',None); SC.m['court'].v=[v+np.array([0,0,.03]) for v in SC.m['court'].v]
    for n in list(SC.lib):
        k,_,w=n.partition('_')
        if k in('leaf','leafs','trans','win') and n in SC.inst: SC.lib[n]=('m',panel(float(w)-.012,k))
    return SC,(126.97699,37.578525,-2.304)
def panel(w,kind):
    from kit import M
    from parts import I
    h={'leaf':2.93,'leafs':2.40,'trans':.59,'win':.86}[kind]; m=M(); y=-.035
    m.add([(-w/2,y,0),(w/2,y,0),(w/2,y,h),(-w/2,y,h)],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['door_'+kind],.5); m.add([(-w/2,.035,0),(w/2,.035,0),(w/2,.035,h),(-w/2,.035,h)],[[3,2,1,0]],None,I['frame'],.5); return m
def parts():
    """named members; every position is read from the built model, nearest to the spot given"""
    import json, os, gjj_hall as hall, gjj_yard as yard
    from hanok import Hall, parts as generic
    inst={n:np.concatenate(v) for n,v in hall.SC.inst.items()}; O=[]
    def near(n,at): A=inst[n][:,:3,3]; return A[np.argmin(((A-at)**2).sum(1))]
    def add(k,p,d): O.append((k,[round(float(v),2) for v in p],d))
    f=[0,-1,0]
    p=near('baluster',(-16,yard.UF,2.9)); add('hayeop',p+[0,-.16,.42],f); add('dollandae',p+[1.0,-.12,.74],f)
    p=near('baluster',(20,yard.LF,1.5)); add('jidaeseok',(p[0],yard.LF-.02,.75),f)
    for n,k,at,dz in(('seat1','dongjaseokju',(-8,yard.UF,3),.1),('guardian','seosu',(-3,yard.UF,3.4),.45),('cbeast','moseori',(-22,yard.UF,2.5),.35)):
        if n in inst: p=near(n,at); add(k,p+[0,-.25,dz],f)
    add('woldae',(-13,yard.LF-.03,1.15),f); add('gyedan',(-2.6,yard.LF-2.2,.9),[0,-.7,.7]); add('dapdo',(0,yard.LF-1.5,.95),[0,-.7,.7])
    r=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'regions/gyeongbokgung.json')))['halls']['근정전']; import place; h=place.spec_hall({k:v for k,v in r.items() if k!='bespoke'})
    keep={'juchu','gidung','changbang','pyeongbang','gongpo','oemokdori','seokkarae','buyeon','sumaksae','chunyeo','yongmaru','naerimmaru','hapgak','chunyeomaru'}
    O+=[(k,p,d) for k,p,d in generic(h) if k in keep]
    for n,k,at,dz in(('chwidu','chwidu',(-9,0,22),.5),('jap1','japsang',(16,-13,17),.3),('tosu','tosu',(18,-15,12),.1)):
        p=near(n,at); add(k,p+[0,-.15,dz],f)
    add('pyeonaek',(0,-10.6,12.9),[0,-1,-.2]); add('kkotsal',(-6.6,-10.65,5.6),f); return O
