p='gwangjang.py'; s=open(p).read()
i=s.index("            for e in range(5 if fine else 1): bx(g,(x+h*.33+k.uniform"); j=s.index("\n",i)
s=s[:i]+"""            for e in range(5 if fine else 1):
                u=x+h*.33+k.uniform(-.04,.04); z=.16+.31*e if fine else .7; o=c(('ricewhite','kraftboard','kraftboard','packcream')); bx(g,(u,-.34,z),(h*.30,.46,.30 if fine else 1.4),o,W,k.random())
                if fine: pane(g,W,u-h*.15,u+h*.15,z+.118,z+.146,'agedpanel',y=-.574); pane(g,W,u-h*.10,u+h*.02,z-.07,z+.06,c(('packred','packgreen','packblue')),y=-.574); [pane(g,W,u+h*.045,u+h*.12,z+v,z+v+.022,'laverblack',y=-.574) for v in(.03,-.01,-.05)]"""+s[j:]
open(p,'w').write(s)
