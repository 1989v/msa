# absz.py <region file> views... : absolute heights -> heights above the ground at the target, as shots.mjs wants them
import sys,json; sys.path.insert(0,'.'); import land
D=json.load(open(f'regions/{sys.argv[1]}.json')); r=land.Relief(D['origin']['lat'],D['origin']['lon'],450,hill=True); r.settle(pins=[tuple(p) for p in D['pins']])
for v in sys.argv[2:]:
    n,s=v.split('=',1); a,*rest=s.split(':'); q=[float(x) for x in a.split(',')]; g=float(r.at(q[3],q[4])); q[2]-=g; q[5]-=g; print(n+'='+':'.join([','.join(f'{x:.2f}' for x in q),*rest]))
