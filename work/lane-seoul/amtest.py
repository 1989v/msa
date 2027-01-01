import time,sys
import pithouse as P
def n(S):
    if S is None: return 0
    return sum(sum(len(f)-2 for f in m.f) for m in S.m.values()),sum(sum(len(f)-2 for f in S.lib[k][1].f)*sum(len(x) for x in v) for k,v in S.inst.items())
L=dict(hut=lambda:P.pithut(4.4,4.5),frame=P.hutframe,tunnel=lambda:P.rocktunnel([(0,0),(4,-6),(10,-8),(11,-14),(8,-20)],sign='시간의길',gate=(8,-21,-100)),gate=lambda:P.loggate([[[-3,0,0],[-12,2,0]]],board=(8,3,-90,0),title='암사동유적'),arch=lambda:P.logarch('움집터 입구'),bronze=lambda:P.bronzes('hearth'),museum=lambda:P.lowmuseum(('암사동','선사유적박물관')),vinyl=lambda:P.vinyl([[0,0,0,60,26,30,4,1]]),brook=lambda:P.brook([[0,0,0],[4,10,0],[2,20,0]]),posts=lambda:P.logposts([[[0,0,0],[0,9,0]]]))
for nm,f in L.items():
    if len(sys.argv)>1 and nm not in sys.argv[1:]: continue
    t=time.time(); a,b,_=f(); print(nm,'far',n(a),'near',n(b),round(time.time()-t,1),'s')
