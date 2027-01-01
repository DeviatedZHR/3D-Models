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
s=load(v/'draft3.blend');r=s.objects['RIG_FEMEND'];B=r.pose.bones
a=B['POLE-UpperArm.R'];T=a.rotation_quaternion.to_matrix()@a.matrix.to_3x3().normalized().transposed()
for t in range(807,819):
 at(t);ratio=(B['IK-Wrist.R'].head-B['UpperArm.R'].head).length/(B['UpperArm.R'].length+B['Forearm.R'].length)
 print(t,round(ratio,5),round(B['UpperArm.R'].vector.angle(B['Forearm.R'].vector)*57.3,1),np.round(np.array(B['POLE-UpperArm.R'].head)*1000),np.round(np.array(B['IK-Wrist.R'].head)*1000),flush=True)
for dd in (.06,.12,-.09):
 vq=[]
 for t in range(807,819):
  at(t);a.location+=T@Vector((dd*math.sin((t-806)/12*math.pi),0,0));bpy.context.view_layer.update();vq.append(B['Forearm.R'].matrix.to_quaternion())
 print(dd,[round(vq[i-1].rotation_difference(vq[i]).angle*57.3,1)for i in range(1,len(vq))],flush=True)
