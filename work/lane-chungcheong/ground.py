"""ground.py <site>: bakes the place and keeps the ground it is drawn with in <site>.npz"""
import sys,os,runpy,numpy as np; sys.path.insert(0,'.')
import land; old=land.Relief.settle; sid=sys.argv[1]
def settle(s,*a,**k): old(s,*a,**k); np.savez(f"{os.environ['S']}/{sid}.npz",ax=s.drawn[0],Z=s.drawn[1])
land.Relief.settle=settle; sys.argv=['place.py',sid]; runpy.run_path('place.py',run_name='__main__')
