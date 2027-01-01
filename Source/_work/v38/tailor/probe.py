import sys,json,bpy,runpy
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v37/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
need=['双折领巾','挂领刺绣','立领与','胸针','银星冠片','蓝缎飘带','肩部翻领','钴蓝开襟','挂颈内裙']
items=[o for o in s.objects if o.type=='MESH' and not o.hide_render and any(v in o.name for v in need)]
def xyz(o,e=True):
 if e:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 M=np.array(o.matrix_world);P=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get("co",P.ravel())
 return 1000*(P@M[:3,:3].T+M[:3,3])
def faces(o,e=True):
 if e:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 F=np.empty((len(o.data.loop_triangles),3),'i');o.data.loop_triangles.foreach_get("vertices",F.ravel())
 return F

samp={}
for o in items:
 x=xyz(o);y=xyz(o,False)
 print(o.name,len(x),len(y),x.min(0).round(2),x.max(0).round(2),[m.name for m in o.material_slots], [m.type for m in o.modifiers], [m.name for m in o.users_scene],o.data.users, np.linalg.norm(x-y,axis=1).max() if len(x)==len(y) else '-')
 samp[o.name]=x;samp[o.name+'f']=faces(o);samp[o.name+'B']=y;samp[o.name+'F']=faces(o,False)
np.savez(p/'base.npz',**samp)

