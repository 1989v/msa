import sys,os,time; sys.path.insert(0,os.environ['S'])
import steelmuseum as Q, look; look.PAL=look.pal(); look.PAL.update(look.GR)
def tris(S):
    n=0
    for m in S.m.values(): n+=sum(len(f)-2 for f in m.f)
    return n
def flat(S):
    for k,v in list(getattr(S,'inst',{}).items() if hasattr(S,'inst') else []): pass
    return S
