"""heights of the pictures are measured from the ground under the point looked at: python jobs.py HOUR name=ex,ey,ez,tx,ty,tz ... with z from the region's zero"""
import sys,os,json; sys.path[:0]=['.']
import land
hz=land.Relief(36.0954,128.6872,600.,hill=True); hz.settle(pins=json.load(open('regions/sayuwon.json'))['pins']); H=sys.argv[1]
for j in sys.argv[2:]:
    n,v=j.split('='); v=[float(a) for a in v.split(',')]; g=float(hz.at(v[3],v[4])); v[2]-=g; v[5]-=g; print(f"{n}={','.join(f'{a:.2f}' for a in v)}:{os.environ.get('SEASON','1')}:{H}")
