"""python tight.py <json...> : lists of numbers and of points go on one line each"""
import sys,re,json
for p in sys.argv[1:]:
    t=open(p).read(); a=json.loads(t); t=re.sub(r'\[\s*(-?[\d.e+-]+(?:,\s*-?[\d.e+-]+)*)\s*\]',lambda m:'['+re.sub(r'\s+','',m[1])+']',t); t=re.sub(r'\],\s+\[(?=-?[\d.])','],[',t); assert json.loads(t)==a; open(p,'w').write(t); print(p,t.count('\n'))
