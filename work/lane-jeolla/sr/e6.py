import sys,os; S=os.environ['S']; sys.path.insert(0,S+'/sr'); import numpy as np; from bcam import rays
def plane(Q,y=-2.5):
    out=[]
    for X,Y in Q: o,d=rays(np.array(470+X/3.4444),np.array(270+Y/3.4444)); t=(y-o[1])/d[1]; p=o+d*t; out.append((round(float(p[0])+.12,2),round(float(p[2]),2)))
    return out
A=plane([(545,360),(610,330),(660,345),(680,405),(700,440),(716,495),(700,532),(678,540),(655,502),(628,490),(612,512),(636,552),(608,582),(580,576),(558,550),(528,576)]); B=plane([(700,395),(740,438),(800,470),(790,495),(738,520),(742,548),(790,580),(812,602),(798,628),(762,652),(766,690),(792,704),(832,690),(872,660)]); print(A,B)
p='bigbuddha.py'; s=open(p).read()
def R(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# face
R("E((0,-1.70,12.68),(.52,.20,.22),.18);","E((0,-1.60,12.66),(.46,.20,.26),.25);"); R("(.31,.16,.088),.03,ry=-q*.16)","(.27,.15,.080),.03,ry=-q*.20)"); R("(.34,.17,.105),.04)","(.30,.15,.095),.04)")
i=s.index(" c.cutway(Y([(q*a,b) for a,b in spline([(.30,13.90)"); j=s.index("\n",i); s=s[:i]+s[j:]
R("E((q*.65,-1.33,13.86),(.50,.24,.34),.16,rz=q*.30)","E((q*.66,-1.30,13.88),(.54,.25,.40),.20,rz=q*.30)"); R("c.d[w]+=((.10*S01(zb-Z,-.01,.05)","c.d[w]+=((.085*S01(zb-Z,-.01,.06)")
R("c.loft([10.9,11.2,11.5,11.9],[1.14,1.06,1.0,.97],[1.05,.98,.95,.95],[-.25,-.30,-.38,-.45],0,.08,2.2)","c.loft([10.9,11.2,11.5,11.9],[1.30,1.17,1.09,1.03],[1.15,1.08,1.02,.98],[-.28,-.36,-.42,-.47],0,.08,2.2)"); R(".050*np.exp(-((z-q+.10*(y+.3))/.030)**2)",".034*np.exp(-((z-q+.06*(y+.3))/.026)**2)"); R("for q in(11.10,11.32,11.53)","for q in(11.16,11.36,11.56)")
# order of work on the body: legs, trunk with its robe, arms, hands, foot and fan
i=s.index("    # right arm with the hand over the shin"); j=s.index("    # cloth that falls in a fan"); arms=s[i:j]; s=s[:i]+s[j:]
i=s.index("    # cloth that falls in a fan"); j=s.index("    c.d[:]=np.maximum(c.d,(4.2-c.ax[2])"); fan=s[i:j]; s=s[:i]+s[j:]
i=s.index("    # sleeve: folds that fan out"); j=s.index("    # raised hems of the robe"); sleeve=s[i:j]; s=s[:i]+s[j:]
i=s.index("    # neck\n"); j=s.index("    return c\ndef face"); neck=s[i:j]; s=s[:i]+"@@"+s[j:]
k=arms.index("    # the right foot"); m=arms.index("E((.52,-2.80") if "E((.52,-2.80" in arms else arms.index("E((.55,-2.84"); hand=arms[m:k]; foot=arms[k:]; r1=arms[:m].rstrip().rstrip(';')+"\n"
s=s.replace("@@",neck+r1+sleeve+"    "+hand+foot+fan+"    c.d[:]=np.maximum(c.d,(4.2-c.ax[2]).reshape(1,1,-1))\n")
R("pl=an/.165+.9*np.sin(an*5+.6); f=pl-np.floor(pl)","pl=u*4.6+.35*np.sin(u*7+.8); f=np.where(u<.12,pl-np.floor(pl),1-(pl-np.floor(pl)))"); R("hw=.62+1.55*t**1.7","hw=.60+2.1*t**2.1")
R("*(1-S01(X+.55*(Z-7.),.55,1.05))","*(1-S01(X+.55*(Z-7.),.30,.80))"); R("*S01(Z,6.5,6.75)*(1-S01(X+","*S01(Z,6.85,7.05)*(1-S01(X+")
R("S01(Z,8.5,8.9)*(Z<11.3)","S01(Z,8.85,9.15)*(Z<11.3)")
R("m=S01(X,2.28,2.45)*S01(r,.55,1.0)","m=S01(X,2.28,2.45)*(1-S01(X,2.9,3.6))*S01(r,.55,1.0)")
i=s.index("    for P,a in(([(.42,9.3)"); j=s.index("    back=S01(y,-.1,.7)")
s=s[:i]+f"""    A={A}; B={B}
    for P,a in((B+[(1.95,7.4),(1.95,9.0),(1.55,9.9),(.75,9.6)],.16),(A+[(-.9,8.1),(-.75,8.5),(.1,9.3)],.07)): lift(a*S01(inside(P,X,Z),-.05,.05)*(Z>6.5))
    for P,r in((A[3:],.055),(B,.060)): P=spline(P,70); d_,_=near(P,X,Z); lift(.11*np.exp(-(d_/r)**2)-.10*np.exp(-((d_-.15)/.07)**2)*(inside(B+[(1.95,7.4),(1.95,9.0),(1.2,9.9)],X,Z)<0))
"""+s[j:]
open(p,'w').write(s)
