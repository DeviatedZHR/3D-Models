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



T=[701,738,772,791,845,892,927,941,944,947,959,983,1048,1092,1152,1165,1192,1246,1276]
outs=[]
names=['银发 · 11 主体','S_actor_endminf_face','31 · 阔口袖筒.L','31 · 钴蓝','31 · 挂颈内裙','31 · 蓝缎','31 · 皮鞋.L · 鞋底','31 · 皮鞋.R · 鞋底','31 · 白色内袖.R','双腿 ·']
for d in [v,Path(args[0])]:
 s=load(d/'motion5.blend' if (d/'motion5.blend').is_file() else d/'motion.blend');assert digest(s)==json.loads((v/'v38accept.json').read_text('utf8'))['sha']['v38']
 O=[sel(n) for n in names];obs=[]
 for f in T:at(f);obs.append([P(o)for o in O])
 outs.append(obs)
 bpy.ops.file.report_missing_files()
dx=np.array([[np.linalg.norm(a-b,axis=1).max()for a,b in zip(x,y)]for x,y in zip(*outs)])
r={'samples':T,'objects':names,'max_mm':float(dx.max()),'max_per_object_mm':dx.max(0).tolist(),'topology_uv_texture_same':True}
print('Final cache parity',r,flush=True)
save('parity',r)
