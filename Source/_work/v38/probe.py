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
s=load(v.parent/'v37/master.blend')
O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones;at(1)
print('W',R.matrix_world)
for n,b in B.items():
 if n in ['TORSO-Spine','DEF-Spine','FK-Spine','FK-Chest','Root','ROOT','DEF-Pelvis'] or n.endswith('.L')and any(q in n for q in ('Knee','Thigh','Foot','IK-Wrist','POLE-','LowerLeg','DEF-clothes_yifu','Pelvis')):
  if n.startswith(('MCH','ORG','WGT')):continue
  print(n,b.parent and b.parent.name, np.round(np.array(b.head)*1000,1),np.round(np.array(b.tail)*1000,1),np.round(b.location[:],3),[c.type for c in b.constraints])
for n in ['TORSO-Spine','IK-Foot.L','POLE-Thigh.L','DEF-Thigh_1.L']:
 if n in B:print(n,B[n].matrix)
ctrl=B['TORSO-Spine']
M=ctrl.rotation_quaternion.to_matrix()@ctrl.matrix.to_3x3().normalized().transposed()
ctrl.location+=M@Vector((0,.325,-.30));bpy.context.view_layer.update()
for n in ('DEF-Spine','DEF-Thigh_1.L','DEF-Knee_1.L','IK-Foot.L','IK-Wrist.L','UpperArm.L','DEF-Head','POLE-Thigh.L'):
 if n in B:print('sit',n,np.round(np.array(B[n].head)*1000,2))
for k in ('双腿','31 · 及膝袜.L','31 · 皮鞋.L · 鞋底','31 · 挂颈内裙','35 · 安全','31 · 侧裙','31 · 钴蓝'):
 o=sel(k);x=P(o);print('BOX',o.name,x.min(0).round(2),x.max(0).round(2),[m.use_deform_preserve_volume for m in o.modifiers if m.type=='ARMATURE'])
