import sys; sys.path[:0]=['.']; sys.argv=['place.py','tour-1115613']; import place
def v(S,sp,sub,nodes,*a):
    for n in nodes:
        for q in('far','near'):
            if hasattr(n.get(q),'mesh'):
                for k,m in n[q].mesh.items():
                    if not len(m['p']): print('EMPTY',n['id'],n['name'],q,k,flush=True)
    raise SystemExit
place.views=v; s=open('place.py').read(); i=s.index("if __name__"); exec(compile(s[i:],'x','exec'),dict(place.__dict__,__name__='__main__'))
