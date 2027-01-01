from pathlib import Path
import sys,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render52 import *
from textile import textile,trims
from mathutils import Matrix
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
src=R/'V51.2/Editable/game.blend';dest=D/'Blender/V52-基石少女.blend'
assert sha(src)==read(R/'V51.2/Editable/game-verify.json')['output_sha256']
assert sha(D/'Fit/fit-V52.npz')=='58958e711ee40ac50161d58f7547e4dcf3257431efa4e069a43b2c9a30999894'
Q=dict(np.load(D/'Fit/fit-V52.npz'));E=dict(np.load(R/'V51.2/Temp/fit-E2.npz'))
fs=np.load(R/'V51.1/Temp/tri.npz')
G={};inputs={};tally={};ms={}
for fn in ['inner','trims']:
 ar=dict(np.load(D/'Trim'/(fn+'.npz')))
 for key in ar:
  if key.endswith('_p'):
   k=key[:-2];n='V52.'+k
   inputs[n]={p:ar[k+'_'+p] for p in ('p','f','uv','source','m','target')}
   G[n]=ar[key]
def co(seq):
 a=np.zeros(len(seq)*3,'f');seq.foreach_get('co',a);return a.reshape(-1,3)
def verify(sc,targets):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 result={}
 for k,x in targets.items():
  ob=sc.objects[k].evaluated_get(dg);w=np.array(ob.matrix_world);cur=co(ob.data.vertices)@w[:3,:3].T+w[:3,3]
  result[k]=float(np.max(np.linalg.norm(x-cur,axis=1))*1000)
 print('Compare',len(result),sorted(result.items(),key=lambda t:-t[1])[:10],flush=True)
 assert max(result.values())<.001
 return result
def fixed_basis(sc):
 for name,q in Q.items():
  ob=sc.objects[name];mesh=ob.data
  blocks=mesh.shape_keys.key_blocks if mesh.shape_keys else None
  if blocks and 'V51.2 E2' in blocks:
   # Collapse the approved E2 mesh only. Preserve relative offsets of existing non-selector keys.
   delta=co(blocks['V51.2 E2'].data).astype(float)-co(blocks[0].data)+q.astype(float)-E[name]
   for k in ['V51.2 D1','V51.2 E1','V51.2 E2','V51.2 E3']:
    b=blocks[k];b.driver_remove('value');ob.shape_key_remove(b)
   base=co(blocks[0].data).astype(float)+delta
   for b in blocks:
    b.data.foreach_set('co',(co(b.data)+delta).astype('f').ravel())
   if blocks[0].name=='V51.2Basis':blocks[0].name='Basis'
   mesh.vertices.foreach_set('co',base.astype('f').ravel())
   mesh.shape_keys.update_tag();mesh.update();ob.update_tag()
  else:
   assert np.array_equal(q,E[name]),name
 for key in ('V512_Model','V51.2'):
  if key in sc:del sc[key]
 for text in list(B.texts):
  if 'V51.2' in text.name:B.texts.remove(text)
 sc.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
def bind(sc,t):
 cols={}
 buffers={}
 for name,f in inputs.items():
  q,polys=f['p'],f['f'];i=int(f['source']);support=sc.objects[f'Game_{i:04d}']
  if i not in cols:
   col=cols[i]=B.collections.new('V52 / '+{940:'外套嵌边与星饰',946:'内裙腰省与下摆',975:'贴身内搭罗纹'}[i])
   sc.collection.children.link(col)
  me=B.meshes.new(name);me.from_pydata(q.tolist(),[],polys.tolist());me.update()
  for mat in t:me.materials.append(mat)
  me.polygons.foreach_set('material_index',f['m'].astype('i').ravel())
  me.polygons.foreach_set('use_smooth',np.full(len(polys),'Point' not in name,'?'))
  uv=me.uv_layers.new(name='V52_Panel');uv.data.foreach_set('uv',f['uv'][polys.ravel()].astype('f').ravel())
  o=B.objects.new(name,me);cols[i].objects.link(o)
  links=f['target'];tri=fs[str(i).zfill(4)][links[:,0].astype('i')]
  if i not in buffers:
   w=np.zeros((len(support.data.vertices),len(support.vertex_groups)))
   for vert in support.data.vertices:
    for g in vert.groups:w[vert.index,g.group]=g.weight
   buffers[i]=w
  w=np.einsum('nki,nk->ni',buffers[i][tri],links[:,1:])
  assert w.min()>-1e-5 and np.max(abs(w.sum(1)-1.))<.00002
  ids=np.argsort(-w,axis=1)[:,:4];amount=np.maximum(0,np.take_along_axis(w,ids,axis=1));loss=1-amount.sum(1)
  amount/=amount.sum(1)[:,None]
  groups={int(j):o.vertex_groups.new(name=support.vertex_groups[int(j)].name)for j in np.unique(ids)}
  for v,(row,a) in enumerate(zip(ids,amount)):
   for j,m in zip(row,a):
    if m>1.e-8:groups[int(j)].add([v],float(m),'REPLACE')
  arm=o.modifiers.new('V52 · 衣片蒙皮','ARMATURE');arm.object=sc.objects['Keystone']
  o['source']=support.name;o['mapping']=name[4:]+'_target';o['V52']='表面贴合饰件 · 由衣片三角形插值骨重'
  ms[name]=dict(source=i,vertices=len(q),faces=len(polys),max_dropped_weight=round(float(max(loss)),7),weight_columns=4)
  tally[name+'_ids']=ids.astype('i');tally[name+'_weights']=amount.astype('f');tally[name+'_group_names']=np.array([x.name for x in support.vertex_groups])
 np.savez_compressed(D/'Mapping/trim-skin.npz',**tally)
def snap(sc):
 mat={}
 for k in Q:
  me=sc.objects[k].data;h=hashlib.sha256()
  for arr,field in [(me.loops,'vertex_index'),(me.polygons,'loop_start')]:
   v=np.empty(len(arr),'i');arr.foreach_get(field,v);h.update(v.tobytes())
  for uv in me.uv_layers:
   if uv.name.startswith('V52_'):continue
   a=np.empty(2*len(me.loops),'f');uv.data.foreach_get('uv',a);h.update(a.tobytes())
  for v in me.vertices:h.update(repr([(i.group,i.weight)for i in v.groups]).encode())
  mat[k]=h.hexdigest()
 mat['bones']=hashlib.sha256(repr([(b.name,b.parent.name if b.parent else None,[list(a) for a in b.matrix_local])for b in sc.objects['Keystone'].data.bones]).encode()).hexdigest()
 return mat
sc=scene_open(src,True);base=snap(sc);verify(sc,E)
fixed_basis(sc)
verify(sc,Q)
extra=textile(sc,Q);bind(sc,trims());studio(sc);sc.cycles.device='CPU'
sc.name='V52 · 基石少女 / E2'
sc['V52']='E2 身材已固化。原服装 UV 和蒙皮保留。新增衣片按支撑面插值，首帧静置核验。动作需另标。'
txt=B.texts.new('00 V52 · 阅读')
txt.write('V52 · 服装重建 / E2 自然舒展。三组 V52 集合内可单独关闭外套贴边、内裙压线与内搭罗纹。原型 · 宁嗲我叫那路多。\n')
txt.write('服装保留原着色节点和 UV。V52_Thread 是独立纹样坐标，RGB 分别控制压暗、丝线和亮线。首帧选型，未重算物理，勿用旧缓存。')
for scr in B.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.overlay.show_overlays=False
   space.shading.type='SOLID';space.shading.light='STUDIO';space.shading.color_type='MATERIAL'
   rv=space.region_3d;rv.view_rotation=Matrix.Rotation(math.pi/2,4,'X').to_quaternion()
   rv.view_location=(0,0,.89);rv.view_distance=2.42;rv.view_perspective='ORTHO'
bpy.context.view_layer.update();verify(sc,{**Q,**G})
assert snap(sc)==base
if dest.exists():
 assert sha(dest)==read(D/'Audit/build.json')['sha256']
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
sc=scene_open(dest);assert snap(sc)==base
r=verify(sc,{**Q,**G});tex={im.name:list(im.size) for im in B.images if im.packed_file}
assert len(tex)>=7
assert all(o.name not in sc.objects or not o.name.startswith('Ref.')for o in B.objects)
log=dict(source_sha=sha(src),sha256=sha(dest),base_hash=base,static_error_mm=r,added_uv=extra,original_topology_uv_weights_and_rest_bones_unchanged=True,extras=ms,packed=tex,body_E2_equal=bool(np.array_equal(Q['Game_0972'],E['Game_0972'])))
write(D/'Audit/build.json',log)
print('READY',log['sha256'],len(r),tex,flush=True)
if 'proof' in sys.argv:
 gpu(sc)
 for a,z in [(0,False),(35,True),(180,True),(0,True)]:
  camera(sc,a,1,z);shot(sc,'test-'+('z' if z else '')+str(a),True)

