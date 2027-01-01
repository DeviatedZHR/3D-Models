"""Exact triangle BVH on linear-skin cache. Evaluated-vs-reconstructed residual reported per clip.
A/B on cuff edge anchoring only. Uses the identical frozen sampled kinematics, no additional pose keys.
No callback into the master clip, no conditioning on time, outcomes or source names.
"""
from pathlib import Path
import numpy as np,sys,hashlib,json
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
def frame_len(seq):return int(np.count_nonzero(seq))
def norm(x):return np.linalg.norm(x,axis=-1)
def calc(n,check):
 x=p/(n+'_x.npz');y=p/(n+'_y.npz');z=p/(n+'_z.npz')
 a=np.load(x);A=np.load(y);B=A if check else np.load(z)
 X=a['X'][1:];R=a['R'][1:];N=a['N'];t=a['T'];T=len(t)
 ev=json.loads((p/('E_'+n+'.json')).read_text('utf8'))
 assert np.array_equal(t,A['T'])and np.array_equal(t,B['T'])and np.array_equal(t,[r['frame']for r in ev['rows']])
 def sl(k):return slice(N[k],N[k+1])
 def loc(b,k):
  m=b['mode%d'%k];d=b['coef%d'%k]
  return (d@m.reshape(len(m),int(np.prod(m.shape[1:])))).reshape(T,m.shape[1],3)*1000.
 # Only four material groups can change. Refuse to label a broader change as a cuff-only measurement.
 fields=list(range(15));altered=[0,1,12,13];eq={};P={};Q={}
 for k in fields:
  d=loc(A,k);w=loc(B,k)
  eq[k]=float(norm(w-d).max())
  if k not in altered:assert eq[k]<.0005,(k,eq[k])
  if k in (4,5):continue  # preserve-volume liner excluded
  W=a['W%d'%k];I=a['I%d'%k]
  u=X[:,sl(k)].copy();v=u.copy()
  for h in range(T):
   M=np.einsum('nijk,ni->njk',R[h][I],W)
   u[h]+=np.einsum('nij,nj->ni',M,d[h])
   v[h]+=np.einsum('nij,nj->ni',M,w[h])
  P[k]=u;Q[k]=v
 for k in (17,18,20,21):P[k]=Q[k]=X[:,sl(k)]
 groups={'cuff':[0,1],'hardware':[12,13],'panel':[6,7,8],'silk':[9,10,11],'body':[17,18,20,21]}
 topo={}
 for key,ids in groups.items():
  ids0=np.cumsum([0]+[N[k+1]-N[k]for k in ids])
  topo[key]=np.vstack([a['F%d'%k]+j for k,j in zip(ids,ids0)]).tolist()
 def tree(arr,key,h):
  return BVHTree.FromPolygons(np.vstack([arr[k][h]for k in groups[key]]).tolist(),topo[key],all_triangles=True)
 def hits(i,j):return len(i.overlap(j))
 samples=[]
 for h,f in enumerate(t):
  ref={name:tree(P,name,h)for name in ['panel','silk','body']}
  row={'frame':int(f)}
  for tag,arr in [('initial',P),('retested',Q)]:
   c={name:tree(arr,name,h)for name in ['cuff','hardware']}
   row[tag]={i+'_'+j:hits(c[i],ref[j])for i in c for j in ref}
  samples.append(row)
 out={}
 for tag in ('initial','retested'):
  tab={}
  for key in samples[0][tag]:
   seq=np.array([r[tag][key]for r in samples])
   tab[key]=dict(frames=frame_len(seq),pairs=int(seq.sum()),peak=int(seq.max()),frame=int(t[int(seq.argmax())]) if seq.max()else None)
  out[tag]=tab
 validation={}
 for old,new in [('cuff_pan','cuff_panel'),('wrist_hardware','hardware_panel')]:
  truth=np.array([r['cuts'].get(old,0)for r in ev['rows']])
  pred=np.array([r['initial'][new]for r in samples])
  validation[old]=dict(frames_changed=int(np.count_nonzero((truth>0)!=(pred>0))),pairs_abs_error=int(np.abs(pred-truth).sum()),pairs_measured=int(truth.sum()),pairs_predicted=int(pred.sum()))
 out.update(previous=validation,max_delta_local_mm=eq,frames=T,initial_cache=sha(y),base_sampling=sha(x),after_cache=sha(y if check else z),rows=samples)
 print(n,out['previous'],out['initial']['cuff_panel'],out['retested']['cuff_panel'],flush=True)
 if not check:(p/('cuff_'+n+'.json')).write_text(json.dumps(out,default=float,indent=1),'utf8')
args=sys.argv[sys.argv.index('--')+1:]
check=args[0]=='check'
for n in args[1:]:calc(n,check)

