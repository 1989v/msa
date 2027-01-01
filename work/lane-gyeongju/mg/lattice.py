import sys,numpy as np,os; sys.path.insert(0,'.'); import land
o=land.Relief.settle
def f(s,cell=12.,pins=()):
    o(s,cell,pins); ax,Z=s.drawn; np.savez(os.environ['OUT'],ax=ax,Z=Z,R=s.R); print('R',s.R,len(ax)); os._exit(0)
land.Relief.settle=f; import runpy; sys.argv=['place.py',sys.argv[1]]; runpy.run_path('place.py',run_name='__main__')
