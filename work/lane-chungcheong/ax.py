import sys
v=[float(x) for x in sys.argv[1:]]; f=lambda x,y:(-91.7+.6361*x+.7716*y,33.3+.7716*x-.6361*y); a,b=f(v[0],v[1]),f(v[3],v[4]); print(','.join(f'{q:.1f}' for q in(*a,v[2],*b,v[5])))
