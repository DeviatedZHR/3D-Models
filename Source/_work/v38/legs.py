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
s=load(v/'draft2.blend');B=s.objects['RIG_FEMEND'].pose.bones
for t in [1,782,796,863,923,930,941]:
 at(t);k=B['Knee.L'];a=B['Thigh.L']
 print(t,'diff',round(a.matrix.to_quaternion().rotation_difference(k.matrix.to_quaternion()).angle,3),'angle',round(a.vector.angle(k.vector),3),'chest',np.array(B['FK-RibCage'].rotation_quaternion).round(4))
 if t==1:
  ob=sel('双腿');me=ob.data
  print('MOD',ob.matrix_world,[q.name for q in me.shape_keys.key_blocks] if me.shape_keys else '-')
  X=np.array([ob.matrix_world@q.co for q in me.vertices])*1000;x,y,z=X.T
  print(X[(z>503)&(z<607)&(x>0)][::3].round()[:30])
