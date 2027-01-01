import bpy,numpy as np,sys
from pathlib import Path
p=Path(__file__).resolve().parent
t={}
for name in ['fit',sys.argv[-1]]:
 bpy.ops.wm.open_mainfile(filepath=str(p/(name+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.scene;r=s.objects['Keystone'];ad=r.animation_data;fc=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
 for f in [725,1112,1229]:
  s.frame_set(f);V=[]
  for b in r.pose.bones:
   if name=='fit':t[b.name,f]=np.array(b.matrix_basis)
   else:V.append((np.max(abs(np.array(b.matrix_basis)-t[b.name,f])),b.name))
  if V:
   print(f,sorted(V,reverse=True)[:4]);k=max(V)[1];b=r.pose.bones[k]
   print(np.round(t[k,f][:3],5));print(np.round(np.array(b.matrix_basis)[:3],5))
   print([(v.data_path.split('].')[-1],v.array_index,round(v.evaluate(f),5),len(v.keyframe_points))for v in fc if k+'"'in v.data_path])

