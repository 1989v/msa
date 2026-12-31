"""Designated heritage in and around a place, from the Korea Heritage Service open list (data.go.kr 15034324).
python heritage.py fetch            the whole list, once, into $DIORAMA_KHS (default ~/.cache/msa-diorama/khs)
python heritage.py <site id> [all]  name, metres east and north of the origin, and the service's own description (bays, roof, height)
A position with seven decimals or fewer is often only the address of the temple or office: compare it with the map before using it."""
import sys,os,re,json,time,math,urllib.request,urllib.parse
API='https://www.khs.go.kr/cha/SearchKindOpenapi'; HOME=os.environ.get('DIORAMA_KHS',os.path.expanduser('~/.cache/msa-diorama/khs')); HERE=os.path.dirname(os.path.abspath(__file__))
def get(page,**q):
    r=urllib.request.Request(f'{API}{page}.do?{urllib.parse.urlencode(q)}',headers={'User-Agent':'diorama-survey'}); time.sleep(.3); return urllib.request.urlopen(r,timeout=60).read().decode('utf-8')
def fields(x): return {k:re.sub(r'\s+',' ',re.sub(r'<!\[CDATA\[|\]\]>','',v)).strip() for k,v in re.findall(r'<(\w+)>((?:(?!<\w).|<!\[CDATA\[)*?)</\1>',x,re.S)}
def fetch(size=1000):
    os.makedirs(HOME,exist_ok=True); first=get('List',pageUnit=size,pageIndex=1); total=int(re.search(r'<totalCnt>(\d+)',first)[1]); out=[]
    for p in range(1,math.ceil(total/size)+1): out+=[fields(i) for i in re.findall(r'<item>(.*?)</item>',first if p==1 else get('List',pageUnit=size,pageIndex=p),re.S)]
    if len(out)!=total: sys.exit(f'the list says {total} entries, {len(out)} arrived')
    json.dump(out,open(f'{HOME}/list.json','w'),ensure_ascii=False); print(total,'entries,',sum(float(i['latitude'] or 0)>0 for i in out),'with a position')
def detail(i):
    f=f"{HOME}/{i['ccbaCpno']}.json"
    if not os.path.exists(f): json.dump(fields(get('Dt',ccbaKdcd=i['ccbaKdcd'],ccbaAsno=i['ccbaAsno'],ccbaCtcd=i['ccbaCtcd'])),open(f,'w'),ensure_ascii=False)
    return json.load(open(f))
def near(sid):
    o=json.load(open(f'{HERE}/../../public/dioramas/tours/{sid}.json')); lat,lon=o['origin']['lat'],o['origin']['lon']; r=float(o['radius']); out=[]
    for i in json.load(open(f'{HOME}/list.json')):
        e=(float(i['longitude'] or 0)-lon)*111320*math.cos(math.radians(lat)); n=(float(i['latitude'] or 0)-lat)*110990
        if math.hypot(e,n)<r*1.2 and i.get('ccbaCncl')!='Y': out.append((round(e,1),round(n,1),i))
    return out
if __name__=='__main__':
    if sys.argv[1]=='fetch': fetch()
    else:
        for e,n,i in sorted(near(sys.argv[1]),key=lambda x:x[2]['ccbaMnm1']):
            d=detail(i); fixed=d.get('gcodeName')=='유적건조물'
            if fixed or 'all' in sys.argv: print(f"({e}, {n}) {'' if len(i['longitude'])>12 else '~address '}{i['ccbaMnm1']} [{i['ccmaName']}, {d.get('scodeName') or d.get('mcodeName')}] {d.get('content','')}\n")
