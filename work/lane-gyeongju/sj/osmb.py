import sys,xml.etree.ElementTree as ET,math
r=ET.parse(sys.argv[1]).getroot(); N={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in r.iter('node')}; ml=111320*math.cos(math.radians(35.178185))
def xy(i): lo,la=N[i]; return round((lo-129.201096)*ml,1),round((la-35.178185)*111320,1)
b=0
for w in r.iter('way'):
    t={k.get('k'):k.get('v') for k in w.iter('tag')}
    if 'building' in t or t.get('natural') or t.get('leisure') or t.get('tourism') or t.get('man_made'):
        q=[xy(n.get('ref')) for n in w.iter('nd')]; b+='building' in t; print(w.get('id'),[round(sum(c)/len(q)) for c in zip(*q)],t)
print('buildings',b)
for n in r.iter('node'):
    t={k.get('k'):k.get('v') for k in n.iter('tag')}
    if t.get('name') or t.get('tourism') or t.get('man_made'): print('N',xy(n.get('id')),{k:v for k,v in t.items() if k in('name','tourism','amenity','shop','man_made','natural','railway','historic')})
