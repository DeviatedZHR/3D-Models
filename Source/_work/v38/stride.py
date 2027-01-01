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
s=load(v/'master.blend');r=s.objects['RIG_FEMEND'];obj=sel('31 · 挂颈内裙与裙摆');x,y,z=P(obj).T
def S(x,a,b):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
for side,h in [('L',1),('R',-1)]:
 mb=S(y,-53,-100)*S(z,881,801)*np.exp(-((x-h*75)/65)**2)
 back=S(y,38,74)*np.exp(-((z-929)/50)**2-((x-h*88)/64)**2)
 D=np.c_[h*.8*mb,5.8*back-13.5*mb,1.4*mb]
 k=obj.shape_key_add(name='38 · 迈步 · 前褶与后髋.'+side,from_mix=False)
 X=np.array([u.co[:] for u in obj.data.shape_keys.key_blocks[0].data])
 k.data.foreach_set('co',(X+D@np.linalg.inv(np.array(obj.matrix_world)[:3,:3]).T*.001).astype('f').ravel())
 dvr=k.driver_add("value").driver;dvr.type='SCRIPTED'
 for name,path in [('a','pose.bones["Thigh.'+side+'"].matrix[1][1]'),('z','pose.bones["TORSO-Spine"].location[1]')]:
  var=dvr.variables.new();var.name=name;var.type='SINGLE_PROP';tar=var.targets[0];tar.id=r;tar.data_path=path
 dvr.expression='min(1,max(0,(-a-.255)/.215))*min(1,max(0,(.034+z)/.012))'
obj.data.update();obj.data.shape_keys.update_tag()
hits={}
for t in range(701,981):
 at(t)
 if any(u.value>0 for u in obj.data.shape_keys.key_blocks[-2:]):hits[t]=[round(u.value,4)for u in obj.data.shape_keys.key_blocks[-2:]]
save('stride',hits)
at(701);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/'release.blend'),compress=True,relative_remap=False)
