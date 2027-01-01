import bpy, numpy as np, math, json, runpy, sys, os
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent.parent/'v38/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1)
B=s.objects['RIG_FEMEND'].pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(ev.data.vertices),3),'f')
 ev.data.vertices.foreach_get('co',X.ravel());M=np.array(ev.matrix_world);return 1000*(X@M[:3,:3].T+M[:3,3])

for t in bpy.data.texts:
 if t.name.startswith('31W'):
  print(t.name,t.as_string()[:440]);(v/t.name.split(' · ')[-1]).write_text(t.as_string(),'utf-8')
for n in ('挂颈内裙','侧裙','钴蓝','下摆'):
 o=sel('31 · '+n)
 print(o.name, len(o.data.vertices), len(P(o)), np.round(P(o).min(axis=0),2), np.round(P(o).max(axis=0),2),[m.name for m in o.modifiers])
 for z in [655,710,765,820,875,930,985]:
  R=P(o);R=R[abs(R[:,2]-z)<27.51]
  if len(R):print(z,len(R),np.round(R.min(axis=0),2),np.round(R.max(axis=0),2))
 print([vg.name for vg in o.vertex_groups][:26])
print([o.name for o in B if any(t in o.name for t in ['Pelv','Hip','Thigh','Spine','Root','Skirt'])][:80])

