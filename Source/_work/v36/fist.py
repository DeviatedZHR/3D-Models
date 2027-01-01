import bpy,json,numpy as np,sys
from pathlib import Path
v=Path(__file__).resolve().parent
sour=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=str(v/(sour+'.blend')),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
R=s.objects['RIG_FEMEND']
for f in [1,149,161]:
 s.frame_set(f);B=R.pose.bones
 for l in ['L','R']:
  for digit in ('Index','Pinky','Thumb'):
   u=[B['DEF-Finger_'+digit+str(i)+'.'+l]for i in range(1,4)]
   print(f,digit,l,np.round([np.degrees(a.vector.angle(b.vector))for a,b in zip(u,u[1:])],2),round((u[2].tail-u[0].head).length*1000),np.round([(q.tail-B['DEF-Wrist.'+l].head).length*1000 for q in u]))
