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

from mathutils.bvhtree import BVHTree
if (path.parent/'spans.json').is_file():
 spans=json.loads((path.parent/'spans.json').read_text('utf8'))
else:spans={'walk':(776,818),'sit':(918,941),'rise':(955,971)}
tag=args[1]if len(args)>1 else 'test'
if tag not in ('raw','done'):print('ADAPT',runpy.run_path(str(path/'garments.py'))['adapt'](s,spans))
ctrl=s.objects.get('38.5 · 服装屈髋映射')
other=[sel(n)for n in ['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','38 · 座垫','31 · 蓝缎飘带']]
O=g+other
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
F=[np.asarray([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O];F0=[f.tolist()for f in F];dg=None
rest=[P(o)for o in O]
print('objects',[(o.name,len(r))for o,r in zip(O,rest)],flush=True)
pks=[(i,j)for i in range(4)for j in range(4,13)]+[(13,2),(4,12),(5,12)]
def scan(t):
 if t in (1,25,701):s.frame_set(t)
 if t in clip:
  ns,pos,rot=clip[t]
  for n,p,q in zip(ns,pos,rot):
   b=B[str(n)];b.location=p;b.rotation_quaternion=q
  bpy.context.view_layer.update()
 
 D=bpy.context.evaluated_depsgraph_get()
 X=[P(o)for o in O]
 trees=[]
 for j,o in enumerate(O):
  W=np.array(o.evaluated_get(D).matrix_world)
  if j in (8,9,10,11) and np.max(np.abs(W-np.eye(4)))<.0000003:tree=BVHTree.FromObject(o,D)
  else:tree=BVHTree.FromPolygons((X[j]*.001).tolist(),F0[j],all_triangles=True)
  trees.append(tree)
 a={}
 for i,j in pks:
  pairs=trees[i].overlap(trees[j])
  if not pairs:continue
  idx=np.unique(F[i][np.array(pairs)[:,0]])
  a[f'{i}-{j}']=[len(pairs),[np.round(h,1).tolist()for h in [rest[i][idx].min(0),rest[i][idx].max(0),X[i][idx].mean(0)]]]
 uv=[-B['TORSO-Spine'].location.y]+([float(ctrl[x])for x in ('eL','eR','predict','depth')] if ctrl else [])
 rr=dict(measures=uv,hits=a,wrists=np.round(np.array([B['IK-Wrist.'+side].head for side in 'LR'])*1000,1).tolist(),seat_delta_z=float(np.min(X[5][:,2])-464))
 if t%15==0 or t in [1,25,923,941,961] or a:print(t,np.round(uv,4),{k:v[0]for k,v in a.items()},flush=True)
 return rr
ts=[];clip={}
for n in args[2:]:
 z=np.load(path.parent/'clips'/(n+'.npz'))
 for i,(p,q) in enumerate(zip(z['Cpos'],z['Cquat'])):
  t=701+len(ts);ts.append(t);clip[t]=(z['names'],p,q)
 print('range',n,t-i,t,flush=True)
allr={t:scan(t)for t in [1,25]+ts[::4]}
(path/(tag+'.json')).write_text(json.dumps(allr,ensure_ascii=False),'utf8')
if ctrl:print('invalid',[(d.data_path,d.driver.expression)for d in ctrl.animation_data.drivers if not d.driver.is_valid])
print('count',{f'{i}-{j}':sum(f'{i}-{j}' in x['hits']for x in allr.values())for i,j in pks if any(f'{i}-{j}' in x['hits']for x in allr.values())})
