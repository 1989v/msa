import sys,os; sys.path.insert(0,os.path.expandvars('$S')); from probe import *
P=[(-226,141,168.5),(-262,72,138),(-320,130,132),(-204,181,138),(-180,225,74),(-206,398,97.8),(-206,300,50),(-424,300,62),(152,89,98.6),(128,-60,88),(167,-76,86),(192,-41,75),(78,42,76),(124,36,0),(167,-181,52),(350,-15,28)]
z,V=tops(['dokdo-seodo','dokdo-dongdo'],P); print([(p[2],round(float(q),1)) for p,q in zip(P,z)])
for n,b in(('seodo',V[V[:,0]<-60]),('dongdo',V[V[:,0]>-10])): print(n,'max',b[b[:,2].argmax()].round(1))
