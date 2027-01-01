import pickle,glob,sys,os,numpy as np
for W in sys.argv[1:]:
    out=[]
    for f in glob.glob(W+'/near/*.pkl'):
        try: d=pickle.load(open(f,'rb'))
        except Exception as e: continue
        a=0; dark=0
        for k,m in d['mesh'].items():
            p=m['p'].reshape(-1,3,3); n=m['n'].reshape(-1,3,3)[:,0]; s=(n[:,2]>.9)&(p[:,:,2].max(1)<-.8)
            if not s.any(): continue
            A=np.linalg.norm(np.cross(p[s,1]-p[s,0],p[s,2]-p[s,0]),axis=1)/2; v=m['vs'].reshape(-1,3)[s].max(1); a+=A.sum(); dark+=A[v<.01].sum()
        if dark>12: out.append((round(dark),round(a),os.path.basename(f)[:-4]))
    print(W.split('/')[-1],len(out)); [print('  ',*x) for x in sorted(out)[::-1][:60]]
