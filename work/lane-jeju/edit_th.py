# run in scripts/diorama after lane/all is merged: registers the bamboo materials
import re
def sub(f,a,b,n=1):
    s=open(f).read()
    if b in s: return
    assert s.count(a)>=1,(f,a[:60],s.count(a)); open(f,'w').write(s.replace(a,b,n))
D='../../src/pages/place/tour3d/diorama/'; N="'bambooculm','bamboopole','bambooleaf'"
s=open('parts.py').read()
if 'bambooculm' not in s: i=s.index('I={n:i for i,n in enumerate(MATS)}'); open('parts.py','w').write(s[:i]+f"MATS+=[{N}]\n"+s[i:])
for f,a in(('land.py',"'pineneedle')]"),('place.py',"'pineneedle')]")): sub(f,a,"'pineneedle','bambooleaf')]")
p=open(D+'palette.ts').read()
if 'bambooculm' not in p:
    for head,add in((r'export const KIND[^{]*\{','bambooculm: 24, bamboopole: 24, bambooleaf: 36,'),(r'export const VARIANT[^{]*\{','bambooculm: 20, bamboopole: 21, bambooleaf: 8,'),(r'export const COLOUR[^{]*\{','bambooculm: [104, 124, 74], bamboopole: [196, 170, 122], bambooleaf: [92, 116, 52],')):
        m=re.search(head,p); p=p[:m.end()]+'\n  '+add+p[m.end():]
    open(D+'palette.ts','w').write(p)
G=D+'surface.glsl.ts'; s=open(G).read()
if 'joint of the culm' not in s:
    a="  if(kd==24&&vB.y>13.5){"; assert s.count(a)==1
    s=s.replace(a,'''  if(kd==24&&vB.y>19.5){ // bamboo: a pale ring over a dark line at every joint of the culm, a bloom of wax below it. Green and living, or the dry poles of a fence
    bool dry=vB.y>20.5; float gap=.27+.07*fract(r*5.7), z=vQ.y/gap+r*3., px=fwidth(vQ.y), f=fract(z)*gap, n=1.-R01(px,.012,.07), a=texture(uNz,vec2(vQ.x*2.1+r*5.,vQ.y*.07)).x, b=texture(uNz,vec2(vQ.x*7.+r*3.,vQ.y*.9)).y;
    if(dry) c*=mix(.72,1.14,r)*(.82+.36*a); else { c=mix(c*mix(.62,1.06,fract(r*3.1)),L(vec3(168.,160.,78.)),R01(fract(r*7.3),.80,.98)*.75); c=mix(c,L(vec3(150.,158.,136.)),R01(a,.50,.78)*.45); c*=.84+.30*b; }
    float ring=smoothstep(.000,.004,f)*(1.-smoothstep(.009,.014,f)), line=1.-smoothstep(.0,.006,min(f,gap-f)); c=mix(c,dry?L(vec3(214.,190.,140.)):L(vec3(178.,178.,146.)),ring*.75*n); c*=1.-.62*line*n; if(!dry) c=mix(c,L(vec3(186.,194.,180.)),(1.-smoothstep(.0,.055,gap-f))*.42*n); gH=(ring*.004-line*.003)*n; gHs=1.; gRough=dry?.55:.42; return c; }
'''+a,1)
    a="  if(kd==36&&vB.y>6.5){"; assert s.count(a)==1
    s=s.replace(a,'''  if(kd==36&&vB.y>7.5){ // spray of bamboo: narrow pointed blades that lean forward from a thin twig
    vec2 q=vec2(vQ.x,abs(vQ.y*2.-1.)*.42); float sd=vQ.y>.5?1.:0., px=max(fwidth(vQ.x),fwidth(vQ.y)*.84), sh=-1., rib=0.;
    for(int j=0;j<3;j++){ float an=.30+.30*float(j), s=(q.x-q.y/tan(an))*6.5+float(j)*.37+sd*.5, id=floor(s), h=h1(vec2(id+float(j)*31.+sd*7.,floor(r*53.))); if(s<0.||s>6.2) continue; float t=q.y/sin(an)/(.25+.17*h); if(t>1.) continue; float e=abs(fract(s)-.5+(h-.5)*.5)*sin(an)/6.5, w=.046*sqrt(t)*(1.-t)+px*.35; if(e<w&&h>sh){ sh=h; rib=e/w; } }
    if(sh>=0.&&h1(floor(vQ*vec2(19.,15.))+floor(r*61.))<.40*R01(px,.03,.12)) sh=-1.; bool twig=q.y<.006&&q.x<.95; if(sh<0.&&!twig) discard;
    c*=(.62+.62*r)*(.66+.62*max(sh,0.))*(.86+.22*rib); c=mix(c,L(vec3(170.,164.,84.)),step(.93,fract(r*23.+max(sh,0.)*5.))*.7); if(sh<0.) c=L(vec3(120.,122.,70.)); if(uSeason<.5) c*=vec3(1.10,1.04,.86); else if(uSeason>2.5) c*=vec3(1.02,.97,.84); if(uRef<.5) c*=vec3(1.10,1.10,.80); gRough=.62; return c*(.82+.36*n0.x); }
'''+a,1)
    open(G,'w').write(s)
s=open('pack.py').read().split('\n')
if not any('bambooculm' in l for l in s): k=max(i for i,l in enumerate(s) if l.startswith('METRIC|=')); s.insert(k+1,"METRIC|={'bambooculm','bamboopole','bambooleaf'}"); open('pack.py','w').write('\n'.join(s))
