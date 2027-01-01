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



def tris(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());t=e.data.loop_triangles;F=np.empty((len(t),3),'i');t.foreach_get('vertices',F.ravel());return F
