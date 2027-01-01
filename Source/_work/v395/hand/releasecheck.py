from pathlib import Path
import numpy as np,bpy,sys,json,runpy
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path.parent/'satin.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]
hands=[sel('手掌与前臂.'+ss)for ss in 'LR']
sleeves=[sel('31 · 阔口袖筒.'+ss)for ss in 'LR']
extra=[sel(n)for n in ['双腿','31 · 蓝缎飘带']]
O=g+extra+hands+sleeves

ms=[sel("31 · "+x)for x in ('右叶','左叶','蓝缎','银星胸')]
obs=g+hands+sleeves+ms
dg=bpy.context.evaluated_depsgraph_get();F=[np.array([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in obs];fl=[f.tolist()for f in F]
s.frame_set(1)
bone=lambda:np.array(r.matrix_world@B['V36-Rigid-Chest'].matrix);ini=bone()
def tree(A,index):return BVHTree.FromPolygons(A.tolist(),fl[index],all_triangles=True)

sol=json.loads((path/'satin.json').read_text('utf8'))
N=np.array([q['before']for q in sol])
out={}
keys=[701,740,750,844,915,920,944,1000,1065,1192,1056,1060,812,837,1070]
if 'all'in args:keys+=list(set(range(701,1277))-set(keys))
else:keys+=sorted({f for q in sol for f in q['frames_used'] if f not in keys})
keys=[1056,1057,1058,1059,1060,1061,1040,1075,1039,1076]+[k for k in range(1041,1075)if k not in range(1056,1062)]
print(runpy.run_path(str(path/'release.py'))['apply'](s),flush=True)
for f in keys:
 s.frame_set(f)
 X=[P(o)for o in obs]
 Z={}
 def check(i,h,t):
  q=X[i];a=X[h]
  if np.any(a.max(0)<q.min(0)) or np.any(q.max(0)<a.min(0)):return 0
  if h not in Z:Z[h]=tree(a,h)
  return len(t.overlap(Z[h]))
 before=N[:,f-701,:]
 after=np.zeros((3,3),int)
 hits={}
 for i in (8,9,10):
  tr=tree(X[i],i)
  for h in range(10 if i==10 else i):
   n=check(i,h,tr)
   if n:hits[f'{i}-{h}']=n
   after[i-8,0 if h<4 else 1 if h<8 else 2]+=n
 out[str(f)]={'original':before.tolist(),'after':after.tolist(),'pairs':hits}
 if len(out)<17 or f%50==0:print(f,'before',before.sum(1).tolist(),'after',after.sum(1).tolist(),hits,flush=True)
print('sum checks',len(out),[np.array([q[k]for q in out.values()]).sum((0,1)).tolist()for k in ('original','after')],flush=True)
(path/'release_check.json').write_text(json.dumps(out,indent=1))
