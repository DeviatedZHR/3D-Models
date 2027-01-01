import bpy,sys,numpy as np,runpy,json
from pathlib import Path
v=Path(__file__).resolve().parent
for tag in ['v38','v37']:
 bpy.ops.wm.open_mainfile(filepath=str(v.parent.parent/tag/'master.blend'),use_scripts=False,load_ui=False)
 s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
 O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones
 for f in ([137,149,749,753,757,761,765]if tag=='v38'else[137,149,161]):
  s.frame_set(f)
  w=B['DEF-Wrist.L'].matrix.inverted()
  print(tag,f,[[int(np.degrees(B['FK-Finger_'+k+str(i)+'.L'].rotation_quaternion.to_euler().x))for i in (1,2,3)]for k in ('Index','Thumb')],[(k,tuple(int(1000*x) for x in w@B['DEF-Finger_'+k+'3.L'].tail))for k in ('Index','Middle','Thumb')])

