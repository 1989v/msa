"""python merge-lane.py <lane> [--dry] : bring a lane's committed places into the main checkout: commits, baked folders, lit halls. Prints the sites to repack"""
import sys,os,subprocess,json,pickle,shutil,math,glob
lane=sys.argv[1]; dry='--dry' in sys.argv; B=os.path.expanduser('~/.cache/msa-diorama'); M=os.path.expanduser('~/IdeaProjects/msa-diorama'); D='portal-fe/scripts/diorama/'; T=B+'/tools'
g=lambda *a:subprocess.run(['git','-C',M,*a],capture_output=True,text=True)
base=open(f'{B}/lane-{lane}/base').read().strip(); names=g('diff','--name-only',base,f'lane/{lane}').stdout.split(); commits=g('rev-list',f'{base}..lane/{lane}').stdout.split()
print(len(commits),'commits;',len(names),'files'); stray=[n for n in names if not n.startswith((D,'docs/','portal-fe/src/pages/place/tour3d/diorama/')) or n.endswith(('packs.json','hours.json'))]
if stray: sys.exit(f'files outside the generators: {stray[:5]}')
t0=float(open(f'{B}/lane-{lane}/started').read()); W,L=f'{B}/work',f'{B}/work-{lane}'; tours=f'{M}/portal-fe/public/dioramas/tours/'
at={os.path.basename(p)[:-5]:json.load(open(p))['origin'] for p in glob.glob(tours+'*.json') if 'origin' in json.load(open(p))}
far=lambda p,q:math.hypot((p['lon']-q['lon'])*88800,(p['lat']-q['lat'])*110574)
show=lambda n:json.loads(g('show',f'lane/{lane}:{n}').stdout); regs=[]
for n in names:
    if n.startswith(D+'regions/') and not n.endswith('heritage.json'): d=show(n); regs+=d if isinstance(d,list) else [d]
own={os.path.basename(n)[:-5] for n in names if n.startswith(D+'sites/')}|{s for s,o in at.items() if any(far(o,r['origin'])<60 for r in regs)}
own={s for s in own if os.path.exists(f'{L}/{s}/site.pkl') and os.path.getmtime(f'{L}/{s}/site.pkl')>t0}; P=json.load(open(f'{M}/portal-fe/src/pages/place/tour3d/diorama/packs.json'))
near=sorted(s for s in P if s in at and s not in own and any(far(at[s],r['origin'])<700 for r in regs)); halls=set()
for s in own: halls|={n['id'] for n in pickle.load(open(f'{L}/{s}/site.pkl','rb'))['nodes']}
halls={h for h in halls if os.path.exists(f'{L}/near/{h}.pkl') and os.path.getmtime(f'{L}/near/{h}.pkl')>t0}; print('places',sorted(own),'\nhalls',len(halls),'\nneighbours to place again',near)
if dry: sys.exit()
if g('status','--porcelain').stdout.strip(): sys.exit('the main checkout has uncommitted changes')
at_=f'{B}/lane-main/attributes'; open(at_,'w').write(f'{D}regions/heritage.json merge=byname\n{D}landmarks.json merge=byid\n'); py=sys.executable
r=g('-c',f'core.attributesFile={at_}','-c',f'merge.byname.driver={py} {T}/merge3.py name %O %A %B','-c',f'merge.byid.driver={py} {T}/merge3.py id %O %A %B','cherry-pick',f'{base}..lane/{lane}'); print(r.stdout[-300:],r.stderr[-600:])
if r.returncode: sys.exit('cherry-pick stopped: resolve it by hand')
for s in own: shutil.copytree(f'{L}/{s}',f'{W}/{s}',dirs_exist_ok=True)
for h in halls: shutil.copy2(f'{L}/near/{h}.pkl',f'{W}/near/{h}.pkl')
print('PACK',*sorted(own)); print('PLACE',*near)
