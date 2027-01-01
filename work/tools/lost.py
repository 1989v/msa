"""python lost.py [rev] : after a merge, lists the registered names that either parent had and the result no longer has.
rev: the merge commit whose parents are compared (default: the last merge on this branch). The result is the working tree, or the commit itself with --at-rev.
Exit 1 when something is missing."""
import re,subprocess,sys,json,os
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
os.chdir(g('rev-parse','--show-toplevel').strip()); D='portal-fe/scripts/diorama/'; V='portal-fe/src/pages/place/tour3d/diorama/'
a=[x for x in sys.argv[1:] if x[:2]!='--']; m=a[0] if a else g('rev-list','--merges','-1','HEAD').strip(); at='--at-rev' in sys.argv
quoted=lambda t,pat:{n for b in re.findall(pat,t,re.S) for n in re.findall(r"'([\w]+)'",b)}
def table(t,n):
    i=t.index('export const '+n); return set(re.findall(r'(\w+): ',t[t.index('{',i):t.index('}',i)]))
LOOK=[('makers',D+'landmarks.py',lambda t:set(re.findall(r"^more\('(\w+)'\)",t,re.M))),('packed in metres',D+'pack.py',lambda t:quoted(t,r'METRIC\|?=\{([^}]*)\}')),('materials',D+'parts.py',lambda t:quoted(t,r'MATS\+?=\[([^\]]*)\]')),
 ('leaves',D+'place.py',lambda t:quoted(t,r'LEAFY=\[I\[k\] for k in\(([^)]*)\)')),('landmarks',D+'landmarks.json',lambda t:{x['id'] for x in json.loads(t)}),('labels',V+'parts.json',lambda t:set(json.loads(t))),
 ('kinds',V+'palette.ts',lambda t:table(t,'KIND')),('variants',V+'palette.ts',lambda t:table(t,'VARIANT')),('shader functions',V+'surface.glsl.ts',lambda t:set(re.findall(r'^(?:vec\d|float|void|bool|mat\d) (\w+)\(',t,re.M))),('readme rows',D+'README.md',lambda t:set(re.findall(r'^\| `([^`|]+)`',t,re.M)))]
P=g('rev-list','--parents','-1',m).split()[1:]; B=g('merge-base',*P).strip(); bad=0   # what one side took out on purpose is not missed
for n,f,r in LOOK:
    try: now=r(g('show',f'{m}:{f}') if at else open(f).read()); own=[r(g('show',f'{p}:{f}')) for p in P]; old=r(g('show',f'{B}:{f}')); had={x for i,o in enumerate(own) for x in o if not (x in old and any(x not in q for j,q in enumerate(own) if j!=i))}
    except Exception as e: print('cannot read',n,f,repr(e)[:120]); bad=1; continue
    if not now: print('found nothing to compare:',n); bad=1
    l=sorted(had-now); bad|=bool(l); print(f'{n}: {len(now)}'+(f'  MISSING {l}' if l else ''))
sys.exit(int(bool(bad)))
