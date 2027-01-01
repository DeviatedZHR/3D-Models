import numpy as np,sys
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.optimize import minimize
root=Path(__file__).resolve().parents[1];p=root.parent/'V53.15';temp=root.parent/'V53.16/Temp'
co=np.load(temp/'D1_coat.npz');C=co['p'].astype(float);f=co['f'][171];f=f[f.sum(1)>0];d=np.load(temp/'D1_dress.npz')['p']
q=np.load(p/'Tools/fit15.npz');a=np.load(p/'Temp/trace.npz')
m=cKDTree(a['s8_171']).query(a['s7_171'])[1];rev=np.unique(m,return_index=True)[1]
t=m[f];g=d[:,153];P=C[171,rev];X=abs(P[:,0]);Y=P[:,1];Z=P[:,2];x=P[:,0]
V=C[37,rev]
def norm(p):return np.linalg.norm(p,axis=-1)
def soft(s):
 a=np.clip(s,0,1);return a*a*(3-2*a)
def bias():
 R=norm(P[:,:2]+[0,38]);az=np.arctan2(Y+38,X)
 b=np.zeros_like(P)
 for j in np.flatnonzero((X>58)&(Y>-46)&(Y<36)&(Z>1113)&(Z<1220)):
  u=(Z-Z[j])/42;v=(az-az[j])*3.35
  w=np.exp(-u*u-v*v)*(Z<1220)*(Z>1095)*(X>30)
  a=np.c_[np.ones_like(u),u,v,u*u,u*v,v*v]
  val=np.linalg.solve(a.T@(a*w[:,None]),a.T@(w*R))[0]
  gain=soft((X[j]-58)/16)*soft((Y[j]+46)/23)*soft((36-Y[j])/19)*soft((Z[j]-1113)/37)*soft((1220-Z[j])/22)
  b[j,:2]=gain*np.clip(val-R[j],-6.75,5.75)*(P[j,:2]+[0,38])/R[j]
 return b*.84*soft((Z-1163.)/13.)[:,None]
def solve(B):
 # Local edge stretch constraint on shoulders and back. Smooth displacements near protected sleeve openings.
 s=P+B;u=V+B
 edges=np.unique(np.sort(t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0)
 r=soft((Z-1093)/31)*soft((1362-Z)/42)*soft((161-X)/30)
 r*=np.maximum(soft((Y+90)/33),soft((1163-Z)/30))*soft((X-18)/42)
 active=np.where(r>.01)[0]
 l,h=edges[np.max(r[edges],axis=1)>.01].T
 length=norm(s[l]-s[h])
 valid=length>.35
 l,h=l[valid],h[valid];length=length[valid]
 move=u[l]-u[h]
 a,b,c=P[t].transpose(1,0,2);area=norm(np.cross(a-b,c-b))
 indices=np.sort(t[:,[[0,1],[1,2],[2,0]]],axis=-1)
 code=indices[:,:,0]*10000+indices[:,:,1]
 allids,ids=np.unique(code.ravel(),return_inverse=True)
 eids=np.searchsorted(allids, l*10000+h)
 weights=np.bincount(ids,area.repeat(3))
 importance=weights[eids]/np.maximum(length**2,1)
 strength=np.clip(importance,0.05,8)
 W=(area/1.2)*np.minimum((Z[t].mean(1)-1070)/35,1).clip(0,1)
 facecodes=np.searchsorted(allids,code)
 links=np.full(len(allids),len(length))
 links[eids]=np.arange(len(length));links=links[facecodes]
 
 cost=.098/np.maximum(.08,r)**2
 # Encourage tangent displacement with local projection outward.
 nb=np.copy(u)
 nb[:,:2]=np.c_[u[:,0],u[:,1]+38]
 nb[:,2]=0;nb/=np.maximum(norm(nb)[:,None],.01)
 D=np.zeros_like(u)
 def fn(vec):
  D[active]=vec.reshape((-1,3))
  diff=D[l]-D[h];d=move+diff;cur=norm(d)
  out=(D*nb).sum(1);inside=np.minimum(out+.5,0)
  stretch=np.maximum(cur-1.15*length,0)+np.minimum(cur-.68*length,0)
  k=.05*np.clip(13/np.maximum(length,1),.7,4)
  loss=(strength*stretch**2).sum()+np.sum(k[:,None]*diff**2)+np.sum(D**2*cost[:,None])+.29*np.sum(inside**2)
  deriv=(stretch*strength/np.maximum(cur,1.e-6))[:,None]*d+k[:,None]*diff
  grad=D*cost[:,None]+.29*inside[:,None]*nb
  for i in range(3):grad[:,i]+=np.bincount(l,deriv[:,i],minlength=len(P))-np.bincount(h,deriv[:,i],minlength=len(P))
  ratios=np.r_[cur/np.maximum(length,1.1),0][links]
  maxedge=np.argmax(ratios,1)
  scale=.043
  chosen=links[np.arange(len(t)),maxedge]
  s1=(ratios.max(1)-1.134)/scale
  potential=.5*(1+np.tanh(s1))
  loss+=np.sum(W*potential)
  force=np.bincount(chosen,W*potential*(1-potential)/scale,minlength=len(length)+1)[:-1]/np.maximum(length,1.1)
  grad2=force[:,None]*d/np.maximum(cur[:,None],1.e-5)
  for i in range(3):grad[:,i]+=np.bincount(l,grad2[:,i],minlength=len(P))-np.bincount(h,grad2[:,i],minlength=len(P))
  return loss,2*grad[active].ravel()
 ans=None
 sub=active
 boundary=(8.8*r[active]).repeat(3)
 ans=minimize(fn,np.zeros(len(active)*3),jac=True,bounds=np.c_[-boundary,boundary],method='L-BFGS-B',options=dict(maxiter=130,ftol=1.e-8))
 fn(ans.x);return D
def stats(s,u):
 center=P[t].mean(1);xx,y,z=center.T;x=abs(xx)
 a,b,c=P[t].transpose(1,0,2);area=norm(np.cross(a-b,c-b))
 zones={'front':(x<97)&(y<-73)&(z>1150)&(z<1320),'side':(x>=85)&(x<135)&(y>=-73)&(y<5)&(z>1130)&(z<1295),'belly':(x<83)&(y<-35)&(z>1070)&(z<1150),'back':(x<100)&(y>5)&(z>1130)&(z<1345)}
 e=np.roll(t,1,axis=1)
 d=norm(s[t]-s[e]);r=(norm(u[t]-u[e])/np.maximum(d,.01))*(d>1)
 return {name:np.round((area[mask&(r.max(1)>1.2)].sum()/area[mask].sum()*100,np.percentile(r[mask],95)),2).tolist()for name,mask in zones.items()}
if __name__=='__main__':
 D=solve(np.zeros_like(P))
 # avoid displacing the sleeve/coat transition, limit inward motion
 D*=soft((1332-Z)/37)[:,None]
 D[:,1]=np.where(Y>5,np.maximum(D[:,1],0.),D[:,1])
 print(stats(P,V),norm(D).max())
 for gain in [.35,.5,.65,.8,1.]:
  print(gain,stats(P,V+D*gain))
 d=np.load(root.parent/'V53.16/Tools/side16.npz')
 flow=d['flow'];cut=d['smooth']
 mask=soft((P[m,2]-1091)/24.)
 np.savez(root/'Tools/flow541.npz',flow=flow,mask=mask,change=D[m],smooth=cut)

