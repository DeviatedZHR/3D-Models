import numpy as np,sys,bpy,json
from pathlib import Path
D=Path(__file__).resolve().parent
B,C=bpy.data,bpy.context
bpy.ops.wm.open_mainfile(filepath=str(D.parents[3]/'V52.8/Blender/V52.8-基石少女.blend'),load_ui=False,use_scripts=False)
d={}
for a in 'RAU':
 C.window.scene=next(s for s in B.scenes if s['trial']==a+'D3')
 C.scene.frame_set(1);C.view_layer.update()
 arm=next(o for o in C.scene.objects if o.type=='ARMATURE')
 for side in 'RL':
  for id in ['Shoulder','UpperArm_1','UpperArm_2','Forearm_1','Forearm_2','Wrist']:
   b=arm.pose.bones['DEF-'+id+'.'+side]
   d[a+side+id]=np.array(b.head)*1000
   d[a+side+id+'T']=np.array(b.tail)*1000
   d[a+side+id+'M']=np.array((b.matrix @ b.bone.matrix_local.inverted()).to_3x3())
   if side=='R':print(a+side+id,np.round(d[a+side+id],2),np.round(d[a+side+id+'T'],2),np.round(np.rad2deg(b.matrix_basis.to_euler()[:]),1))
np.savez(D/'drv.npz',**d)

