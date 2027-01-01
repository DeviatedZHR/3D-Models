from pathlib import Path
exec(Path(__file__).with_name('sample.py').read_text('utf8').split('bones=set()')[0])
from mathutils.bvhtree import BVHTree
from mathutils import Vector,geometry
from mathutils import Matrix
j=json.loads((p/'rec.json').read_text());W=np.load(p/'rest.npz')
C=bpy.data.scenes.new("40 | Portable")
L={};B={};mats=set()
for i in ids:
 o=src(i);e=o.evaluated_get(dg);m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
 m.transform(e.matrix_world);m.update()
 q=bpy.data.objects.new('Game_%04d'%i,m);C.collection.objects.link(q)
 if len(m.vertices)!=j[str(i)][0]:raise RuntimeError((i,len(m.vertices),j[str(i)]))
 if i==538:print('hair attrs',[x.name for x in m.attributes],flush=True)
 for a in m.materials:
  if a:mats.add(a)
 L[i]=q
 # Per-object silhouette budget. No collapse on PMX garments or safety seams.
 ratio={10:.83,12:.48,538:.83,539:.21,559:.56,844:.77,848:.77,849:.94,850:.68,845:.5}.get(i, .185 if 612<=i<844 and i not in (727,728) else 1)
 if ratio<1:
  k=q.modifiers.new("Reduce","DECIMATE");k.ratio=ratio;k.use_collapse_triangulate=True
print('Objects',len(L),flush=True)
bpy.context.window.scene=C
dg=bpy.context.evaluated_depsgraph_get()
def raw(m):
 x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x);return x.reshape(-1,3)
P={};stash=[]
for i,q in L.items():
 u=q.data;x=W['x'+str(i)];diff=np.max(abs(x-raw(u)));assert diff<.0002,(i,diff)
 if q.modifiers:
  m=bpy.data.meshes.new_from_object(q.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
  tr=[tuple(t.vertices)for t in u.loop_triangles]
  tree=BVHTree.FromPolygons(x.tolist(),tr,all_triangles=True);I=[];wt=[]
  for z in m.vertices:
   near,no,k,dist=tree.find_nearest(z.co);t=tr[k]
   v=geometry.barycentric_transform(near,*[u.vertices[j].co for j in t],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
   I.append(t);wt.append(v[:])
  P[str(i)+'i']=np.array(I,'i');a=np.nan_to_num(np.clip(np.array(wt,'f'),0,1));a[a.sum(1)<.01,0]=1;a/=a.sum(1,keepdims=True);P[str(i)+'w']=a
  stash.append((q,m))
 else:m=u
 P[str(i)+'x']=raw(m);B[i]=(q.name,len(m.vertices),len(m.loop_triangles),[a.name if a else '' for a in m.materials],[x.name for x in m.uv_layers])
for o,m in stash:o.modifiers.clear();o.data=m
np.savez(p/'map.npz',**P)
print('tris',sum(z[2]for z in B.values()),flush=True)
(p/'mesh.json').write_text(json.dumps(B,ensure_ascii=False),'utf8')
# Keep only presentation lights and non-rig material controls.
keep=set()
def walk(tr):
 if tr in processed or not tr:return
 processed.add(tr)
 for n in tr.nodes:
  if n.type=='GROUP':walk(n.node_tree)
  if hasattr(n,'object') and n.object:keep.add(n.object)
 if tr.animation_data:
  for f in tr.animation_data.drivers:
   for var in f.driver.variables:
    for t in var.targets:
     if t.id and isinstance(t.id,bpy.types.Object):keep.add(t.id)
processed=set()
for m in mats:walk(m.node_tree)
keep.update(o for o in s.objects if o.type=='LIGHT' or o.name in ('37 · 表情与视线','37 · 头部光照基准','13 · Studio'))
print('keep',[(a.name,a.type,str(a.parent),[(k.type,str(getattr(k,'target',None))) for k in a.constraints])for a in keep],flush=True)
C.world=s.world
H={}
for o in keep:
 if o.type in ('ARMATURE','MESH'):continue
 H[o.name]=np.array(o.matrix_world).tolist()
 if o.parent or o.constraints:
  a=o.matrix_world.copy();o.parent=None;o.constraints.clear();o.matrix_world=a
 C.collection.objects.link(o)
(p/'helpers.json').write_text(json.dumps(H,ensure_ascii=False),'utf8')
for i in range(971,982):
 o=src(i);C.collection.objects.link(o)
for sc in list(bpy.data.scenes):
 if sc!=C:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True)
print('rig check',[o.name for o in bpy.data.objects if o.type=='ARMATURE'])
for m in sorted(mats,key=lambda x:x.name):
 tr=m.node_tree
 print('MAT',m.name,[(n.type,n.label)for n in tr.nodes if n.type in ('EMISSION','BSDF_PRINCIPLED','MIX_SHADER','OUTPUT_MATERIAL','TEX_IMAGE')][:5]if tr else [])
C.render.fps=24;C.view_settings.view_transform='Standard';C.view_settings.look='None'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'base.blend'),compress=True,relative_remap=False)
