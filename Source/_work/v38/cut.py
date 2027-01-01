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
s=load(v/('test.blend' if not args else args[0]+'.blend'));B=s.objects['RIG_FEMEND'].pose.bones
for t in (923,925,927,929,931,933,935,941):
 at(t);A=B['Thigh.L'];base=np.array(A.head)*1000
 print('AT',t,base.round(),(np.array(A.tail)*1000-base).round(),np.array(B['TORSO-Spine'].location).round(4))
 x,y,z=np.vstack([P(sel(n))for n in ('双腿','35 · 安全')]).T-base[:,None];print('bottom',z[y>-60].min().round(), 'high',z.max().round(), 'back',y.max().round())
 for u in [0,80,160,240,320]:
  ix=(abs(y+u)<30);print(u,[z[ix].min().round(),z[ix].max().round()] if ix.any() else [],end=' ')
 print()
