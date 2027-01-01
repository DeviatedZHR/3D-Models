import sys,bpy,json,math,hashlib,numpy as np,runpy,os
from mathutils import Vector,Matrix,Euler,Quaternion
from math import radians as d,sin,cos
from mathutils.bvhtree import BVHTree
from pathlib import Path
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1);return s
def at(i):
 s.frame_set(i);bpy.context.view_layer.update()
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def save(n,D):(v/(n+'.json')).write_text(json.dumps(D,ensure_ascii=False,indent=1,default=float),'utf8')
def mod(n):return runpy.run_path(str(v/(n+'.py')))
s=load(v/(args[0]+'.blend'));B=s.objects['RIG_FEMEND'].pose.bones
names=[q+h for q in ('UpperArm','Forearm','DEF-Wrist','DEF-Thigh_1','Knee','Foot')for h in ('.L','.R')]
if 'correct'in args:
 at(1)
 for h,side in [(1,'.L'),(-1,'.R')]:
  n="POLE-UpperArm"+side;r=s.objects['RIG_FEMEND'];bb=B[n];a=bb.rotation_quaternion.to_matrix()@bb.matrix.to_3x3().normalized().transposed()
  for c in mod('move')['tracks'](r):
   if c.data_path==bb.path_from_id('location'):
    for k in c.keyframe_points:
     t=int(k.co.x)
     if t in [858,863,867,872]:k.co.y-=(a@Vector((.1*h,0,0)))[c.array_index]*{858:10,863:21,867:21,872:6}[t]/21.
    c.update()
last={};rpt={}
for t in range(701,981):
 at(t);q={k:B[k].matrix.to_quaternion()for k in names}
 if last:
  row={k:math.degrees(2*math.acos(min(1.,abs(last[k].dot(q[k])))))for k in q}
  rpt[t]=row;mx=max(row.values())
  if mx>=17: print(t,{n:round(r,1)for n,r in row.items()if r>=17},flush=True)
 last=q
save(args[0]+'_speed',rpt)