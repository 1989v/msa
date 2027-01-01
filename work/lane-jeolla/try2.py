import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-jeolla'); exec(open('~/.cache/msa-diorama/lane-jeolla/try.py').read())
import traceback
def t(n,k):
    try: go((n,k))
    except Exception as e: print('ERR',n,type(e).__name__,e, traceback.format_exc().strip().split('\n')[-3][:200])
ring=[(20*np.cos(a)*1.6,20*np.sin(a)) for a in np.linspace(0,2*np.pi,40)[:-1]]
t('threebowls',dict(ring=ring,feet=[[-16,0,3],[4,-6,3],[17,5,3]],lights=[[0,0],[10,5]]))
t('stripeplaza',dict(ring=[(0,0),(40,0),(40,30),(0,30)],a=.4))
t('foldedhall',dict(roof=[[-22,-2,22.5],[-22,72,20],[22,72,16],[24,-4,17]][::1],centre=[0,34,19.5],walls=[[-21,0],[-21,70],[21,70],[21,0]]))
t('ribbonwalls',dict(walls=[[(0,0,3),(10,4,5),(20,2,7),(30,10,4)],[(0,20,3),(10,30,4),(20,20,5),(10,12,4),(0,20,3)]],roofs=[[[(0,20),(10,30),(20,20),(10,12)],3.5,'gravel']],glass=[[(0,-4,4),(10,0,4),(20,-2,4)]]))
t('banded',dict(blocks=[dict(q=[(0,0),(40,0),(40,18),(0,18)],h=60,head=3,plant=3),dict(q=[(0,20),(40,20),(40,38),(0,38)],h=70)]))
t('slabtower',dict()); t('pierflats',dict(blocks=[[[(0,0),(40,0),(40,20),(0,20)],225,'panelwhite',5.,10]]))
t('tiedarch',dict()); t('tubebridge',dict()); t('watertaxi',dict(at=[[0,0,30]])); t('pedalboats',dict(at=[[i*3,0,90] for i in range(9)])); t('paintedcourt',dict(ring=[(0,0),(30,0),(30,20),(0,20)],rim=[(0,0),(30,0)],balls=[[5,5,6,'yellow'],[12,8,7,'tarpblue']])); t('reliefhouse',dict())
