"""writes the Dumulmeori pieces: landmarks.json (dumul-*) and sites/tour-128918.json"""
import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd()); import numpy as np
sid='tour-128918'; G=np.array([139.4,86.2])
def drop(pre):
    L=open('landmarks.json').read().rstrip('\n').split('\n'); b=[l.rstrip(',') for l in L[1:-1] if not json.loads(l.rstrip(','))['id'].startswith(pre)]; open('landmarks.json','w').write('[\n'+',\n'.join(b)+'\n]\n')
drop('dumul')
def node(k,c,make,args={},name='',r=40,note='',turn=-90,z=None,**kw): put(sid,*c,dict(id='dumul-'+k,name=name,make=make,**({} if z is None else dict(z=z)),r=r,keep=1,clear=False,turn=turn,note=note,args=args,**kw))
node('zelkova',G,'greatzelkova',name='두물머리 느티나무',r=16,note='자리와 높이, 줄기의 기울기는 위치가 기록된 사진들을 맞추어 재었다. 둘레 8.4 m, 수령 400년은 보호수 표지판')
SP={'infill':False,'still':True,'hour':10,'main':{'at':G.tolist(),'r':14,'h':21},'view':[69.7,52.9,2.4,118,76,7],'dirt':'paths','ridges':'farwood','trees':2600}
dump(SP,f'sites/{sid}.json')
