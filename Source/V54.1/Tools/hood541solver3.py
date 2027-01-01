from pathlib import Path
import sys,bpy,numpy as np,json,time
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
import hood541trial as h
ch=sys.argv[-1]
D=np.load(T/'hoodGeo.npz');A=dict(np.load(T/'hoodAnim.npz'));K=['0937','0940','0943']
f={k:D[k+'f'] for k in A}

X=A['0937'].astype(float);Y=A['0940'].astype(float);N=h.fdir(A['Dress'].astype(float))
Z=np.concatenate([X,Y],axis=1);W=np.r_[h.weight('0937',X[171]),h.weight('0940',Y[171])]
P=np.r_[np.ones(X.shape[1]),np.zeros(Y.shape[1])]
P[:X.shape[1]][(X[171,:,1]<53)|(X[171,:,2]<1280)|(abs(X[171,:,0])>119)]=0
P[[1056+14,1056+974,1056+985,1056+15]]=1
f=np.vstack([D['0937f'],D['0940f']+1056]);gf=h.F.copy()
for i,j in zip([32,33,62,63,*range(208,216)],[559,1056+15,450,1056+985,*h.B+1056,*h.U]):gf[h.F==i]=j
f=np.vstack([f,gf])
f=f[(P[f].sum(1)>0)|((Z[171,f,1].max(1)>44)&(Z[171,f,2].max(1)>1250))]
end=len(f)
for k in ['Dress','0972']:
 idx=D[k+'f'];p=A[k][171,idx]
 ff=idx[(abs(p[:,:,0]).min(1)<114)&(p[:,:,1].max(1)>24)&(p[:,:,2].max(1)>1290)&(p[:,:,2].min(1)<1400)]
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
  c=np.vstack([c,x])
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
   for h0 in np.where(ok&(abs(diff)>1.e-6))[0]:rows.append((ids[h0],coeff[h0]*np.sign(diff[h0]),abs(diff[h0])*.92))
 for i in range(3):
  for a,t,ids in [(v[:,i],u,np.c_[p[:,i],q]),(u[:,i],v,np.c_[q[:,i],p])]:
   c,b,d=t[:,0],t[:,1],t[:,2]
   A1=np.stack([c-b,c-d,N[j]],2);tol=np.abs(np.linalg.det(A1))>1.e-6;A1[~tol]=np.eye(3)
   t1,t2,diff=np.linalg.solve(A1,(c-a)[...,None])[...,0].T
   coeff=np.stack([np.ones_like(t1),t1+t2-1,-t1,-t2],axis=1)
   ok=tol&(t1>=-1.e-7)&(t2>=-1.e-7)&(t1+t2<1.0000001)
   for h0 in np.where(ok&(abs(diff)>1.e-6))[0]:rows.append((ids[h0],coeff[h0]*np.sign(diff[h0]),abs(diff[h0])*.7))
 return rows
fr=list(dict.fromkeys([*range(0,172,4),171,37,130,150,129]))
rows=[];w=W.copy()
for it in range(15):
 pp=getpairs(w,fr);print(it,len(pp),[(int(j),f[a].tolist(),f[b].tolist())for j,a,b in pp[:4]],flush=True)
 if not len(pp):
  if len(fr)<172:
   fr=list(range(172));continue
  break
 rows+=constraints(pp);ids,coeff,rhs=map(np.array,zip(*rows))
 M=np.unique(ids);B=np.zeros((len(ids),len(M)))
 for m in range(4):np.add.at(B,(np.arange(len(B)),np.searchsorted(M,ids[:,m])),coeff[:,m])
 cc=B*P[M];norm=np.square(cc).sum(1).clip(1.e-10)
 y=w[M]
 for jt in range(1000):
  overflow=B@y-rhs;ix=overflow.argmax()
  if overflow[ix]<1.e-6:break
  y-=cc[ix]*overflow[ix]/norm[ix]
 w[M]=y
np.save(T/('hood'+ch+'shift.npy'),w[:3359])
print('changed',[(int(i),round(float(W[i]),2),round(float(w[i]),3)) for i in np.where(abs(W-w)>.0001)[0]],flush=True)

