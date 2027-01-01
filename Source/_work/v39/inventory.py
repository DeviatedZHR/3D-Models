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

s=load(v.parent/'v38/master.blend')
def data(o):
 return [o.name,o.type,len(o.data.vertices) if o.type=='MESH'else '-',o.parent.name if o.parent else '', o.parent_bone,[(m.type,m.name) for m in o.modifiers], (list(o.vertex_groups.keys())[:5] if hasattr(o,'vertex_groups') else []),list(o.data.shape_keys.key_blocks.keys())[:5] if getattr(o.data,'shape_keys',None) else [],list(o.location),list(o.scale)]
Q=[data(o)for o in s.objects if not o.hide_render]
save('inv',Q)
for o in s.objects:
 if o.type=='ARMATURE':
  print(o.name,[n.name for n in o.pose.bones if 'head' in n.name.lower() or 'neck' in n.name.lower() or 'ribcage' in n.name.lower()][:32])
print(s.frame_start,s.frame_end,s.camera)
