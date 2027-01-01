"""Preserve presses where room remains. Revert only neighbouring textile vertices at risk of crossing skin."""
from pathlib import Path
import numpy as np,json,bpy,sys,time
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:];ts=time.perf_counter()
a=np.load(p/'input.npz');N=a['N'];A=a['X'];X=A[1:];R=A[0];T=a['T']
D=np.load(p/'v2.npy')
F=[a['F'+str(k)]for k in range(22)]
def sl(i):return slice(N[i],N[i+1])
def tri(x,f):return BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)
Q=slice(N[6],N[9]);FQ=np.vstack([F[k]+N[k]-N[6]for k in (6,7,8)])
skin=np.vstack([F[k]+N[k]-N[17]for k in (17,18,20,21)])
def norm(q):return np.sqrt((q*q).sum(-1))
def ss(u):u=np.clip(u,0.,1.);return u*u*(3.-2.*u)
def blur(x,k):
 w=np.asarray(k);w=w/w.sum();u=np.pad(x,((len(k)//2,)*2,)+((0,0),)*(x.ndim-1),mode='edge')
 return sum(q*u[i:i+len(x)]for i,q in enumerate(w))
# Distributed clearance guard in the original surface domain.
def neighbors(ids,Y):
 tr=KDTree(len(ids))
 for i,q in enumerate(Y[ids].tolist()):tr.insert(q,i)
 tr.balance()
 return np.array([tr.find_nearest(q)[2] if hasattr(tr,"find_nearest")else tr.find(q)[2]for q in Y.tolist()])
xrest=R[Q];mask=np.ones((len(X),len(xrest)),'f');log=[]
# Avoid rapidly switching lateral projections.
D[:,Q]=blur(D[:,Q],[.16,1.,.16])
for sweep in range(4):
 count=0;old=mask.copy()
 for i,x in enumerate(X):
  Y=x[Q];g=D[i,Q];body=tri(x[N[17]:N[22]],skin)
  for _ in range(6):
   u=mask[i];Z=Y+g*u[:,None];s=tri(Z,FQ)
   cuts=s.overlap(body)
   if not cuts:break
   ids=np.unique(FQ[np.asarray(cuts)[:,0]])
   length=norm(g[ids]);g0=g[ids]/np.maximum(1.e-4,length[:,None])
   w=u[ids];lim=w.copy()
   for m,(v,h)in enumerate(zip(Y[ids].tolist(),g0.tolist())):
    b=body.ray_cast(v,h,float(length[m]*w[m]+1.8))[3]
    if b is not None and length[m]>.05:lim[m]=min(w[m],max(0.,(b-1.65)/length[m]))
   take=np.maximum(.0,w-lim)
   fall=min(.96,max(.145,np.percentile(take,90)+.015))
   # Use soft shoulder in rest space, including duplicate vertices and nearby seam partners.
   ids=ids[(take>0.001)]if take.max()>.01 else ids[length>.01]
   if not len(ids):break
   dist=neighbors(ids,xrest)
   wt=1.-ss((dist-3.)/29.)
   mask[i]=np.maximum(0.,mask[i]-fall*wt)
   count+=1;log.append([sweep,int(T[i]),len(cuts),round(float(fall),4)])
 if count==0:break
 update=old-mask
 for delta,factor in [(1,.64),(2,.23),(3,.048)]:
  mask[delta:]=np.minimum(mask[delta:],old[delta:]-factor*update[:-delta])
  mask[:-delta]=np.minimum(mask[:-delta],old[:-delta]-factor*update[delta:])
 np.clip(mask,0.,1.,out=mask)
 print('sweep',sweep,count,round(time.perf_counter()-ts,1),flush=True)
D[:,Q]*=mask[:,:,None]
print('fraction',np.percentile(mask,[0,1,10,90]),flush=True)
# Move studs and their trim as connected rigid islands.
f=F[14];nc=len(R[sl(14)]);groups=[{i}for i in range(nc)]
for a0,b,c in f:
 g=groups[a0]|groups[b]|groups[c]
 for z in g:groups[z]=g
ids=np.array([norm(xrest-q).argmin()for q in R[sl(14)]])
for g in set(tuple(sorted(x))for x in groups):
 selected=np.array(g);idx=ids[selected]
 D[:,sl(14)][:,selected]=D[:,Q][:,idx].mean(1)[:,None]
np.save(p/'v3.npy',D);(p/'settle.json').write_text(json.dumps(log))
