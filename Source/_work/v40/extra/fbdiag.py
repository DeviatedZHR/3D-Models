import bpy,numpy as np,sys,inspect
from pathlib import Path
p=Path(__file__).resolve().parent.parent
for f in ('fit','FullRaw'):
 bpy.ops.wm.open_mainfile(filepath=str(p/(f+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.scene;r=s.objects['Keystone'];ac=r.animation_data;curves=ac.action.layers[0].strips[0].channelbag(ac.action_slot).fcurves
 for fr,names in [(725,['UpperArm_1','UpperArm_2','Forearm_1','Forearm_2','Wrist']),(1112,['Thigh_1','Thigh_2','Knee_1','Knee_2','Foot'])]:
  s.frame_set(fr)
  for n in names:
   b=r.pose.bones['DEF-'+n+'.L'];paths=[c for c in curves if c.data_path==b.path_from_id('location')]
   print(f,fr,n,(np.array(b.location)*1000).round(5),[(x.array_index,len(x.keyframe_points),round(x.evaluate(fr)*1000,5))for x in paths])
import io_scene_fbx
print(io_scene_fbx.__file__)

