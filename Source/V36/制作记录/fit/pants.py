import bpy,numpy as np
from pathlib import Path
def apply(s):
 p=Path(__file__).resolve().parent
 o=s.objects['35 · 安全裤 · 靛蓝贴身内层']
 assert o.data.users==1 and o.modifiers[0].type=='ARMATURE'
 o.modifiers[0].use_deform_preserve_volume=True
 v=np.load(p/'ps.npy')
 names=['DEF-Thigh_1.L', 'DEF-Thigh_2.L', 'DEF-Knee_1.L', 'DEF-Spine', 'DEF-Thigh_1.R', 'DEF-RibCage', 'DEF-Thigh_2.R', 'DEF-Knee_1.R']
 assert len(o.data.vertices)==len(v) and [g.name for g in o.vertex_groups]==names
 orig=np.zeros_like(v)
 for i,q in enumerate(o.data.vertices):
  for g in q.groups:orig[i,g.group]=g.weight
 for i,j in zip(*np.where(abs(v-orig)>1e-7)):o.vertex_groups[int(j)].add([int(i)],float(v[i,j]),'REPLACE')
 # Inner seam allowance at 7 control points. Measured in mm, relative to original mesh.
 for i,factor in [(44,1.),(609,1.),(781,.8),(612,.9),(595,.4),(777,.4),(782,.3)]:
  d=np.array((.42,-.90,0.))*.34*.001*factor
  o.data.vertices[i].co=tuple(np.array(o.data.vertices[i].co[:])+d)
 o.data.update();bpy.context.view_layer.update()
 return dict(allowance_mm=.34,allowance_vertices=7,dual_quaternion=True,changed=int(np.sum(np.max(abs(orig-v),axis=1)>1e-7)),maxDelta=float(abs(orig-v).max()))
