import bpy,numpy as np,sys,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
v=p.parents[1]/'v36'
bpy.ops.wm.open_mainfile(filepath=str(v/'master.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(1)
o=s.objects['S_actor_endminf_face_01_lod0']
R=s.objects['RIG_FEMEND_HEAD']

for m in o.modifiers:
 if m.type=='SUBSURF':m.show_viewport=False
def sample():
 bpy.context.view_layer.update()
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return np.array([e.matrix_world@a.co for a in e.data.vertices])*1000.
B=R.pose.bones
P=sample();A={}
for key in ('JawOpen','LipControlBottom','LipControlTop','LipCornerMaster.L','LipCornerMaster.R','Eyebrow.L'):
 z=B['ACT-'+key]
 for i in (0,2):
  z.location[i]=.003
  A[key+str(i)]=sample()-P
  z.location[i]=0
  sample()
for k,t in [('JawOpen',-.0017),('LipControlTop',.0046),('LipControlBottom',-.00675),('LipCornerMaster.L',-.0006),('LipCornerMaster.R',-.0006)]:
 B['ACT-'+k].location.z=t
A['scene4']=sample()-P
np.savez(p/'sample.npz',**A)
print('done')
