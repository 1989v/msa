import os,re
S=os.environ['S']; p='gwangjang.py'; t=open(p).read(); new=open(S+'/mouth.py').read()
new='\n'.join(l for l in new.split('\n') if "or None for _ in(0,)][:0]" not in l)
# motorcycles: the maker keeps its name, its bodies are the new ones
i=t.index('def bikes(at):'); j=t.index('def _stream():')
bikes='''def bikes(at):
    """delivery machines left at a market. at: [x, y, heading, kind, paint]: s step-through with white leg shields, m heavy motorcycle with cases, k three wheeler under a hood of clear plastic"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); [dict(k=trike,m=motorcycle,s=cub)[k](g,T((x,y,.05),rz=np.radians(a)),c,fine) for x,y,a,k,c in at]; out.append(S)
    return out[0],out[1],[]
'''
t=t[:i]+new.rstrip('\n')+'\n'+bikes+t[j:]
def sub(a,b,n=1):
    global t
    assert t.count(a)>=1,a; t=t.replace(a,b) if n==0 else t.replace(a,b,n)
# the gate: weathered white paint, darker raised letters
i=t.index('def southgate('); j=t.index('def eastgate('); q=t[i:j]; q=q.replace("'cleanwhite',rnd=","'stainwhite',rnd=").replace("(.16,.7,.16),'cleanwhite'","(.16,.7,.16),'stainwhite'").replace("I['ivorypaint']","I['stainwhite']").replace("'postgrey',y=-.26,deep=.16,t=.19,pitch=1.34,wide=.96)","'letterdark',y=-.26,deep=.24,t=.19,pitch=1.34,wide=.96)")
q=q.replace("        out.append(S)\n","        if fine:   # steel stubs on the posts, a seam where the beam is joined\n            [rod(g,(s*x*k-.34*s*0,y-.20,z),(s*x*k,y-.34,z),.055,'satinsteel',7) for s in(-1,1) for y in(-.52,) for x,z in((9.16,1.1),(9.12,2.3),(9.08,4.35))]\n        out.append(S)\n")
t=t[:i]+q+t[j:]
# houses: worn windows, goods in the open shops, shutters, awnings, air conditioners
i=t.index('def officeblock('); j=t.index('GLOSS=dict('); j=t.rindex('# ------',0,t.index('def loft(')); q=t[i:j]
q=q.replace('units [side, place, height], hat height of a tiled slope above the wall"""','units [side, place, height], hang [side, place, height, 1 or 2 fans] of outdoor units, stock [side, from, to, kind, seed] of open rooms full of goods or shutters let down, both ends counted from the left and below 0 from the right, canopy [side, from, to, height, depth, cloth], pipes [side, place], old: thin grimy frames and dull blinds, hat height of a tiled slope above the wall"""')
q=q.replace("S=H.Scene(); g=S.g('b')\n","S=H.Scene(); g=S.g('b'); K=Shop(S)\n",1).replace("op=i in b_.get('glass',()) or i in b_.get('shop',())","op=i in b_.get('glass',()) or i in b_.get('shop',()) or i in [v[0] for v in b_.get('stock',())]")
q=q.replace("                bands=b_.get('bands',True)","""                for i_,x0,x1,kind,sd in b_.get('stock',()):
                    if i_!=i: continue
                    x1=x1 if x1>0 else L+x1; V=W@T((x0,0,0)); laneshop(g,V,x1-x0,low,fine,np.random.default_rng(sd),K,1.05,3.3) if kind=='goods' else (pane(g,W,x0,x1,0,low,'laneshade',y=.06),shutter(g,W,x0+.12,x1-.12,low-.05,fine),[bx(g,(x,-.03,low/2),(.24,.20,low),wall,W) for x in(x0,x1)])
                for i_,x0,x1,z,o_,cl in b_.get('canopy',()): i_==i and oldcanopy(g,W,x0,x1 if x1>0 else L+x1,z,fine,o_,o_*.36,cl,i+m_)
                for i_,f,z,two in b_.get('hang',()): i_==i and outunit(g,W,L*f,z,fine,two>1)
                for i_,f in b_.get('pipes',()): i_==i and rod(g,put_(W,(L*f,-.09,.1)),put_(W,(L*f,-.09,h-.2)),.05,trim,6 if fine else 3)
                bands=b_.get('bands',True)""")
q=q.replace("for j in range(m): longwindow(g,W,L*(j+.5)/m,low+sh*(k-.5)+.12,min(w,L-1.3),b_.get('tall',1.5),fine,r,b_.get('blind',.55),trim)","for j in range(m): (oldwindow if b_.get('old') else longwindow)(g,W,L*(j+.5)/m,low+sh*(k-.5)+.12,min(w,L-1.3),b_.get('tall',1.5),fine,r,b_.get('blind',.55),trim)")
q=q.replace("(.64,.34,h+.4),'wallpale',W)","(.64,.34,h+.4),b_.get('pier','wallpale'),W)").replace("        out.append(S)\n    return out[0],out[1],[]","        K.done(); out.append(S)\n    return out[0],out[1],[]")
t=t[:i]+q+t[j:]
sub("bikes=bikes,lanesheds=lanesheds)","bikes=bikes,lanesheds=lanesheds,roadshops=roadshops,mouth=mouth,mouthwires=mouthwires,roadside=roadside,winterrow=winterrow)")
open(p,'w').write(t)
# paints
p='parts.py'; t=open(p).read(); L="MATS+=['gateasphalt','tarpatch','stainwhite','stainpanel','sootframe','oldawning','tanawning','sootbrick','paintbrick','rustblind','oldshutter','dullvinyl','letterdark','mouthshade']   # south mouth of that market: cracked tar and darker mended places, white paint run with rust, stained walls, grimy window frames, tired awnings, dark brick and brick painted red, dull blinds, a shutter, plastic of a hood, raised letters, the dark under the roof\n"
k=[i for i,l in enumerate(t.split('\n')) if l.startswith('MATS+=')][-1]; l=t.split('\n'); l.insert(k+1,L.rstrip('\n')); open(p,'w').write('\n'.join(l))
p='pack.py'; t=open(p).read(); a="METRIC|={'bankgranite','towerglass','hotelglass','bronzeband','bronzegrid','whiteladder'}\n"; assert a in t; l=t.split('\n'); k=[i for i,x in enumerate(l) if x.startswith('METRIC|=')][-1]; l.insert(k+1,"METRIC|={'sootbrick','paintbrick','stainwhite'}"); open(p,'w').write('\n'.join(l))
