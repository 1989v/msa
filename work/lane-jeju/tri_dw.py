import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from pose_dw import *
Q=poses()
def meet(*o):
    L=[(*rays(Q[k][0],[uv],Q[k][1],Q[k][2]),) for k,uv in o]; A=[];b=[]
    for c,d in L: d=d[0]; n=np.array([-d[1],d[0]])/np.hypot(d[0],d[1]); A.append(n); b.append(n@c[:2])
    p=np.linalg.lstsq(np.array(A),np.array(b),rcond=None)[0]; return p.round(0),[round(float(c[2]+d[0][2]*((p-c[:2])@d[0][:2])/(d[0][:2]@d[0][:2])),1) for c,d in L]
if __name__=='__main__':
    for n,o in dict(P1=(('f',(550,358)),('h',(340,88))),P1b=(('f',(550,358)),('b',(510,180))),P1l=(('f',(525,370)),('h',(200,115))),P2=(('f',(645,358)),('b',(400,175))),P2h=(('f',(645,358)),('h',(530,123))),P3=(('f',(735,372)),('h',(530,123))),P4=(('f',(786,363.5)),('h',(655,128))),P4b=(('f',(786,363.5)),('b',(655,182))),P4c=(('h',(655,128)),('b',(655,182))),P2c=(('h',(530,123)),('b',(610,192)))).items(): print(n,*meet(*o))
    print('azimuth lines from f at x: ')
    for u in(500,525,550,572,595,620,645,675,700,735,760,786,805,830,865,881): c,d=rays(Q['f'][0],[(u,400)],960,637); d=d[0]; t=[(X-c[0])/d[0] for X in(410,440,470,500)]; print(u,[(X,int(c[1]+d[1]*k)) for X,k in zip((410,440,470,500),t)])
    print('b'); 
    for u in(20,75,150,215,240,270,330,400,430,500,525,560,620,655,690): c,d=rays(Q['b'][0],[(u,200)],960,554); d=d[0]; t=[(Y-c[1])/d[1] for Y in(300,240,200,160,120,80) if (Y-c[1])/d[1]>0]; print(u,[(int(c[0]+d[0]*k),int(c[1]+d[1]*k)) for k in t])
    print('h')
    for u in(75,190,290,340,430,470,530,580,655,735): c,d=rays(Q['h'][0],[(u,150)],960,540); d=d[0]; t=[(X-c[0])/d[0] for X in(410,430,450,470,490)]; print(u,[(X,int(c[1]+d[1]*k)) for X,k in zip((410,430,450,470,490),t)])
