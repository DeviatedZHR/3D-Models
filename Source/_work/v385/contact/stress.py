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
if args and Path(args[0]).name=='craw.blend':
 spans=json.loads((path.parent/'spans.json').read_text('utf8'))
else:spans={'walk':(776,818),'sit':(918,941),'rise':(955,971)}
tag=args[1]if len(args)>1 else 'test'
if tag not in ('raw','done'):print('ADAPT',runpy.run_path(str(path/'garments.py'))['adapt'](s,spans))
ctrl=s.objects.get('38.5 · 服装屈髋映射')
other=[sel(n)for n in ['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','38 · 座垫','31 · 蓝缎飘带']]
O=g+other
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
F=[np.asarray([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O]
rest=[P(o)for o in O]
print('objects',[(o.name,len(r))for o,r in zip(O,rest)],flush=True)
pks=[(i,j)for i in range(4)for j in [4,5,6,7,12]]+[(4,12),(5,12)]
def scan(t):
 s.frame_set(t);perturb(t)
 X=[P(o)if i not in (8,9,10,11) else None for i,o in enumerate(O)]
 trees=[BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True) if i not in(8,9,10,11)else None for i,(x,f)in enumerate(zip(X,F))]
 a={}
 for i,j in pks:
  pairs=trees[i].overlap(trees[j])
  if not pairs:continue
  idx=np.unique(F[i][np.array(pairs)[:,0]])
  a[f'{i}-{j}']=[len(pairs),[np.round(h,1).tolist()for h in [rest[i][idx].min(0),rest[i][idx].max(0),X[i][idx].mean(0)]]]
 uv=[-B['TORSO-Spine'].location.y]+([float(ctrl[x])for x in ('eL','eR','predict','depth')] if ctrl else [])
 rr=dict(measures=uv,hits=a)
 if t%15==0 or t in [1,25,923,941,961]:print(t,np.round(uv,4),{k:v[0]for k,v in a.items()},flush=True)
 return rr

# Developer-only extremity tests. No animation or Blender file is saved.
from mathutils import Vector,Matrix,Quaternion,Euler
s.frame_set(1)
base={n:B[n].rotation_quaternion.to_matrix()@B[n].matrix.to_3x3().normalized().transposed()for n in ['TORSO-Spine','IK-Foot.L','IK-Foot.R','POLE-Thigh.L','POLE-Thigh.R']}
trials={}
def perturb(t):
 def move(n,p):
  B[n].location=B[n].location+base[n]@Vector(p)
 def rot(n,x,y,z):
  B[n].rotation_quaternion=B[n].rotation_quaternion@Euler(np.radians([x,y,z])).to_quaternion()
 rgb=trials[tagi];B['TORSO-Spine'].rotation_quaternion=(1.,0.,0.,0.)
 if t<900:
  move('TORSO-Spine',(.02*rgb[4],0,-rgb[2]))
  for side,sgn in [('L',1),('R',-1)]:
   delta=[-.02*sgn,-sgn*rgb[0],rgb[1] if sgn==1 else 0]
   move('IK-Foot.'+side,delta)
  rot('TORSO-Spine',rgb[3],rgb[4]*6,rgb[4]*4)
 else:
  move('TORSO-Spine',(rgb[0],rgb[1],-rgb[2]))
  for side,sgn in [('L',1),('R',-1)]:move('IK-Foot.'+side,(-.01*sgn,-.02*sgn*rgb[4],0))
  rot('TORSO-Spine',rgb[3],rgb[4]*2,rgb[4]*6)
 bpy.context.view_layer.update()
allr={}
for a in [[.205,.005,.035],[.24,.029,.04],[.20,.06,.02],[.15,.09,.03],[.04,.1,.025],[.01,.06,.015]]:
 for q,w in [(0,0),(3,1),(-3,-1),(5,-1)]:
  tagi='walk'+str(len(trials));trials[tagi]=a+[q,w]
  allr[tagi]=dict(trial=trials[tagi],**scan(776))
for t in [923,925,927,931,935,941,958,961]:
 for ab in [[.01,.012,.001,3,1],[-.01,-.015,-.005,0,1],[0,.018,.006,0,0],[0,0,0,5,0],[0,0,.002,-5,-1]]:
  tagi='sit'+str(len(trials));trials[tagi]=ab
  allr[tagi]=dict(trial=[t]+ab,**scan(t))
(path/('stress_'+tag+'.json')).write_text(json.dumps(allr),'utf8')
print('count',{f'{i}-{j}':sum(f'{i}-{j}' in x['hits']for x in allr.values())for i,j in pks if any(f'{i}-{j}' in x['hits']for x in allr.values())})
