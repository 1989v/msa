p='seorak.py'; s=open(p).read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
# ends of the wall closed, kept further below the land
R("ro,k=cKDTree(q).query(np.c_[X.ravel(),Y.ravel()]); v=((np.c_[X.ravel(),Y.ravel()]-q[k])*n_[k]).sum(1);","ro,k=cKDTree(q).query(np.c_[X.ravel(),Y.ravel()]); v=((np.c_[X.ravel(),Y.ravel()]-q[k])*n_[k]).sum(1); past=np.abs(((np.c_[X.ravel(),Y.ravel()]-q[k])*d[k]).sum(1))-4.;")
R("e=np.abs(o)-half; f=","e=np.maximum(np.abs(o)-half,np.repeat(past[i],n[2])[rows]+disp*.5); f=")
R("lambda P:P[:,2]>hz(P)-9,shade)","lambda P:P[:,2]>hz(P)-45,shade)")
R("rows=z_>np.repeat(land[i],n[2])-30","rows=z_>np.repeat(land[i],n[2])-60")
R("-rel.z0-170]","-rel.z0-190]")
R("T=top[K]+7.*G(1,np.c_[u,0*u,0*u],(34,1,1))*.5+4.*G(2,p,(15,15,60))","T=top[K]+5.*G(1,np.c_[u,0*u,0*u],(30,1,1))+6.*G(2,p,(15,15,70))")
# crags: ribs of rock that come up through the wood
a=s.index("        rib=G(3,q,(46,46,230))"); b=s.index("        F[i,j]=g.reshape(n,len(z))")
s=s[:a]+"""        lean=q+np.c_[.25*q[:,2],0*m,0*m]; rib=np.abs(G(3,lean,(50,50,260)))-.72; pil=np.abs(G(4,lean,(25,25,150)))-.72; gap=np.exp(-(G(5,lean,(60,60,320))/.10)**2); gp2=np.exp(-(G(6,lean,(28,28,180))/.10)**2); led=G(7,q+np.c_[0*m,0*m,.3*q[:,0]],(70,70,24))
        g[k]=f[k]+24.-24.*S01(m,.05,.30)-S01(m,.15,.85)*(5.+15.*rib+10.*pil+3.4*led+3.*G(8,q,(13,13,22))-15.*gap-8.*gp2)
"""+s[b:]
R("lambda P:P[:,2]>hz(P)-8,shade)","lambda P:P[:,2]>np.minimum(hz(P),zz(P))-22,shade)")
R("M=np.maximum(M,k*np.clip(1.5-1.0*np.hypot(u/a,v/b),0,1))","M=np.maximum(M,k*np.clip(1.6-1.0*np.hypot(u/a,v/b),0,1))")
R("S01(N[:,2],.44,.80)*(.72+.45*G(12,V,(30,30,30)))","S01(N[:,2],.30,.66)*(.80+.40*G(12,V,(26,26,26)))")
open(p,'w').write(s)
p='../../src/pages/place/tour3d/diorama/surface.glsl.ts'; s=open(p).read()
R("float j=max(max(seam(u,41.,22.,2.6,o+.11,px),seam(u,14.,9.,1.1,o+.47,px)*.80*R01(s.y*.4+m.y*.6,.36,.58))","float j=max(max(seam(u,41.,22.,4.4,o+.11,px),seam(u,14.,9.,2.1,o+.47,px)*.85*R01(s.y*.4+m.y*.6,.32,.54))")
R("mix(L(vec3(146.,137.,126.)),L(vec3(178.,152.,128.)),R01(a.x*.6+b.y*.4,.40,.62)),tone)","mix(L(vec3(126.,122.,115.)),L(vec3(160.,146.,130.)),R01(a.x*.6+b.y*.4,.44,.64)),tone)")
R("c*=F.x*(1.-.72*F.y*(1.-.5*fl))*(.84+.32*e.z);","c*=F.x*(1.-.80*F.y*(1.-.5*fl))*(.80+.40*e.z);")
# a wood of mixed age: the same crowns, ragged and uneven
R("float gy=fwidth(g.y),","bool wild=vB.y>7.5; if(wild){ vec4 j1=texture(uNz,vec2(th*41.,vP.z*.021)), j2=texture(uNz,vec2(th*173.,vP.z*.083)+.3); g+=(j1.xy-.5)*1.5+(j2.zw-.5)*.75; } float gy=fwidth(vP.z)/5.2+fwidth(d0)/24.,")
R("float t=1.-dot(e,e); if(t>0.","if(wild) e/=.62+.62*fract(h*13.7); float t=1.-dot(e,e); if(t>0.")
R("pn=clamp(R01(a.z*.55+b.y*.45,.50,.60)*.75+step(.86,id2)*n,0.,1.);","pn=clamp(R01(a.z*.55+b.y*.45,.50,.60)*.75+step(wild?.74:.86,id2)*n,0.,1.); if(wild) t=clamp(t*.7+(fract(id2*7.3)-.35)*.75*n,0.,1.25);")
R("c*=mix(.60,best<-8.?.16:(.26+.84*dome)*(.84+.30*o.y),n)*(.84+.32*d.x);","c*=mix(.60,best<-8.?(wild?.26:.16):wild?(.44+.62*dome)*(.84+.30*o.y)*(.78+.44*texture(uNz,vec2(th*420.,vP.z*.21)).z):(.26+.84*dome)*(.84+.30*o.y),n)*(.84+.32*d.x);")
open(p,'w').write(s)
p='../../src/pages/place/tour3d/diorama/palette.ts'; s=open(p).read(); import re
i=s.index('hillwood:'); print(re.findall(r'.{0,20}hillwood:.{0,40}',s))
s=re.sub(r'hillwood: 42,','hillwood: 42, wildwood: 42,',s,1); s=re.sub(r'(hillwood: (\[[^\]]+\]),)',r'\1 wildwood: \2,',s,1); R('scarp: 21, ','scarp: 21, wildwood: 9, '); R('scarp: [212, 198, 172]','scarp: [194, 181, 158]'); print(re.findall(r'wildwood[^,]*,',s)); open(p,'w').write(s)
p='parts.py'; s=open(p).read(); R("MATS+=['scarp']","MATS+=['scarp','wildwood']"); open(p,'w').write(s)
