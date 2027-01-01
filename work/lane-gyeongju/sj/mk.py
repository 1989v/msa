import sys; sys.path[:0]=['.']; import numpy as np, surfbeach as B, landmarks as L
def info(n,o):
    for t,S in zip('FN',o[:2]):
        if S is None: continue
        f=0; lo=np.full(3,1e9); hi=-lo
        for nm,m in L.full(S):
            if not m.v: continue
            V=np.concatenate(m.v); lo=np.minimum(lo,V.min(0)); hi=np.maximum(hi,V.max(0)); f+=len(m.f)
        print(n,t,'faces',f,'box',lo.round(2),hi.round(2),{k:len(np.concatenate(v)) for k,v in S.inst.items()})
if __name__=='__main__':
    info('pav',B.seapavilion()); info('slides',B.slidetowers([[0,0,0,0,'postred']])); info('tents',B.peaktents([[0,0,0,0,5,'cleanwhite',1]])); info('racks',B.surfracks([[0,0,0,0,9]],[[3,3,0,20]])); info('cars',B.parkedcars([[0,0,20,0,0,90,.9]],[[0,0,20,0,0,90,2.45,5]])); info('cafe',B.pilehouse()); info('pier',B.pilepier([[0,0],[70,-20]]))
    info('track',B.railtrack([[0,0,0],[60,20,0]])); info('tram',B.beachtrams([[0,0,0,0,2,'skycloth','yellow']])); info('shed',B.stationshed()); info('house',B.stationhouse([(0,0),(8,4),(28,-35),(20,-39)])); info('mesh',B.meshshelter([[0,0,0],[40,5,0]])); info('via',B.screenviaduct([[0,0,20],[100,20,22],[200,70,22]]))
