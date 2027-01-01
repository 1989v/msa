import json,subprocess,os
S=os.environ['S']; t=json.loads(subprocess.run(['python',S+'/sr/top.py'],capture_output=True,text=True).stdout.split('\n')[0])
west=[[-2010,2800,455],[-1950,2690,520]]; keep=[p for i,p in enumerate(t) if i%1==0][:-3]
P=[dict(kind='wall',crest=(west+keep)[::-1]),
 dict(kind='crags',box=[-1040,720,-1720,-820],patches=[[-330,-1060,130,150,0,1],[-185,-1060,95,110,0,1],[-225,-1245,80,60,-35,1],[170,-1060,110,120,0,.95],[40,-1160,70,60,0,1],[-585,-915,110,55,-20,.8],[-915,-1085,75,190,20,.85],[-860,-1420,110,100,0,1],[-510,-1430,90,170,0,.9],[-290,-1370,50,100,15,.8],[10,-1395,90,75,0,.85],[410,-1060,50,110,0,.8],[565,-1500,110,180,-25,.9],[605,-960,40,60,0,.8]],towers=[[36,-1158,26,34],[92,-1163,30,10],[-300,-1120,40,14]])]
p='sites/tour-125586.json'; s=json.load(open(p)); s['peaks']=P; s['ridges']='hillwood'; s['far_grid']=[361,84]; json.dump(s,open(p,'w'),ensure_ascii=False); print(len(P[0]['crest']))
