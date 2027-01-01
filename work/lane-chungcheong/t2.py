import sys; sys.path.insert(0,'.')
import land,numpy as np,json
O=(36.289373,126.913126); d=json.load(open('regions/buso.json')); lv=sorted([tuple(f) for f in d['level']],key=lambda f:-f[2])
for nm,fl in(('raw',[]),('level',lv)):
    r=land.Relief(*O,600,fl,rise=[tuple(x) for x in d['rise']]); print(nm,'step',round(r.step,1),[(p,round(float(r.at(*p)),1)) for p in((-79,311),(-79,300),(-79,292),(-66,298),(-92,298),(-79,322),(-79,330))])
