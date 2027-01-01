import os
V=os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/src/pages/place/tour3d/diorama/surface.glsl.ts'); s=open(V).read(); a="  if(kd==5){ c=mix(c,c*.72,R01(n1.x,.35,.7));"; assert s.count(a)==1
s=s.replace(a,'''  if(kd==5&&uDeep>-1e8){ // black sand under a sea cliff, with a band of round stones where the swell breaks
    float px=max(fwidth(vP.x),fwidth(vP.y)), f=1.-R01(px,.10,.45), up=vP.z-uDeep+(n0.x-.5)*.9+(n1.x-.5)*.35; vec2 a=crowns(vP.xy*1.7+n1.xy*.25), b=crowns(vP.xy*4.3+7.3); bool big=a.x>.62*b.x-.02; float h=big?a.x:.62*b.x, k=big?a.y:b.y, on=smoothstep(.10,.34,up)*smoothstep(1.35,.85,up+.35*(k-.5)*f);
    vec3 d=c*.60*(.84+.30*n2.z)*mix(.55,1.,smoothstep(.1,1.5,up)), q=c*mix(vec3(1.),vec3(1.22,1.,.86),step(.55,fract(k*5.3)))*mix(.62,mix(.14,1.06,R01(h,.0,.42))*mix(.6,1.3,k),f); gH=h*.20*f*on+n2.z*.006; gHs=1.; gRough=mix(.95,.82,on); return mix(d,q,on); }
'''+a); open(V,'w').write(s)
