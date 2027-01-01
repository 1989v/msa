import re
s=open('sights.py').read()
def r1(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index("    V,Q=nets(F,lo,cell); from scipy.ndimage import label"); j=s.index("    u_,inv=np.unique(Q,return_inverse=True); V=V[u_]",i)
s=s[:i]+"""    from scipy.ndimage import label,binary_dilation
    L,k_=label(F>.035); big=np.argmax(np.bincount(L.ravel())[1:])+1; F=np.where(binary_dilation(L==big,iterations=2),F,np.minimum(F,-.02)); L,k_=label(F>0); big=np.argmax(np.bincount(L.ravel())[1:])+1; F=np.where((L==big)|(L==0),F,-.02); V,Q=nets(F,lo,cell)   # chips that hang by a thread fall away
"""+s[j:]
r1("knots=[(2.7,165,.42,1.0),(2.6,-10,.36,.8)]","knots=[(2.75,150,.50,1.35),(2.7,-28,.44,1.05)]")
r1("knots=[(3.0,190,.34,.8)]","knots=[(3.2,190,.42,1.1)]"); r1("knots=[(2.2,20,.38,.9),(2.4,110,.32,.7)]","knots=[(2.3,20,.45,1.15),(2.4,110,.38,.9)]"); r1("knots=[(3.3,-30,.30,.7)]","knots=[(3.4,-30,.40,1.0)]")
r1("k=r.uniform(.16,.25)*(1 if last>4 else 1.75)","k=r.uniform(.105,.165)*(1 if last>4 else 2.3)")
r1("7 if hi else 5)\n            if f['far']","15 if hi else 5)\n            if f['far']"); r1("at(3)[:2],7 if hi else 5)","at(3)[:2],15 if hi else 5)")
r1("near=40.):","near=30.):")
open('sights.py','w').write(s)
