import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from cam_ud import *
L=[(np.c_[q,0*q[:,0]],'lime'),(np.c_[f,0*f[:,0]],'red')]
draw(sys.argv[1],sys.argv[2],[-292,-588,114],31,22,73.7,L)
m=(q[:,0]>-130)&(q[:,0]<40)&(q[:,1]<-370); print(q[m].round().tolist()[::6])
