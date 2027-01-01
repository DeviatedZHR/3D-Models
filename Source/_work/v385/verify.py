import sys,bpy,json,math,hashlib,numpy as np,runpy,os
from mathutils import Vector,Matrix,Euler,Quaternion
from math import radians as d,sin,cos
from mathutils.bvhtree import BVHTree
from pathlib import Path
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1);return s
def at(i):
 s.frame_set(i);bpy.context.view_layer.update()
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def save(n,D):(v/(n+'.json')).write_text(json.dumps(D,ensure_ascii=False,indent=1,default=float),'utf8')
def mod(n):return runpy.run_path(str(v/(n+'.py')))
def digest(s):
 h=lambda b:hashlib.sha256(b).hexdigest()
 d={}
 for o in s.objects:
  if not o.name.startswith('31 · '):continue
  m=o.data;a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
  cols=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',cols)
  tex=[]
  for t in m.uv_layers:
   l=np.empty((len(m.loops),2),'f');t.data.foreach_get('uv',l.ravel());tex.append(h(l.tobytes()))
  d[o.name]=[len(m.vertices),len(m.polygons),h(a.tobytes()),tex,h(cols.tobytes()),[t.name for t in m.materials]]
 return dict(pieces=d,images={i.name:h(i.packed_file.data)for i in bpy.data.images if i.packed_file},source={t.name:h(t.as_string().encode('utf8'))for t in bpy.data.texts if t.name.startswith('31W')})


s=load(v/(args[0]+'.blend'))
at(701);O=s.objects
def stats(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return len(o.data.vertices),len(e.data.vertices)
names=['银发 · 11 主体','银发 · 11 额角','S_actor_endminf_face','肩颈 · 挂领','31 · 立领与','31 · 肩部翻领','31 · 连肩长袖.L','31 · 连肩长袖.R','35 · 肩缝','视频补件 · 白色三角肩章','31 · 肩袖吊扣.R','眼睫 · 13 .R','眼睫 · 13 .L']
obj=[sel(x)for x in names]
old=json.loads((v/'v38accept.json').read_text('utf8'));base=old['sha']['v38']
res={'names':[o.name for o in obj],'objects':{o.name:stats(o)for o in obj},'same_pmx':base==digest(s),'bones':{o.name:len(o.data.bones) for o in s.objects if o.type=='ARMATURE'},'armature_on':sum(any(m.type=='ARMATURE'and m.show_render and m.show_viewport for m in o.modifiers)for o in O if o.name.startswith('31 · '))}
print('INIT',res,flush=True)
def tri(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 t=e.data.loop_triangles;A=np.empty((len(t),3),'i');t.foreach_get('vertices',A.ravel());return A
at(701);F=[tri(o)for o in obj]
A=[P(o) for o in obj];r=[];frames={}
def data(p,t):return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
ts=[701,713,718,727,738,757,783,801,812,830,835,845,851,863,867,877,913,928,941,959,960,961,965,980,1004,1009,1013,1016,1018,1021,1025,1030,1037,1042,1046,1050,1065,1075,1082,1089,1094,1097,1103,1111,1115,1118,1123,1135,1160]
order=[]+list(range(701,1277))

S=[sel(o)for o in ['双腿 ·','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','手掌与前臂.L','手掌与前臂.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','31 · 钴蓝','31 · 侧裙','31 · 挂颈内裙','31 · 下摆','31 · 蓝缎','31 · 白色内袖.L','31 · 白色内袖.R','31 · 连肩长袖.L','31 · 连肩长袖.R','38 · 座垫']]
res['coverage_names']=[o.name for o in S]
SF=[tri(o).tolist()for o in S]
res['actions']=[a.name for a in bpy.data.actions if a.name.startswith('38.5 ')]
res['span']=json.loads((v/'spans.json').read_text('utf8'))
N=['IK-Wrist.L','IK-Wrist.R','FK-Head','TORSO-Spine','IK-Foot.L','IK-Foot.R']
r=s.objects['RIG_FEMEND'];last=None
for f in order:
 s.frame_set(f)
 edge=P(obj[8]);d={'edge_mm':float(np.linalg.norm(edge[148]-edge[153]))}
 Q=np.stack([np.array(r.pose.bones[n].rotation_quaternion.normalized()) for n in N])
 if last is not None:d['rot_deg']=np.round(np.rad2deg(2*np.arccos(abs((Q*last).sum(1)).clip(0,1))),4).tolist()
 last=Q
 for j in [9,10]:
  U=A[j]-A[j].mean(0);B=P(obj[j]);V=B-B.mean(0)
  u,sv,vt=np.linalg.svd(U.astype('d').T@V)
  d['rigid_'+str(j)]=float(np.max(np.linalg.norm(V-U@u@vt,axis=1)))

 if f>=701:
  dg=bpy.context.evaluated_depsgraph_get()
  e=obj[0].evaluated_get(dg);W=np.array(e.matrix_world);inv=np.linalg.inv(W)
  tree=BVHTree.FromObject(obj[0],dg)
  def bv(j):
   o=obj[j].evaluated_get(dg)
   if np.abs(np.array(o.matrix_world)-W).max()<.0000003:return BVHTree.FromObject(obj[j],dg)
   a=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',a.ravel())
   Z=inv@np.array(o.matrix_world)
   return BVHTree.FromPolygons((a@Z[:3,:3].T+Z[:3,3]).tolist(),F[j].tolist(),all_triangles=True)
  hits={str(j):len(tree.overlap(bv(j))) for j in [1,2,3,4,5,6,7,11,12]}
  d['pairs']=hits
  del tree
  G=[BVHTree.FromPolygons(P(o).tolist(),q,all_triangles=True)for o,q in zip(S,SF)]
  d['coverage']={str(i)+'-'+str(j):len(vals) for i,j in ([(i,j)for i in range(8)for j in range(8,12)]+[(12,8),(13,15),(14,16)]+[(i,17)for i in [0,1,8,9,10,11]]) if (vals:=G[i].overlap(G[j]))}
  del G
  if f%32==0:save('partial',frames)

  if f in (701,1276):
   d['return']={o.name:float(np.linalg.norm(P(o)-A[j],axis=1).max())for j,o in enumerate(obj)}
  if f%20==0 or max(hits.values()):print('CHECK',f,hits,flush=True)
 frames[f]=d
res['results']=frames;save('qaFinal' if args[0]=='motion5' else 'qaFull',res);bpy.ops.file.report_missing_files()
