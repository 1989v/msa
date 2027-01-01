import sys,hwaseong as h
for k,a in dict(banghwa={},hwahong={},weirs={},namsu={},fence=dict(line=[(0,0,0),(8,0,1.),(20,3,2.)])).items():
    F,N,P=h.MAKE[k](**a); f=lambda S:sum(len(x) for m in S.m.values() for x in m.f)//4; print(k,f(F),f(N),len(N.inst),len(P))
