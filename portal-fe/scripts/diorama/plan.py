"""What the map holds inside the precincts of a place: python plan.py <site id> [out.png] [x0 y0 x1 y1]
Prints every building with its number, name, size and the hall record it gets, then draws the outlines with the same numbers."""
import sys, json, os, re, numpy as np, cv2
import place as PL, land
def main(sid,out=None,box=None):
    f=f'{PL.ROOT}/sites/{sid}.json'; sp=json.load(open(f)) if os.path.exists(f) else {}; d=json.load(open(f'{PL.MAPS}/{sid}.json')); lat,lon,R=d['origin']['lat'],d['origin']['lon'],float(d['radius'])
    ex=json.load(open(f"{os.environ.get('DIORAMA_OSMX','osmx')}/{sid}.json")); RG=PL.regions(lat,lon,R,ex); inside=lambda q,c:cv2.pointPolygonTest(np.asarray(q,np.float32).reshape(-1,1,2),(float(c[0]),float(c[1])),False)>=0
    x0,y0,x1,y1=box or (-R,-R,R,R); s=2400/max(x1-x0,y1-y0); im=np.full((int((y1-y0)*s),int((x1-x0)*s),3),255,np.uint8); px=lambda q:np.round((np.asarray(q,float)-(x0,y0))*(s,-s)+(0,(y1-y0)*s)).astype(np.int32); C=[(200,225,200),(225,215,200),(200,215,240),(230,205,230)]
    for i,r in enumerate(RG):
        for z in r['z']: cv2.polylines(im,[px(z)],True,(180,120,60),2)
    for a in d['areas']:
        if a['kind']=='water': cv2.fillPoly(im,[px(land.ring(a['ring']))],(240,210,150))
    for p in d['paths']: cv2.polylines(im,[px(land.ring(p['line']))],False,(225,225,225),max(1,int(1.2*s)))
    for p in d['paths']:
        if p.get('bridge'): cv2.polylines(im,[px(land.ring(p['line']))],False,(0,140,255),3); print('bridge',p.get('osm'),p.get('name'),land.ring(p['line']).mean(0).round(1))
    for l in ex['lines']:
        if l['kind'] in('wall','city_wall'): cv2.polylines(im,[px(l['line'])],False,(90,90,200),2)
        elif l['kind'] in('stream','bridge'): cv2.polylines(im,[px(l['line'])],False,(230,150,40),2)
    print('origin',json.dumps(d['origin'])); n=0; rows=[]
    for b in sorted(d['buildings'],key=lambda b:(-land.ring(b['ring'])[:,1].mean())):
        q=land.ring(b['ring'])[:-1]; c=q.mean(0); r=next((r for r in RG if any(inside(z,c) for z in r['z'])),None)
        if not(x0<c[0]<x1 and y0<c[1]<y1): continue
        if r is None: cv2.polylines(im,[px(q)],True,(200,200,200),1); continue
        n+=1; (cx,cy),(w,h),a=cv2.minAreaRect(q.astype(np.float32)); w,h=max(w,h),min(w,h); fill=cv2.contourArea(q.astype(np.float32))/(w*h+1e-6); nm=b.get('name') or ''; key=nm if nm in r.get('halls',{}) else b['osm'] if b['osm'] in r.get('halls',{}) else ''
        rows.append(f"{n:3d} {b['osm']:16s} {nm:14s} {w:5.1f}x{h:4.1f} fill {fill:.2f} at {c[0]:6.1f},{c[1]:6.1f} {'HALL' if key else 'skip' if b['osm'] in sp.get('skip',[]) or nm in r.get('skip',[]) else ''} {b['kind']}"); cv2.fillPoly(im,[px(q)],(150,200,250) if key else (215,235,215) if nm else (225,225,225)); cv2.polylines(im,[px(q)],True,(60,60,60),1); cv2.putText(im,str(n),tuple(int(v) for v in px([c])[0]-(8,-5)),0,.55,(0,0,200),1,cv2.LINE_AA)
    print('\n'.join(rows)); print(n,'buildings,',sum('HALL' in r for r in rows),'with a record')
    for p in ex.get('points',[]):
        if any(inside(z,p['p']) for r in RG for z in r['z']): print('point',p['name'],np.round(p['p'],1)); cv2.circle(im,tuple(int(v) for v in px([p['p']])[0]),5,(200,0,200),-1)
    for l in ex['lines']: 
        if l['kind'] not in('fence','tree_row') and any(inside(z,np.mean(l['line'],0)) for r in RG for z in r['z']): print(l['kind'],l['osm'],'len',round(float(np.linalg.norm(np.diff(l['line'],axis=0),axis=1).sum())),np.mean(l['line'],0).round(0),l.get('h')) if l['kind']!='wall' else None
    if out: cv2.imwrite(out,im)
if __name__=='__main__': a=sys.argv; main(a[1],a[2] if len(a)>2 else None,[float(v) for v in a[3:7]] if len(a)>6 else None)
