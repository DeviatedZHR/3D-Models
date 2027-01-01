import bpy,json,numpy as np,math,sys,runpy
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion,Euler
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v35/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
bpy.context.view_layer.update()
R=s.objects['RIG_FEMEND'];B=R.pose.bones
def f(x):return [round(t,4) for t in x]

m=runpy.run_path(str(p/'apply.py'));A=m['apply'](s)
ns=[n+h for h in ['.L','.R'] for n in ['UpperArm','Forearm','Wrist','Knee','Foot','Finger_Thumb1','Finger_Index3']]+['Head','Chest']
out=[]
for t in range(1,110):
 s.frame_set(t)
 out.append([np.array(B[n].matrix) for n in ns])
a=np.array(out)
np.savez(p/'reach.npz',A=a,names=ns)
print('initial',np.max(abs(a[0]-a[-1])))

