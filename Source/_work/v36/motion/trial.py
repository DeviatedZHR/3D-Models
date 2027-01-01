import bpy,json,numpy as np,math,sys,runpy
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion,Euler
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v35/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
bpy.context.view_layer.update()
R=s.objects['RIG_FEMEND'];B=R.pose.bones
def f(x):return [round(t,4) for t in x]

m=runpy.run_path(str(p/'apply.py'))
initial={n:b.matrix.copy()for n,b in B.items()}
A=m['apply'](s)
print(A['frames'],len(A['controls']))
for name,t in A['frames'].items():
 s.frame_set(t);bpy.context.view_layer.update()
 if t in [1,385]: print('max restore',max((np.linalg.norm(np.array(b.matrix)-np.array(initial[n])),n)for n,b in B.items()))
 n=['UpperArm.L','Forearm.L','Wrist.L','Finger_Middle3.L','Finger_Thumb3.L','Knee.L','Foot.L']
 bp=[B[k] for k in n];a,b,c=bp[:3]
 ang=math.degrees((b.head-a.head).angle(c.head-b.head))
 print(name,round(ang,2),*[tuple(int(q*1000)for q in (w.tail if i in(3,4)else w.head))for i,w in enumerate(bp)],'head',f(B['Head'].matrix.to_quaternion()))

