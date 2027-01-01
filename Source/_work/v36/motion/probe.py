import bpy,json,numpy as np,math,sys,runpy
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion,Euler
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v35/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
bpy.context.view_layer.update()
R=s.objects['RIG_FEMEND'];B=R.pose.bones
def f(x):return [round(t,4) for t in x]

for n in ['FK-Finger_Index1.L','FK-Finger_Index2.L','FK-Finger_Ring2.L','FK-Finger_Thumb2.L','FK-Shoulder.L']:
 b=B[n]
 for c in b.constraints:print(n,c.name,[(x,str(getattr(c,x)))for x in ('mix_mode','owner_space','target_space','mix_mode_rot','map_from','map_to','to_min_x_rot','to_max_x_rot','from_min_x','from_max_x')if hasattr(c,x)])
b=B['FK-Finger_Index1.L'];b.rotation_quaternion=Quaternion((1,0,0),1.1)
B['IK-Wrist.L'].location=B['P-IK-Wrist.L'].matrix.to_3x3().inverted()@Vector((-.14,-.23,-.06))
bpy.context.view_layer.update()
for n in ['Shoulder.L','UpperArm.L','Forearm.L','Wrist.L','FK-Finger_Index1.L','Finger_Index1.L','Finger_Index3.L']:print(n,f(B[n].head),f(B[n].tail))
print('curl',f(B['Finger_Index1.L'].matrix.to_quaternion().rotation_difference(B['Finger_Middle1.L'].matrix.to_quaternion())))

