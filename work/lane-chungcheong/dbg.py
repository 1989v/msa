import sys,os,pickle,runpy; sys.path.insert(0,'.'); import land
o=land.Relief.adopt
def f(s,l): r=o(s,l); pickle.dump(dict(drawn=s.drawn),open(os.path.expandvars('$S/drawn.pkl'),'wb')); return r
land.Relief.adopt=f; sys.argv=['place.py']+sys.argv[1:]; runpy.run_path('place.py',run_name='__main__')
