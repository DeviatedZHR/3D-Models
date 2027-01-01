import bpy,sys,runpy,json
from pathlib import Path
from mathutils import Vector, Matrix,Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'base.blend'),use_scripts=False,load_ui=False)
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

env=runpy.run_path(str(p.parent/'wind.py'))['config']()
sim=runpy.run_path(str(p/'sim.py'))
print(sim['apply'](s,env),flush=True)

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'example.blend'),compress=True,relative_remap=False)

