import json,sys,hashlib,prison
old=json.load(open(sys.argv[1])) if len(sys.argv)>1 else None; out={}
for c in range(0xAC00,0xD7A4):
    try: out[chr(c)]=[[round(float(v),6) for v in s] for s in prison.syllable(chr(c))]
    except KeyError: pass
if old is None: json.dump(out,open(sys.argv[0]+'.json','w'),ensure_ascii=False); print(len(out),'glyphs stored')
else: print('now',len(out),'before',len(old),'changed',sum(out.get(k)!=v for k,v in old.items()))
