import bpy,numpy as np,math,json,sys,time,runpy
from mathutils import Quaternion,Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path.parent/'v39/base.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]
cfg=runpy.run_path(str(path/'contact'/'garments.py'))['adapt'](s,{})
s.frame_set(921);bpy.context.view_layer.update()
legs=sel('双腿')
g=g+[legs]
hands=[sel('手掌与前臂.'+ss)for ss in 'LR']
sleeves=[sel('31 · 阔口袖筒.'+ss)for ss in 'LR']
dg=bpy.context.evaluated_depsgraph_get()
F={o:np.array([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in g+hands+sleeves}
def tree(o):return BVHTree.FromPolygons(P(o).tolist(),F[o].tolist(),all_triangles=True)
def apply(n,t,a):
 v=np.load(path/'clips'/(n+'.npz'))
 for j,nm in enumerate(v['names']):
  obj=B[str(nm)]
  obj.location=v['Cpos'][t,j]
  obj.rotation_quaternion=v['Cquat'][t,j]
  if nm.startswith('IK-Wrist'):
   base=obj.bone.matrix_local.to_3x3()
   obj.rotation_quaternion=base.to_quaternion().inverted()@Quaternion(Vector((1,0,0)),math.radians(a))@base.to_quaternion()@obj.rotation_quaternion
 bpy.context.view_layer.update()
for n,t in [('sit',45),('sitidle',34),('rise',5)]:
 for a in [0,20,35,50,65]:
  apply(n,t,a);trees=[tree(o) for o in g];ans=[]
  for h,ss in enumerate('LR'):
   wr=B['Wrist.'+ss]; coords=P(hands[h]);wt=np.asarray(wr.head)*1000
   delta=(coords-wt)@np.asarray(wr.vector.normalized())
   ix=delta>90.;finger=coords[ix]
   if not len(finger):continue
   zmin=finger[:,2].min();mn=min((tr.find_nearest(v)[3],j) for v in finger[::3] for j,tr in enumerate(trees))
   hits=sum(len(tr.overlap(tree(hands[h])))for tr in trees)
   shits=sum(len(tr.overlap(tree(sleeves[h])))for tr in trees)
   ans.append((ss,'wrist',wt.round().tolist(),'finger',finger[finger[:,2].argmin()].round().tolist(),'mindist',round(mn[0],2),mn[1],'hits',hits,shits))
  print(n,t,a,ans,flush=True)
