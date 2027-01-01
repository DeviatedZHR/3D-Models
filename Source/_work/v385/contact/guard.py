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
obs=[sel(n) for n in ['31 · 蓝缎','31 · 钴蓝','31 · 银星胸针','31 · 右叶','31 · 左叶','31 · 挂颈内裙','31 · 肩部翻领']]
s.frame_set(1)
def faces(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return [t.vertices[:] for t in e.data.loop_triangles]
F=[faces(o)for o in obs]
def tree(x,j):return BVHTree.FromPolygons(x.tolist(),F[j],all_triangles=True)
def S(x,a,b):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
P0=P(obs[0]);z=P0[:,2];w=S(z,1225,1255)

base=P(obs[2]);root0=P(obs[0]);spans={}
runpy.run_path(str(path/'garments.py'))['adapt'](s,spans)
s.frame_set(701)
out={}
for item in ['startstop','wave','bow','sit','rise']:
 z=np.load(path.parent/'clips'/(item+'.npz'))
 active=np.where((z['Cquat'][:,list(z['names']).index('FK-Spine'),2]>.021))[0]
 print('active',item,len(active),flush=True)
 for t in active:
  for n,p,q in zip(z['names'],z['Cpos'][t],z['Cquat'][t]):
   b=B[str(n)];b.location=p;b.rotation_quaternion=q
  bpy.context.view_layer.update()
  J=P(obs[0]);K=[tree(P(o),j)for j,o in enumerate(obs)]
  now=P(obs[2]);A=base-base.mean(0);C=now-now.mean(0)
  u,_,vt=np.linalg.svd(A.T@C);err=np.linalg.norm(C-A@u@vt,axis=1).max()
  k=obs[0].data.shape_keys.key_blocks[-1]
  out[item+'_'+str(t)]=dict(mm=2.85*k.value,hits=[len(K[0].overlap(t))for t in K[1:]],brooch_mm=float(err))
print('count',len(out),flush=True)
print('peak',np.max([a['hits']for a in out.values()],axis=0),'brooch',max(a['brooch_mm'] for a in out.values()),flush=True)
print('largest',[(k,q)for k,q in out.items()if q['hits'][0]][:6])
(path/'ribbon.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')
