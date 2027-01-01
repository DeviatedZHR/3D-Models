"""Per-joint dynamic diagnostics. All lengths in mm. This uses the project caches."""
from pathlib import Path
import json, sys, numpy as np
R=Path(__file__).resolve().parents[1];U=R/'Temp';A=R/'Audit'
sys.path.insert(0,str(R.parent/'V53.5/Tools'))
import kit535 as k
def load(n):
 if n in ['X','D']:
  f=np.load(R.parent/'V53.10/Temp'/f'pose{n}.npz')
  v=f['v'];faces=f['f'];skin=f['part']==9
  assert np.array_equal(f['frames'],np.arange(172))
  return v,k.edges(faces[skin[faces].all(1)] if skin_only else faces),f['joints']
 folder=U
 f=np.load(folder/(n+'_bones.npz'))
 names=json.loads((R.parent/'V53.9/Audit/bones539.json').read_text('utf8'))['names']
 v=np.load(folder/(n+'.npy'),mmap_mode='r')[:,len(k.v):len(k.v)+len(k.q)]
 if skin_only:
  es=k.edges(k.T)
 else:
  sys.path.insert(0,str(R.parent/'V53.8/Tools'))
  import vis538 as vs
  vs.U=folder
  cv,cf=vs.read_coat(n)
  body=np.load(folder/(n+'.npy'),mmap_mode='r')
  es=k.edges(vs.mesh_arrays(True)[0])
  common=None
  for tri in cf:
   q=tri[tri.any(1)];u=np.minimum(q,np.roll(q,1,axis=1));w=np.maximum(q,np.roll(q,1,axis=1))
   keys=np.unique(u*cv.shape[1]+w)
   common=keys if common is None else np.intersect1d(common,keys,assume_unique=True)
  es=np.vstack((es,np.c_[common//cv.shape[1],common%cv.shape[1]]+body.shape[1]))
  v=np.concatenate([body,cv],axis=1)
  if n=='Y3':
   fac=np.load(U/'Y3_extra.npz');es=np.vstack([es,k.edges(fac['f'][0])+v.shape[1]]);v=np.concatenate([v,fac['p']],axis=1)
 return v,es,f['heads'][:,[f['names'].tolist().index(nm)for nm in names]]
names=json.loads((R.parent/'V53.10/Audit/tracks5310.json').read_text('utf8'))['names']
radii=[130,130,150,87,72]+2*[92,108,90,52,65,136,112,86,81]
out={'names':names,'radii_mm':radii,'scope':'Nearest F000 joint for each skin edge midpoint, clipped to radius, edge >0.5 mm. Null if <20 edges. all_ uses fixed edges of dressed geometry, including underlying layers and excluding variable coat edges. The exposed PMX skin (part 9) excludes face and covered areas. P95 across all F001..171 edge observations in percent. Peak frame by per-frame P95.'}
ref=json.loads((R.parent/'V53.10/Audit/regions5310.json').read_text('utf8'))
for key in ['X','D','all_D','all_X']:out[key]=ref[key]
def L(a):return np.linalg.norm(a,axis=-1)
for n in ['Y0','Y1','Y2','Y3']*2:
 skin_only=n not in out
 v,es,j=load(n)
 d=L(v[0,es].mean(axis=1)[:,None,:]-j[0])
 closest=d.argmin(1)
 lengths=L(v[0,es[:,0]]-v[0,es[:,1]])
 result=[]
 for i in range(23):
  take=(closest==i)&(d[:,i]<radii[i])&(lengths>.5)
  e=es[take]
  row=dict(count=int(take.sum()),p95=None)
  if len(e)>=20:
   q=100*np.abs(L(v[1:,e[:,0]]-v[1:,e[:,1]])/lengths[take]-1)
   s=np.percentile(q,95,axis=1)
   row.update(p95=round(float(np.percentile(q,95)),3),peak_frame=int(np.argmax(s)+1),by_frame=s.astype(float).round(4).tolist())
  result.append(row)
 out[n if skin_only else 'all_'+n]=result
 print(n,[q['p95'] for q in result],flush=True)
(A/'regions5311.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False),'utf8')
