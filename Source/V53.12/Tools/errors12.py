from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parent))
from b12 import *
from poses12 import weights
sc,oo,src=get12('Z1','disk' not in sys.argv)
labs=labels+['0973','0972','0610','0727']
sample=np.load(temp/'all.npz')
ref=np.load(home/'Tools/field.npy')
ix=sample['ix'];out=[];keys=[];vv=[];sample0=np.load(temp/'shorts.npy')
r=time.time();peak=np.zeros(2)
for j in [i*8 for i in (133,140,144,150,154,160,163,165)]:
 i=j//8
 sc.frame_set(i,subframe=(j%8)/8);dg=C.evaluated_depsgraph_get()
 ang=[src.pose.bones[b+'足D'].matrix.to_quaternion().rotation_difference(src.pose.bones['下半身'].matrix.to_quaternion()).angle for b in ['左','右']]
 w=weights(*ang)
 p=[];ff=[];tr=[]
 for a,n in enumerate(labs):
  v,t=indexed(oo[n],dg)[:2] if n in labels else geom(oo[n],dg)
  if n=='0972':t=t[(v[t,2].min(1)<1200)&(v[t,2].max(1)>310)]
  p.append(v);ff.append(t);tr.append(tree(v,t))
 X=np.vstack(p);Q=np.einsum('i,ijk->jk',w,ref)
 if j%8==0 and i>=132:
  err=np.max(abs(X[:len(Q)]-Q-sample[str(i)+'p'][:len(Q)]))
  if err>.001:print('err',i,err,flush=True)
  vals=[]
  for a,n in enumerate(labels):
   sl=slice(ix[a],ix[a+1]);u=X[sl]-Q[sl]-sample[str(i)+'p'][sl];k0=np.linalg.norm(u,axis=1);vals.append((n,round(k0.max(),4),sum(k0>.0005)))
  print(i,vals,w,flush=True)

