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
for j in range(153*8,164*8+1):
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
 h=[]
 for a,b in [(0,0),(1,1),(2,2),(0,1),(0,2),(1,2),(0,3),(0,4),(0,6),(0,7),(1,7)]+[(m,8)for m in range(7)]+[(0,9),(0,10)]:
  z=selfcheck(tr[a],ff[a])if a==b else hits(tr[a],tr[b])
  if not len(z):continue
  u,v=ff[a][z[:,0]],ff[b][z[:,1]]
  m=np.linalg.norm(p[a][u][:,:,None,:]-p[b][v][:,None,:,:],axis=-1).min((1,2))>.0005
  if m.any():
   ids=np.column_stack([u[m]+ix[a],v[m]+ix[b]])
   print('flag',j/8,labs[a],labs[b],len(ids),ids[0].tolist(),flush=True)
   keys.extend(ids);vv.extend([w]*len(ids));out.extend(X[ids])
 if j%80==0:print('T',j/8,len(keys),round(time.time()-r,1),flush=True)
np.savez(temp/'between.npz',keys=keys,vv=vv,out=out)
print('done',len(keys),flush=True)
