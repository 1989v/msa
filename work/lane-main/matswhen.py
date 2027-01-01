import subprocess,re,bisect,functools
R='~/IdeaProjects/msa-diorama'
@functools.lru_cache(None)
def mats(r):
    s=subprocess.run(['git','-C',R,'show',f'{r}:portal-fe/scripts/diorama/parts.py'],capture_output=True,text=True).stdout
    return tuple(x for m in re.finditer(r'^MATS[ \t]*(\+?)=[ \t]*(\[.*?\])',s,re.M|re.S) for x in eval(m[2]))
def history():
    """(time, list) every time the list in the release worktree became another one, by the log of its HEAD"""
    L=[l.split(' ',1) for l in subprocess.run(['git','-C',R,'reflog','show','--date=unix','--format=%H %gd'],capture_output=True,text=True).stdout.splitlines()]
    out=[]
    for h,d in reversed(L):
        t=int(re.search(r'\{(\d+)\}',d)[1]); m=mats(h)
        if m and (not out or out[-1][1]!=m): out.append((t,m))
    return out
if __name__=='__main__':
    import time
    p=None
    for t,m in history():
        k=None if p is None else next((i for i,(a,b) in enumerate(zip(p,m)) if a!=b),None); print(time.strftime('%m-%d %H:%M',time.localtime(t)),len(m),'' if k is None else f'reordered from {k}'); p=m
