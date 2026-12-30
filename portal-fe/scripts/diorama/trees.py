"""Pictures of scanned trees from 64 directions of the upper half sphere: python trees.py <folder of models> <out folder> [name…]

Models: Poly Haven (CC0). Each tree becomes two images with 8 x 8 views (hemi-octahedral grid):
<name>.png   colour darkened by the crown's own occlusion, alpha = coverage
<name>-n.png normal east, normal north, distance in front of the centre plane (all 0..1)
'-bare' versions are the same trees without leaves. trees.json holds the size of each tree in units of its height."""
import sys, os, json, numpy as np, bpy, mathutils
import cv2
N=8; PX=256; HERE=os.path.dirname(os.path.abspath(__file__))
# file, model, stretch sideways, share of the trunk below ground, turned copies grown together (a fuller, rounder crown)
TREES=dict(zelkova=('tree_small_02',['tree_small_02_LOD1'],(1.,1.),.30,((0,1.),(125,.94),(240,.97))),pagoda=('jacaranda_tree',['jacaranda_tree_LOD1'],(.74,.84),.03,((0,1.),(95,.93))),plum=('island_tree_01',['island_tree_01_LOD1'],(1.,1.),.12,((0,1.),(150,.9))),pine=('pine_tree_01',['pine_tree_01_b_LOD1'],(1.25,1.25),.16,((0,1.),(130,.9))))
def direction(i,j,n=N):
    x,y=i/(n-1)*2-1,j/(n-1)*2-1; p=np.array([(x+y)/2,(x-y)/2]); d=np.array([p[0],p[1],1-np.abs(p).sum()]); return d/np.linalg.norm(d)
def basis(d): u=np.cross((0,0,1.),d); u/=np.linalg.norm(u); return u,np.cross(d,u)
def shader(mat,kind,leaf,h,centre,radius):
    """replaces the surface by plain light carrying what is measured; the cut-out of the leaf picture stays"""
    T=mat.node_tree; img=lambda *k:next((n for n in T.nodes if n.type=='TEX_IMAGE' and n.image and any(s in n.image.filepath for s in k)),None); out=next(n for n in T.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); new=T.nodes.new; col=img('_diff_') ; al=img('_alpha_'); em=new('ShaderNodeEmission'); L=T.links.new
    for n in T.nodes:
        if n.type=='TEX_IMAGE' and n.image: n.image.filepath=mat['folder']+'/textures/'+os.path.basename(n.image.filepath.replace('\\','/'))
    if kind=='colour':
        ao=new('ShaderNodeAmbientOcclusion'); ao.samples=6; ao.inputs['Distance'].default_value=h*.22; mr=new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.30; mr.inputs['To Max'].default_value=1.12; L(ao.outputs['AO'],mr.inputs['Value']); mx=new('ShaderNodeVectorMath'); mx.operation='SCALE'; L(col.outputs['Color'],mx.inputs[0]); L(mr.outputs[0],mx.inputs['Scale']); L(mx.outputs[0],em.inputs['Color'])
    else:
        g=new('ShaderNodeNewGeometry'); P=new('ShaderNodeVectorMath'); P.operation='SUBTRACT'; L(g.outputs['Position'],P.inputs[0]); P.inputs[1].default_value=centre
        # the leaf's own side is mixed with the direction out of the crown, so a crown reads as a volume
        o=new('ShaderNodeVectorMath'); o.operation='NORMALIZE'; L(P.outputs[0],o.inputs[0]); s=new('ShaderNodeVectorMath'); s.operation='SCALE'; L(o.outputs[0],s.inputs[0]); s.inputs['Scale'].default_value=.85 if leaf else .0; a=new('ShaderNodeVectorMath'); a.operation='ADD'; L(g.outputs['Normal'],a.inputs[0]); L(s.outputs[0],a.inputs[1]); nn=new('ShaderNodeVectorMath'); nn.operation='NORMALIZE'; L(a.outputs[0],nn.inputs[0]); sx=new('ShaderNodeSeparateXYZ'); L(nn.outputs[0],sx.inputs[0]); dp=new('ShaderNodeVectorMath'); dp.operation='DOT_PRODUCT'; dp.name='toward'; L(P.outputs[0],dp.inputs[0]); cb=new('ShaderNodeCombineXYZ')
        for k,(src,scale) in enumerate(((sx.outputs[0],.5),(sx.outputs[1],.5),(dp.outputs['Value'],.5/radius))): m=new('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; L(src,m.inputs[0]); m.inputs[1].default_value=scale; m.inputs[2].default_value=.5; L(m.outputs[0],cb.inputs[k])
        L(cb.outputs[0],em.inputs['Color'])
    if al: t=new('ShaderNodeBsdfTransparent'); mix=new('ShaderNodeMixShader'); th=new('ShaderNodeMath'); th.operation='GREATER_THAN'; th.inputs[1].default_value=.4; L(al.outputs['Color'],th.inputs[0]); L(th.outputs[0],mix.inputs['Fac']); L(t.outputs[0],mix.inputs[1]); L(em.outputs[0],mix.inputs[2]); L(mix.outputs[0],out.inputs['Surface'])
    else: L(em.outputs[0],out.inputs['Surface'])
    for l in list(out.inputs['Displacement'].links): T.links.remove(l)
def read(f):
    im=bpy.data.images.load(f); a=np.empty(PX*PX*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(PX,PX,4)[::-1]
def load(folder,name,want,wide):
    with bpy.data.libraries.load(f'{folder}/{name}/{name}.blend',link=False) as (a,b): b.objects=[o for o in a.objects if want is None or o in want]
    obs=[o for o in b.objects if o and o.type=='MESH']
    if want is None:
        for o in obs: print(name,o.name,[round(v,2) for v in o.dimensions],len(o.data.polygons),[m.type for m in o.modifiers])
    return obs
def fill(rgb,a):
    """spreads colour past the outline so that smaller versions of the picture keep it"""
    w=a.copy(); c=rgb*a[...,None]; L=[(c,w)]
    while min(c.shape[:2])>1: c=cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); w=cv2.resize(w,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); L.append((c,w))
    p=L[-1][0]/np.maximum(L[-1][1],1e-6)[...,None]
    for c,w in L[-2::-1]: up=cv2.resize(p,(w.shape[1],w.shape[0]),interpolation=cv2.INTER_LINEAR); k=np.clip(w*4,0,1)[...,None]; p=c/np.maximum(w,1e-6)[...,None]*k+up*(1-k)
    return p
def main(folder,out,names):
    os.makedirs(out,exist_ok=True); meta=json.load(open(out+'/trees.json')) if os.path.exists(out+'/trees.json') else {}
    for nm in names:
        src,want,wide,sunk,copies=TREES[nm]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; obs=load(folder,src,want,wide)
        for o in obs: sc.collection.objects.link(o); o.location=(0,0,0); o.hide_render=False
        o=obs[0]; me=o.data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); h=co[:,2].max(); top=co[co[:,2]>h*.45]; c2=(np.percentile(top[:,:2],1,0)+np.percentile(top[:,:2],99,0))/2; foot=np.median(co[np.abs(co[:,2]-max(sunk,.03)*h)<.03*h][:,:2],0); mid=np.r_[foot*.65+c2*.35,sunk*h]; co=(co-mid)*[wide[0],wide[1],1]; me.vertices.foreach_set('co',co.ravel()); me.update(); grow(me,copies); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); h=float(co[:,2].max()); r=float(np.linalg.norm(co-[0,0,h/2],axis=1).max()); half=float(np.hypot(co[:,0],co[:,1]).max())*1.01; centre=(0,0,h/2)
        meta[nm]=dict(r=round(r/h,4),half=round(half/h,4)); print(nm,'height',round(h,2),'radius',round(r,2),'half',round(half,2),len(me.polygons),flush=True)
        slot=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',slot)
        for i in [i for i,m in enumerate(me.materials) if m is None][::-1]: assert not (slot==i).any(),(nm,'faces without a material',i); me.materials.pop(index=i)
        for m in me.materials: m['folder']=f'{folder}/{src}'
        ls=[('leav' in m.name or 'twig' in m.name) for m in me.materials]; mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); print([(m.name,int((mi==i).sum())) for i,m in enumerate(me.materials)])
        sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.cycles.transparent_max_bounces=48; sc.cycles.max_bounces=0; sc.render.use_persistent_data=True; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=PX; sc.render.pixel_aspect_x=1; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='32'; sc.cycles.pixel_filter_type='BOX'; sc.cycles.filter_width=1.
        sc.world=bpy.data.worlds.new('w'); sc.world.light_settings.distance=h*.22; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); cam.data.type='ORTHO'; cam.data.ortho_scale=2*r; cam.data.clip_end=6*r; sc.collection.objects.link(cam); sc.camera=cam; plain=[m.copy() for m in me.materials]
        for bare in((0,1) if nm!='pine' else (0,)):
            if bare: # drop leaves for the winter picture
                import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b,geom=[f for f in b.faces if ls[f.material_index]],context='FACES'); b.to_mesh(me); b.free()
            pic={}
            for kind in('colour','shape'):
                mats=[m.copy() for m in plain]; [shader(m,kind,l,h,centre,r) for m,l in zip(mats,ls)]; [me.materials.__setitem__(i,m) for i,m in enumerate(mats)]; big=np.zeros((N*PX,N*PX,4),np.float32)
                for j in range(N):
                    for i in range(N):
                        d=direction(i,j); u,v=basis(d); M=np.eye(4); M[:3,0]=u; M[:3,1]=v; M[:3,2]=d; M[:3,3]=np.array(centre)+d*2.5*r; cam.matrix_world=mathutils.Matrix(M.tolist()); tall=min(r,half*d[2]+h/2*(1-d[2]**2)**.5); cam.data.ortho_scale=2*max(half,tall); sc.render.resolution_x,sc.render.resolution_y=PX,PX; ax,ay=(1.,tall/half) if half>=tall else (half/tall,1.); sc.render.pixel_aspect_x,sc.render.pixel_aspect_y=max(1.,ax/ay),max(1.,ay/ax)
                        for m in mats:
                            q=m.node_tree.nodes.get('toward')
                            if q: q.inputs[1].default_value=tuple(d)
                        f=f'{out}/_{nm}.exr'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); big[(N-1-j)*PX:(N-j)*PX,i*PX:(i+1)*PX]=read(f)
                pic[kind]=big; print(nm,bare,kind,flush=True)
            os.remove(f); A=np.clip(pic['colour'][...,3],0,1); un=lambda p:p[...,:3]/np.maximum(p[...,3:],1e-4); C=fill(un(pic['colour']),A); S_=fill(un(pic['shape']),np.clip(pic['shape'][...,3],0,1)); enc=lambda c:np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055); t=nm+('-bare' if bare else ''); w8=lambda x:np.clip(x*255+.5,0,255).astype(np.uint8)
            cv2.imwrite(f'{out}/{t}.png',np.dstack([w8(enc(C))[...,::-1],w8(A)])); cv2.imwrite(f'{out}/{t}-n.png',w8(S_)[...,::-1]); print(t,'cover',round(float(A.mean()),3),flush=True)
        json.dump(meta,open(out+'/trees.json','w'),indent=1)
def grow(me,copies):
    import bmesh; b=bmesh.new(); b.from_mesh(me); g=b.verts[:]+b.edges[:]+b.faces[:]; new=[bmesh.ops.duplicate(b,geom=g)['geom'] for _ in copies[1:]]
    for (a,s),q in zip(copies[1:],new):
        c,n=np.cos(np.radians(a))*s,np.sin(np.radians(a))*s
        for v in q:
            if isinstance(v,bmesh.types.BMVert): x,y,z=v.co; v.co=(x*c-y*n,x*n+y*c,z*s)
    bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<-.02],context='VERTS'); b.to_mesh(me); b.free(); me.update()
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3:] or list(TREES))
