import os
p=os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py'); s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("view=[-235,-585,sea+111,-235+268*np.sin(np.radians(27)),-585+268*np.cos(np.radians(27)),sea]","view=[-239,-605,sea+123,-239+300*np.sin(np.radians(23.6)),-605+300*np.cos(np.radians(23.6)),sea]")
one("band=lambda","""TOP=lambda g:np.array((g if g.geom_type=='Polygon' else max(g.geoms,key=lambda v:v.area)).exterior.coords).round(1).tolist()
COPSE=[[TOP(Polygon([a['ring'] for a in json.load(open(os.path.expanduser('~/.cache/msa-diorama/osmx/tour-127336.json')))['areas'] if a['osm']=='way/1172133453'][0]).buffer(0).intersection(hull.buffer(-7.))),950,.17,'broadleaved',9],[TOP(Polygon(np.r_[(f+n*(fo+2)[:,None])[84:142],(f+n*(fo+42)[:,None])[84:142][::-1]]).buffer(0)),420,.18,'broadleaved',9]]   # low growth on the two headlands
band=lambda""")
one("'broadleaved',1.5]],","'broadleaved',1.5]]+COPSE,")
open(p,'w').write(s)
