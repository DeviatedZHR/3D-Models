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

obs=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('31 · 连肩','31 · 钴蓝','31 · 阔口','31 · 侧裙','31 · 挂颈','31 · 下摆','31 · 袖箍','双腿','手掌','38 · 座垫'))]

print([(o.name,len(P(o)))for o in obs])
print('wing descendants',len([o for o in s.objects if o.parent_bone.startswith('V36-Wing')]))
print('anim',[(f.data_path,f.array_index) for l in r.animation_data.action.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves if 'Wing' in f.data_path])
for f in [701,793,824,915,931,941,956,960,1016]:
 s.frame_set(f)
 print(f,[(n,tuple(round(c*1000)for c in B[n].head),tuple(round(c*1000)for c in B[n].tail))for n in ['Forearm.L','UpperArm.L','Thigh.L','DEF-Spine']])

