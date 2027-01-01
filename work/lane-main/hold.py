"""python hold.py <site>… : give the named places the packs that are served now (origin/main), so that an unfinished version does not go out"""
import json,subprocess as sp,sys,re,os,shutil
R='portal-fe/src/pages/place/tour3d/diorama/'; P='portal-fe/public/dioramas/packs/'; show=lambda p:sp.run(['git','show','origin/main:'+p],capture_output=True,check=True).stdout
for n in('packs.json','hours.json'):
    new=json.load(open(R+n)); old=json.loads(show(R+n)); text=open(R+n).read()
    for s in sys.argv[1:]:
        assert s in old,(n,s); new[s]=old[s]
        if n=='packs.json':
            f=json.dumps(old[s]); files=re.findall(r'(?:base|ground|hall)-[\w.-]+?\.(?:dio\.bin|avif)',f); assert files,(s,f)
            for x in list(files):
                b=show(P+x); open(P+x,'wb').write(b)
                if x.startswith('base'):
                    try: d=sp.run(['node','-e','const z=require("zlib");let b=require("fs").readFileSync(0);try{b=z.brotliDecompressSync(b)}catch{}process.stdout.write(b)'],input=b,capture_output=True,check=True).stdout
                    except sp.CalledProcessError: d=b
                    for h in {q if q.endswith('.avif') else q+'.dio.bin' for q in(k.decode() for k in re.findall(rb'hall-[A-Za-z0-9-]+\.[0-9a-f]{12}|ground-[A-Za-z0-9-]+\.[0-9a-f]{12}\.avif',d))}: files.append(h); open(P+h,'wb').write(show(P+h))
            print(s,len(files),'files kept as served')
    if text.startswith('{\n'): json.dump(new,open(R+n,'w'),ensure_ascii=False,indent=text[2:].index('"') if text[2]==' ' else None); open(R+n,'a').write('\n' if text.endswith('\n') else '')
    else: open(R+n,'w').write(json.dumps(new,ensure_ascii=False,separators=(',',':') if '": ' not in text[:200] else None)+('\n' if text.endswith('\n') else ''))
