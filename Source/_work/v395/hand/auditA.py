from pathlib import Path
import numpy as np,bpy,sys,json,runpy
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path.parent/'approved.blend'),load_ui=False,use_scripts=False)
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
obs=g+hands+sleeves+ms[:3]+[sel(n) for n in ("31 · 连肩长袖.L","31 · 连肩长袖.R","31 · 白色内袖.L","31 · 白色内袖.R","肩颈 · 挂领","31 · 肩部翻领","31 · 立领","双腿 ·")]
dg=bpy.context.evaluated_depsgraph_get();F=[np.array([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in obs];fl=[f.tolist()for f in F]
s.frame_set(1)
bone=lambda:np.array(r.matrix_world@B['V36-Rigid-Chest'].matrix);ini=bone()
def tree(A,index):return BVHTree.FromPolygons(A.tolist(),fl[index],all_triangles=True)

sol=json.loads((path/'satin.json').read_text('utf8'))
N=np.array([q['before']for q in sol])
out={}

meta={'objects':[o.name for o in obs],'source':'approved.blend','scene':s.name,'fps':s.render.fps,'frames':list(range(701,1277))}
for f in meta['frames']:
 s.frame_set(f)
 X=[P(o)for o in obs];Z={};hits={};dep={}
 bounds=[(a.min(0),a.max(0))for a in X]
 def check(i,h,t):
  u,v=bounds[i];a,b=bounds[h]
  if np.any(b<u) or np.any(a>v):return []
  if h not in Z:Z[h]=tree(X[h],h)
  return t.overlap(Z[h])
 before=N[:,f-701,:]
 after=np.zeros((3,3),int)
 for i in (8,9,10):
  tr=tree(X[i],i)
  for h in list(range(i))+list(range(11,len(obs))):
   a=check(i,h,tr);n=len(a)
   if not n:continue
   key=f'{i}-{h}';hits[key]=n
   if (h<8 or (h<10 and i==10)):after[i-8,0 if h<4 else 1 if h<8 else 2]+=n
   if h in (4,5,6,7):
    seeds=np.unique(F[i][np.array(a)[:,0]]);mask=np.zeros(len(X[i]),bool);mask[seeds]=True
    mask[F[i][np.any(mask[F[i]],axis=1)].ravel()]=True
    vp=X[i][mask];near=[Z[h].find_nearest(v) for v in vp];d=np.sum((vp-np.array([t[0]for t in near]))*np.array([t[1]for t in near]),axis=1)
    dep[key]=round(float(np.maximum(-d,0).max()),3)
 out[str(f)]={'original':before.tolist(),'after':after.tolist(),'pairs':hits,'normal_patch_mm':dep}
 if f in (946,955,960,970,980,990,1000,1005,1010,1020,1030):
  stats=[]
  for j,h in enumerate("LR"):
   M=np.array(B['IK-Wrist.'+h].matrix);W=M[:3,3]*1000;R=M[:3,:3];Q=X[4+j];q=(Q-W)@R
   samples=Q[(q[:,1]>24)&(q[:,1]<70)&((1-2*j)*q[:,0]<-4)]
   for k in range(3):
    if k not in Z:Z[k]=tree(X[k],k)
   z=np.array([min(Z[k].find_nearest(v)[3]for k in range(3))for v in samples])
   if len(z):stats.append(dict(n=len(z),min_mm=float(z.min()),p10_mm=float(np.percentile(z,10)),mid_mm=float(np.median(z)),palm_z=float((-1+2*j)*R[2,0])))
  out[str(f)]["palmar_patch"]=stats
 if f in (701,740,750,844,915,920,944,1056,1058,1060,1065,1192) or f%50==0:print(f,'before',before.sum(1).tolist(),'after',after.sum(1).tolist(),hits,flush=True)
print('sum checks',len(out),[np.array([q[k]for q in out.values()]).sum((0,1)).tolist()for k in ('original','after')],flush=True)
(path/'auditA.json').write_text(json.dumps(dict(meta=meta,checks=out),ensure_ascii=False,indent=1),'utf8')

runpy.run_path(str(path/'reportA.py'))
