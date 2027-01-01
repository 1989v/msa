import json,re
# site: what the map calls a wall and water here is the rim of the sunken stream
p='sites/tour-130361.json'; t=open(p).read(); s=json.loads(t); pines=[q for q in s['plant'] if q[2]=='pine']; s['plant']=[q for q in s['plant'] if q[2]!='pine']
s['skip']=['way/768444114','way/768444115','way/768444116']; s['hour']=10.5
k=['main','skip','empty','view','hour','flat','beds','plant']; open(p,'w').write('{\n'+',\n'.join(f' "{x}": '+json.dumps(s[x],ensure_ascii=False) for x in k)+'\n}\n')
print(len(pines)); json.dump(pines,open(__import__('os').environ['S']+'/pines.json','w')); print(pines)
