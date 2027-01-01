import bpy,sys,runpy,json
from pathlib import Path
from mathutils import Vector, Matrix,Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v38/master.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda o:o.name)
bpy.context.window.scene=s
s.frame_set(701)
r=s.objects['RIG_FEMEND']
dg=bpy.context.evaluated_depsgraph_get()
B=r.pose.bones
def P(o):
 e=o.evaluated_get(dg);m=e.data
 x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x)
 W=np.array(e.matrix_world);return 1000*(x.reshape(-1,3)@W[:3,:3].T+W[:3,3])
wing=[o for o in s.objects if o.type=='MESH' and o.parent_bone.startswith('V36-Wing')]

print(r.matrix_world)
for bone in B:
 if 'Wing' in bone.name:
  print(bone.name,bone.parent.name,tuple(round(v*1000,1) for v in r.matrix_world@bone.head),tuple(round(v*1000,1) for v in r.matrix_world@bone.tail),bone.rotation_mode,bone.rotation_quaternion,list(bone.constraints),bone.matrix_basis)
for o in wing:
 x=P(o);print(o.name,o.parent_bone,len(x),x.min(axis=0).round(1),x.max(axis=0).round(1),o.hide_render)
 if o.name.startswith('光羽'):
  print(x[::int(len(x)/7)].round(0))
print([o.name for o in s.objects if o.type=='MESH' and o.name.startswith('31 · ')])
for f in [727,796,807,824,867,941,959]:
 s.frame_set(f)
 bone=B['V36-Wing-U.L'];print(f,tuple(round(v*1000,1) for v in r.matrix_world@bone.head),tuple(round(v*1000,1) for v in r.matrix_world@bone.tail),bone.rotation_quaternion)

