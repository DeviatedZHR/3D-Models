from pathlib import Path
import sys,bpy,numpy as np,json,time
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
def draft():
 w=np.zeros(1056)
 # Matched left and right crest rows; inside first three rows, outer hem, hood and clasp remain fixed.
 w[[90,91,93,95,159,164,168,171]]=[1.2,2.9,4.6,5.6,6.2,6.4,4.5,1.]
 w[[351,353,354,356,359,247,246]]=[1.,2.8,4.6,5.8,6.2,5.8,2.]
 w[[162,160,155,154,156,167,169]]=[.8,1.8,1.9,1.6,2.0,1.6,.5]
 w[[355,357,358,360,240,239,242]]=[.6,1.3,2.1,2.0,2.2,1.,1.]
 w[[89,92,97,163,166,172,176]]=[1.2,3.5,6.6,7.6,7.5,5.4,2.2]
 w[[350,288,286,254,252,251]]=[1.4,3.8,6.7,7.7,6.5,3.8]
 return w

ch=sys.argv[-1]
D=np.load(T/'hoodGeo.npz');A=dict(np.load(T/'hoodAnim.npz'))
X=np.load(T/'rollFinalB1.npy').astype(float);N=np.tile(np.array([0.,0.,1.]),(172,1))
Z=X.copy();W=draft();P=(W!=0).astype(float)
f=D['0937f']
g=np.load(T/'clothFormal_0937.npz');d=np.load(T/'clothUV_H0937.npz')
gfaces=g['li'][g['idx']];e=np.stack([gfaces,np.roll(gfaces,1,1)],-1).reshape(-1,2)
uv=d['uv'][g['idx']]*d['res']/d['ppm'];base=np.linalg.norm(uv-np.roll(uv,1,1),axis=2).reshape(-1)
sel=(P[e].sum(1)>0);e=e[sel];base=base[sel];dlt=X[:,e[:,0]]-X[:,e[:,1]]
n0=np.linalg.norm(dlt,axis=2)
minl=np.minimum(n0*.989,np.maximum(n0*.6,base[None]/1.96));maxl=np.maximum(n0*1.011,np.minimum(n0*1.64,base[None]/.515))
proj=np.einsum('ijk,ik->ij',dlt,N)
rt=np.sqrt(np.maximum(0.,maxl**2-(n0**2-proj**2)))
lo=-rt-proj;hi=rt-proj
t=minl**2-(n0**2-proj**2);rt=np.sqrt(np.maximum(0.,t))
lo=np.where((t>0)&(proj>0),-proj+rt,lo)
hi=np.where((t>0)&(proj<0),-proj-rt,hi)
bounds=[]
for (i,j),l,h in zip(e,lo.max(0),hi.min(0)):
 bounds.extend([([i,j,i,j],[1.,-1.,0.,0.],h),([i,j,i,j],[-1.,1.,0.,0.],-l)])
f=f[(P[f].sum(1)>0)|((Z[171,f,1].min(1)<5)&(Z[171,f,2].max(1)>1270))]
end=len(f)
for k in ['Dress','0972','Facing','0940']:
 idx=D[k+'f'];p=A[k][171,idx]
 ff=idx[(abs(p[:,:,0]).min(1)<170)&(p[:,:,1].min(1)<17)&(p[:,:,2].max(1)>1260)&(p[:,:,2].min(1)<1410)]
 ids,ii=np.unique(ff,return_inverse=True)
 f=np.vstack([f,ii.reshape(-1,3)+Z.shape[1]])
 Z=np.concatenate([Z,A[k][:,ids]],axis=1)
 W=np.r_[W,np.zeros(len(ids))];P=np.r_[P,np.zeros(len(ids))]

print(len(f),flush=True)
def getpairs(w,fr):
 pairs=[]
 for j in fr:
  v=Z[j]+N[j]*w[:,None]
  tr=b16.tree(v,f[:end]);sh=b16.tree(v,f[end:])
  c=np.array(b16.selfcheck(tr,f[:end]),int).reshape(-1,2)
  x=np.array(b16.hits(tr,sh),int).reshape(-1,2)+[0,end]
  c=np.vstack([c,x]);c=c[P[f[c]].sum((1,2))>0]
  if len(c):pairs.extend([[j,ix,iy]for ix,iy in c])
 return np.array(pairs,int).reshape(-1,3)
def constraints(pairs):
 if not len(pairs):return []
 j,ix,iy=pairs.T
 p,q=f[ix],f[iy]
 v=Z[j[:,None],p];u=Z[j[:,None],q]
 # One vertex or one edge from each triangle projects onto the other.
 rows=[]
 for i in range(3):
  for m in range(3):
   a=v[:,i];b=v[:,i-2];c=u[:,m];d=u[:,m-2]
   A1=np.stack([b-a,c-d,N[j]],2);tol=np.abs(np.linalg.det(A1))>1.e-6;A1[~tol]=np.eye(3)
   t1,t2,diff=np.linalg.solve(A1,(c-a)[...,None])[...,0].T
   coeff=np.stack([1-t1,t1,t2-1,-t2],axis=1)
   ids=np.c_[p[:,i],p[:,i-2],q[:,m],q[:,m-2]]
   ok=tol&(t1>=-1.e-7)&(t1<=1.0000001)&(t2>=-1.e-7)&(t2<=1.0000001)
   for h0 in np.where(ok&(abs(diff)>1.e-6))[0]:rows.append((ids[h0],coeff[h0]*np.sign(diff[h0]),abs(diff[h0])*.76))
 for i in range(3):
  for a,t,ids in [(v[:,i],u,np.c_[p[:,i],q]),(u[:,i],v,np.c_[q[:,i],p])]:
   c,b,d=t[:,0],t[:,1],t[:,2]
   A1=np.stack([c-b,c-d,N[j]],2);tol=np.abs(np.linalg.det(A1))>1.e-6;A1[~tol]=np.eye(3)
   t1,t2,diff=np.linalg.solve(A1,(c-a)[...,None])[...,0].T
   coeff=np.stack([np.ones_like(t1),t1+t2-1,-t1,-t2],axis=1)
   ok=tol&(t1>=-1.e-7)&(t2>=-1.e-7)&(t1+t2<1.0000001)
   for h0 in np.where(ok&(abs(diff)>1.e-6))[0]:rows.append((ids[h0],coeff[h0]*np.sign(diff[h0]),abs(diff[h0])*.7))
 return rows

fr=list(dict.fromkeys([171,37,130,150,160,*range(0,172,6)]));rows=bounds.copy();w=W.copy()
for it in range(16):
 if it:
  pp=getpairs(w,fr);print(it,len(pp),[(int(j),f[a].tolist(),f[b].tolist())for j,a,b in pp[:3]],flush=True)
  if not len(pp):
   if len(fr)<172:fr=list(range(172));continue
   break
  rows+=constraints(pp)
 ids,coeff,rhs=map(np.array,zip(*rows))
 M=np.unique(ids);G=np.zeros((len(ids),len(M)))
 for m in range(4):np.add.at(G,(np.arange(len(G)),np.searchsorted(M,ids[:,m])),coeff[:,m])
 cc=G*P[M];norm=np.square(cc).sum(1).clip(1.e-10)
 y=w[M]
 for jt in range(3000):
  overflow=G@y-rhs;ix=overflow.argmax()
  if overflow[ix]<1.e-6:break
  y-=cc[ix]*overflow[ix]/norm[ix]
 w[M]=y
delta=w[:1056,None]*N[171]
print('changed',[(int(i),round(float(W[i]),2),round(float(w[i]),3)) for i in np.where(abs(W-w)>.05)[0]],flush=True)
np.savez(T/('ridge'+ch+'.npz'),delta=delta,ix=D['0937m'])
np.savez(R/'Tools/ridgeFinish.npz',delta=delta,ix=D['0937m'])



