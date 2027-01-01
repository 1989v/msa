import json,os; from PIL import Image,ImageDraw,ImageFont
S=os.path.expanduser('~/.cache/msa-diorama/lane-jeju'); d=json.load(open(S+'/osm_sc.json')); X0,X1,Y0,Y1=-1200,1800,-2700,700; k=.56; W,H=int((X1-X0)*k),int((Y1-Y0)*k); im=Image.new('RGB',(W,H),'white'); g=ImageDraw.Draw(im); p=lambda q:((q[0]-X0)*k,(Y1-q[1])*k); F=ImageFont.truetype('/System/Library/Fonts/AppleSDGothicNeo.ttc',12); R={i:r for r in d['rels'] for t,i,_ in r['m'] if t=='w' and r['id']!=7752225}; co={i for r in d['rels'] if r['id']==7752225 for t,i,_ in r['m']}
for x in range(-1000,1800,200): g.line([p((x,Y0)),p((x,Y1))],fill='#eee'); g.text((p((x,0))[0],2),str(x),fill='#888',font=F)
for y in range(-2600,700,200): g.line([p((X0,y)),p((X1,y))],fill='#eee'); g.text((2,p((0,y))[1]),str(y),fill='#888',font=F)
for w in d['ways']:
    t=w['tags']; kk={**R.get(w['id'],{}).get('tags',{}),**t}
    c='#2a7bd0' if kk.get('natural')=='water' or 'waterway' in kk else '#5a3' if kk.get('natural')=='wetland' else '#000' if kk.get('natural')=='coastline' or w['id'] in co else '#c33' if kk.get('highway') in('footway','path','pedestrian','steps') else '#aaa' if 'highway' in kk else '#a6a' if 'building' in kk else '#db7'
    g.line([p(q) for q in w['line']],fill=c,width=2 if c in('#2a7bd0','#5a3','#000') else 1)
    if c in('#2a7bd0','#5a3','#000','#db7'): q=p(w['line'][len(w['line'])//3]); g.text(q,str(w['id'])[-5:]+' '+str(kk.get('wetland') or kk.get('waterway') or kk.get('landuse') or kk.get('natural') or '')[:9],fill=c,font=F)
for n in d['nodes']:
    if n['tags'].get('name') and n['tags']['name'] in('용산전망대','용산','장개산','순천만천문대','순천만습지 갈대밭'): q=p(n['at']); g.ellipse([q[0]-4,q[1]-4,q[0]+4,q[1]+4],fill='red'); g.text((q[0]+5,q[1]-6),n['tags']['name'],fill='red',font=F)
g.rectangle([*p((-450,450)),*p((450,-450))],outline='magenta'); im.save(S+'/map_sc2.png'); print(im.size)
for w in d['ways']:
    t=w['tags']
    if t.get('natural') in('wetland','water','coastline') or 'waterway' in t: xs,ys=zip(*w['line']); print(w['id'],{k:v for k,v in t.items() if k in('natural','wetland','waterway','name','water','width')},len(xs),[round(v) for v in(min(xs),max(xs),min(ys),max(ys))],w['line'][0]==w['line'][-1])
