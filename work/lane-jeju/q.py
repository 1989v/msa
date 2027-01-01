import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); src=open(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py')).read(); exec(src[:src.index("put(sid,0,0")])
for i in range(0,len(f),6):
    if f[i,1]<60: print(i,f[i].round().tolist(),'fo',fo[i].round(1),'top',(top[i]-sea).round(1),'mt',mt[i].round(2),'hol',hol[i].round(1),'back',bk[i].round(0),[round(float(rel.at(*(f[i]+n[i]*k))-sea),1) for k in(0,5,13,22,35,50)])
