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
if tag not in ('raw','done','composed','arc'):print('ADAPT',runpy.run_path(str(path/'garments.py'))['adapt'](s,spans))
ctrl=s.objects.get('38.5 · 服装屈髋映射')
other=[sel(n)for n in ['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','38 · 座垫','31 · 蓝缎飘带']]
O=g+other
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
F=[np.asarray([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O];F0=[f.tolist()for f in F];dg=None
rest=[P(o)for o in O]
print('objects',[(o.name,len(r))for o,r in zip(O,rest)],flush=True)
print('mounted', [k.name for k in O[13].data.shape_keys.key_blocks],dict(ctrl.items()),flush=True)
pks=[(i,j)for i in range(4)for j in range(4,13)]+[(13,2),(4,12),(5,12)]
s.frame_set(1)
W=B['IK-Wrist.L'];M=W.rotation_quaternion.to_matrix()@W.matrix.to_3x3().normalized().transposed()
print('correction local',M)
from mathutils import Vector
def scan(t):
 s.frame_set(t)
 if 784<t<813 or 883<t<900:
  a,b,k=(784,813,.022)if t<813 else (883,900,.125)
  u=(t-a)/(b-a);u=u*u*(3.-2.*u)
  B['IK-Wrist.L'].location=B['IK-Wrist.L'].location+M@Vector((k*4*u*(1.-u),0.,0.))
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
 if 915<=t<=1050 and t%6==0:
  vals=[]
  for j in [10,11,8,9]:
   # Measure closest point between each relaxed hand and garment, including thigh.
   Q=X[j];ix=np.where(abs(rest[j][:,0])>417)[0][::32] if j>9 else np.arange(len(Q))
   best=(999.,None,None,None)
   for k in [0,1,2,4]:
    tr=trees[k]
    sample=[tr.find_nearest(v)for v in Q[ix]*.001]
    dd=np.array([z[3] for z in sample]);i=np.argmin(dd)
    if dd[i]*1000<best[0]:best=(round(float(dd[i]*1000),2),k,np.round(Q[ix[i]],2).tolist(),np.round(np.array(sample[i][0])*1000,2).tolist())
   vals.append(best)
  rr['hands']=vals; print('clearance',t,[x[0]for x in vals],flush=True)
 if t%15==0 or t in [1,25,923,941,961] or a:print(t,np.round(uv,4),{k:v[0]for k,v in a.items()},flush=True)
 return rr
ts=list(range(701,1161)) if args else list(range(775,820))+list(range(917,972))
if len(args)>2:ts=[q for seg in args[2:] for q in range(int(seg.split('-')[0]),int(seg.split('-')[-1])+1)]
allr={t:scan(t)for t in [1,25]+ts}
(path/(tag+'.json')).write_text(json.dumps(allr,ensure_ascii=False),'utf8')
if ctrl:print('invalid',[(d.data_path,d.driver.expression)for d in ctrl.animation_data.drivers if not d.driver.is_valid])
print('count',{f'{i}-{j}':sum(f'{i}-{j}' in x['hits']for x in allr.values())for i,j in pks if any(f'{i}-{j}' in x['hits']for x in allr.values())})
