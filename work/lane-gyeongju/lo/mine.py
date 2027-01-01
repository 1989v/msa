"""landmarks.json for the commit: the committed file with only this lane's lines replaced, so that other lanes' rounded coordinates stay as they were"""
import subprocess,json
P='portal-fe/scripts/diorama/landmarks.json'; R='~/IdeaProjects/msa-diorama-gyeongju'; own=lambda l:any(f'"id": "{k}' in l for k in('isle-','lwp-','magic-island"'))
h=subprocess.run(['git','-C',R,'show',f'HEAD:{P}'],capture_output=True,text=True).stdout.rstrip('\n').split('\n'); w=open(f'{R}/{P}').read().split('\n'); M=[l.rstrip(',') for l in w if own(l)]; H=[l for l in h if not own(l)]; i=max(k for k,l in enumerate(H) if l.strip()==']'); H[i-1]=H[i-1].rstrip(',')+','; H[i:i]=[l+',' for l in M[:-1]]+[M[-1]]; t='\n'.join(H)+'\n'; json.loads(t)
b=subprocess.run(['git','-C',R,'hash-object','-w','--stdin'],input=t,capture_output=True,text=True).stdout.strip(); subprocess.run(['git','-C',R,'update-index','--cacheinfo',f'100644,{b},{P}'],check=True); print('lines',len(M))
