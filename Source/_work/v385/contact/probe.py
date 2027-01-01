import bpy,numpy as np,math,json,sys,time,runpy
from pathlib import Path
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve() if args else path.parents[1]/'v39/base.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]

s.frame_set(1)
for i,o in enumerate(g):
 a=P(o)
 print(o.name,o.matrix_world, len(a),a.min(0),a.max(0),[(m.name,m.type)for m in o.modifiers])
 for q in o.data.shape_keys.animation_data.drivers:
  if i==0:print(q.data_path,q.driver.expression)
X={}
for t in (1,25,776,785,790,797,802,811,825,863,916,918,921,923,925,927,929,931,933,935,938,941,958,961):
 s.frame_set(t)
 u=B['Thigh.L'];v=B['Thigh.R'];a=np.array(u.head);b=np.array(v.head)
 pitch=[math.degrees(math.atan2(-x.vector[1],-x.vector[2]))for x in [u,v]]
 z=-B['TORSO-Spine'].location.y
 print(t,np.round((a+b)*.5,3),np.round(pitch,2),round(z,6),np.array(u.matrix)[:3,1].round(3),np.array(B['DEF-Spine'].matrix)[:3,1].round(3),[round(k.value,3)for k in g[0].data.shape_keys.key_blocks if k.value>0])
 X[t]=dict(pitch=pitch,z=z,hip=[a.tolist(),b.tolist()])
 for o in g[:1]:
  A=P(o);x,y,c=A.T;w=np.abs((x-80))<10
  print('front',A[w & (y<(.5*(a[1]+b[1])*1000-40))].min(axis=0).round(1),'rear',A[w & (y>(.5*(a[1]+b[1])*1000+40))].max(axis=0).round(1))
(path/'poses.json').write_text(json.dumps(X,indent=1),'utf8')
