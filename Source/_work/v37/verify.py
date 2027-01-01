from pathlib import Path
import bpy,json,numpy as np,hashlib,csv,sys
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
def openfile(f):
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
 return s
def P(ob):
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',X.ravel())
 R=np.array(e.matrix_world);return 1000*(X@R[:3,:3].T+R[:3,3])
def sha(x):return hashlib.sha256(x).hexdigest()
def stamps(s):
 rig={}
 for name in ['RIG_FEMEND','RIG_FEMEND_HEAD']:
  r=s.objects[name];rig[name]=(len(r.data.bones),sha(str([(b.name,b.parent and b.parent.name,[tuple(a)for a in b.matrix_local],b.use_deform)for b in r.data.bones]).encode()))
 m={}
 for ob in s.objects:
  if ob.type!='MESH' or ob.hide_render:continue
  me=ob.data
  def arr(t,k,u,d):
   x=np.empty(len(t)*u,dtype=d);t.foreach_get(k,x);return x.tobytes()
  D=hashlib.sha256(arr(me.vertices,'co',3,'f')+arr(me.loops,'vertex_index',1,'i'))
  for layer in me.uv_layers:D.update(arr(layer.data,'uv',2,'f'))
  D.update(str([g.name for g in ob.vertex_groups]).encode())
  for ver in me.vertices:
   if len(ver.groups):D.update(str((ver.index,[(m.group,m.weight) for m in ver.groups])).encode())
  D.update(str([(q.name,q.type,q.show_render,q.show_viewport) for q in ob.modifiers]).encode())
  if not ob.name.startswith('S_actor_endminf_face'):
   D.update(arr(me.polygons,'material_index',1,'i'));D.update(str([m.name for m in ob.material_slots]).encode())
  m[ob.name]=D.hexdigest()
 return dict(rigs=rig,meshes=m,others={q.name:len(q.objects) for q in bpy.data.scenes if s!=q},images={q.name:sha(q.packed_file.data) for q in bpy.data.images if q.packed_file})
def sample(s,seq):
 return {n:P(s.objects[n]) for n in seq}
s=openfile(p.parent/'v36/master.blend');s.frame_set(1)
base=stamps(s);pmx=sorted([n for n in base['meshes'] if n.startswith('31 · ')])
parts=pmx+['手掌与前臂.L','手掌与前臂.R','视频补件 · 白色三角肩章','35 · 肩缝 · 肩袖与开襟内侧衔接']
samp={}
for i in (1,109,161,169,385):
 s.frame_set(i);samp[i]=sample(s,parts)
s=openfile(p/'master.blend');s.frame_set(401);cur=stamps(s)
diff={k:[a for a in set(base[k])|set(cur[k]) if base[k].get(a)!=cur[k].get(a)]for k in cur}
print('BASE',len(cur['meshes']),diff,len(pmx),flush=True)
def compare(a,b):
 return {n:float(np.linalg.norm(a[n]-b[n],axis=1).max())for n in a}
test={}
for i in (1,109,161,169,385,401,664):
 s.frame_set(i);test[i]=compare(samp.get(i,samp[1]),sample(s,parts));print('BODY',i,max(test[i].values()),flush=True)
s.frame_set(401);ctrl=s.objects['37 · 表情与视线'];face=s.objects['S_actor_endminf_face_01_lod0']
face.modifiers[-1].levels=face.modifiers[-1].render_levels;bpy.context.view_layer.update()
me=face.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
T=np.empty((len(me.loop_triangles),3),'i');M=np.empty(len(T),'i')
me.loop_triangles.foreach_get('vertices',T.ravel());me.loop_triangles.foreach_get('material_index',M)
X=P(face);bands=[]
for i in [0,1,6]:
 fs=T[M==i];q=X[fs]
 F=fs[((np.abs(q[:,:,0])<78)&(q[:,:,1]<-18)&(q[:,:,2]>1474)&(q[:,:,2]<1538)).all(axis=1)]
 ix,inv=np.unique(F.ravel(),return_inverse=True);bands.append((ix,inv.reshape(-1,3).tolist()))
def tree(A,item):
 ix,F=item;return BVHTree.FromPolygons(A[ix].tolist(),F,all_triangles=True)
K=face.data.shape_keys.key_blocks
pr='gazeX gazeY blink joy smile surprise puzzled focus aa ee oh HeadLightX HeadLightY HeadLightZ'.split()
stats=[]
H=s.objects['37 · 头部光照基准'];L=s.objects['主光 · 天光'];r=s.objects['RIG_FEMEND']
for i in range(401,665):
 s.frame_set(i);dg=bpy.context.evaluated_depsgraph_get();A=P(face)
 assert np.isfinite(A).all()
 tr=[tree(A,f) for f in bands]
 pairs=[len(tr[k].overlap(tr[j]))for k,j in [(0,1),(0,2),(1,2)]]
 lh=np.array([ctrl['HeadLight'+k] for k in 'XYZ'])
 world=np.array(H.matrix_world);actual=np.array(L.matrix_world)[:3,2]
 comp=world[:3,:3].T@actual;comp/=np.linalg.norm(comp)
 e=float(np.linalg.norm(lh-comp))
 iris=(A[bands[1][0]]-world[:3,3]*1000)@np.linalg.inv(world[:3,:3]).T
 xc=np.mean(iris,axis=0)
 row=dict(frame=i,**{k:round(ctrl[k],6) for k in pr},lid=float(K['26 · 自然眨眼'].value),happy_lid=float(K['13 · 眨眼'].value),irisX_mm=xc[0],irisZ_mm=xc[2],light_error=e,skin_iris=pairs[0],skin_white=pairs[1],iris_white=pairs[2],rotation_deg=float(np.degrees(H.matrix_world.to_quaternion().angle)))
 stats.append(row)
 if i%30==0 or sum(pairs)>0:print('FRAME',i,pairs,round(e,6),lh.round(3),xc.round(3),flush=True)
 if i==401:initial=A.copy()
delta=np.linalg.norm(A-initial,axis=1)
with (p/'performance.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.DictWriter(f,fieldnames=stats[0]);w.writeheader();w.writerows(stats)
ids=[ctrl,face.data.shape_keys,s.objects['RIG_FEMEND_HEAD'],bpy.data.node_groups['37 · 头部光向'],bpy.data.node_groups['37 · 琉璃与琥珀 · 睑影与镜点']]
bad=[(q.name,d.data_path)for q in ids if q.animation_data for d in q.animation_data.drivers if not d.is_valid or not d.driver.is_valid]
totals={k:sum(x[k]for x in stats)for k in ['skin_iris','skin_white','iris_white']}
summary=dict(sha256=sha((p/'master.blend').read_bytes()),v36=sha((p.parent/'v36/master.blend').read_bytes()),diff=diff,cur=cur,n_pmx=len(pmx),world_mm=test,frames=len(stats),face_reset_max_mm=float(delta.max()),face_reset_mean_mm=float(delta.mean()),invalid_drivers=bad,BVH_triangles=[len(a[1])for a in bands],pairs=totals,max_light_error=max(x['light_error']for x in stats),pose_range_deg=max(x['rotation_deg']for x in stats),external=[q.filepath for q in bpy.data.images if q.source=='FILE' and not q.packed_file],libraries=[q.name for q in bpy.data.libraries])
(p/'qa.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
print('RESULT',{k:q for k,q in summary.items() if k not in ['cur','world_mm']},flush=True)
bpy.ops.file.report_missing_files()
