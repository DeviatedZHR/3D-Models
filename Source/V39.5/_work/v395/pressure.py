"""Unilateral soft contact using coarse cylindrical cuff cages. Positions in mm.
A single local barrier projected with material-dependent compliance, not an XPBD cloth simulation."""
import numpy as np,sys,json
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,gaussian_filter1d,minimum_filter
from scipy.sparse import coo_matrix
v=Path(__file__).resolve().parent
a=np.load(v/(sys.argv[1]+'.npz'));X=a['X'].astype('d');X0=X[0];X=X[1:];N=a['N'];N[14:]+=X.shape[1]-N[-1];J=a['J'];T=a['T'];m=a['M'];n=len(T)
def sl(k):return slice(N[k],N[k+1])
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(norm(x),1e-6)[...,None]
def sat(x):return np.clip(x,0.,1.)
def sm(x):
 x=sat(x);return x*x*(3.-2*x)
def ramp(x,l,h):return sm((x-l)/(h-l))
def invframe(k):return J[1:,k,:3,:3]@np.linalg.inv(J[0,k,:3,:3])
def rings(pos,w,frame): 
 c=(pos-w)@frame
 z=c[:,0];r=norm(c[:,1:]);theta=np.arctan2(c[:,2],c[:,1])
 return z,r,theta
def wrist(j,h):
 w=j[5*h+1,:3,3]*1000
 axis=unit(w-j[5*h+2,:3,3]*1000);base=j[5*h,:3,2]
 cut=unit(np.cross(axis,base))
 return w,np.stack([axis,cut,np.cross(axis,cut)],1)
def interp(M,z,t):
 i=np.clip((z+272)/14,0,21-.001);j=(t*12/np.pi)%24;I=i.astype(int);K=j.astype(int);u=i-I;b=j-K
 return (M[I,K]*(1-u)+M[I+1,K]*u)*(1-b)+(M[I,(K+1)%24]*(1-u)+M[I+1,(K+1)%24]*u)*b
def cage(P,w,F):
 z,r,t=rings(P,w,F)
 ok=(z>=-273)&(z<34)&(r<125)
 i=np.round((z[ok]+272)/14).astype(int).clip(0,21);k=np.round(t[ok]*12/np.pi).astype(int)%24
 A=np.full((22,24),126.);np.minimum.at(A,(i,k),r[ok])
 A=minimum_filter(A,(3,3),mode=('nearest','wrap'))
 return gaussian_filter(A,(.8,1.1),mode=('nearest','wrap'))
def adjacency(k):
 # weld geometrically coincident edge loops on the solver proxy only
 x=X0[sl(k)];f=a[str(k)];u=np.unique(x.round(1),axis=0,return_inverse=True)[1].reshape(-1)
 i,j=u[f].ravel(),u[f[:,[1,2,0]]].ravel()
 edges=np.unique(np.c_[np.r_[i,j],np.r_[j,i]],axis=0)
 i,j=edges.T;size=max(u)+1
 A=coo_matrix((np.ones(len(i)),(i,j)),shape=(size,size)).tocsr()
 A=A.multiply(1./np.maximum(1.,A.sum(axis=1))).tocsr()
 lift=coo_matrix((1./np.bincount(u)[u],(u,np.arange(len(u)))),shape=(size,len(u))).tocsr()
 return lambda y:A.dot(lift@y)[u]
adj={k:adjacency(k)for k in (0,1,2,4,5,6,8,9,10)}
def damp(k,x,c):
 for _ in range(c):x=.59*x+.41*adj[k](x)
 return x
def apply_sleeve(x,j,h):
 w,Q=wrist(j,h);i=h*4
 # Triangular barycentres close sparse holes in the pressure samples.
 g=x[N[8]:N[11]];mid=x[tri].mean(1)
 A=cage(np.vstack([g,mid,x[sl(15)]]),w,Q)
 out=[]
 for l in range(3):
  k=i+l;pt=x[sl(k)];z,r,t=rings(pt,w,Q)
  rho=interp(A,z,t)
  cap=[36.,32.,29.5][l]+ramp(-z,80,196)*([1.,6.,0.][l])
  d=np.maximum(r-rho+4,0)
  mag=np.minimum(d*.91,np.maximum(r-cap,0)*.97)*ramp(z,-254,-139)*ramp(z,15,-25)
  if l==1:
   u,_,_=rings(X0[sl(k)],*wrist(J[0],h))
   mag=np.minimum(mag,19.)*ramp(u,-242,-132)*ramp(r,102,69)
  mag=np.minimum(mag,[37.,18.,4.][l])
  if l==1:mag*=ramp(-z,97,123)+.38*ramp(-z,75,92)*(1-ramp(-z,97,123))
  # The cuff gives way more readily than its liner. Hold the elbow and the seam.
  bend=-(np.c_[np.zeros(len(z)),np.cos(t),np.sin(t)]@Q.T)*mag[:,None]
  out.append(damp(k,bend,2))
 # Metal translates as a unit with its nearest attachment, no scaling.
 stud=x[sl(i+3)];dist,k=cKDTree(x[sl(i)]).query(stud)
 L=np.exp(-dist/6);dr=(out[0][k]*L[:,None]).sum(0)/L.sum()
 out.append(np.broadcast_to(dr,(len(stud),3)))
 return out
tri=np.concatenate([a[str(k)][::2]+N[k]for k in (8,9,10)])
def garment(x,j,Y):
 P=x[N[8]:N[11]];orig=P.copy()
 pelvis=(j[4,:3,3]+j[9,:3,3])*500
 chest=j[11,:3,3]*1000
 axis=unit(chest-pelvis)
 origin=pelvis+np.outer(np.clip((P-pelvis)@axis,-125,260),axis)
 push=unit(origin-P)
 # Soft lateral relief on hanging panels. For a seated thigh the loaded direction is down.
 hip=sm((792-pelvis[2])/232)
 push=unit(push*(1.-hip*.78)+np.array([0.,0.,-.86])*hip)
 leg=cKDTree(x[sl(14)]);L,idx=leg.query(P)
 MAX=np.minimum(24,np.maximum(0,L-3.8)*.8+1.1)*ramp(X0[N[8]:N[11],2],1190,1050)
 W=np.zeros(len(P))
 for h in range(2):
  w,Q=wrist(j,h)
  z,r,t=rings(P,w,Q)
  f=np.maximum(0,interp(Y[h],z,t)-r+1.8)*ramp(z,-246,-167)*ramp(z,8,-30)
  # Require inward motion to decrease penetration, avoid a flip when the arm crosses the panel.
  V=unit(P-w-np.outer(z,Q[:,0]));f*=ramp((V*push).sum(1),-.3,.58)
  Vh=x[sl(12+h)];d0=cKDTree(Vh[::2]).query(P)[0]
  f=np.maximum(f,np.maximum(0,9.-d0)*1.2)
  W=np.maximum(W,f)
 # When the pelvis approaches the cushion, preserve the safety lining thickness.
 MAX *= 1-.96*sm((824-pelvis[2])/110)*ramp(X0[N[8]:N[11],2],645,800)
 W=np.minimum(MAX,W)
 D=push*W[:,None];res=[]
 for k in (8,9,10):
  b=slice(N[k]-N[8],N[k+1]-N[8])
  E=damp(k,D[b],3)
  res.append(E*np.minimum(1.,(MAX[b]+.2)/np.maximum(.01,norm(E)))[:,None])
 return res
def envelope(P,w,F):
 z,r,t=rings(P,w,F);K=(z>-275)&(z<20)
 i=np.round((z[K]+272)/14).astype(int);k=np.round(t[K]*12/np.pi).astype(int)%24
 out=np.zeros((22,24));np.maximum.at(out,(i,k),r[K]);return -gaussian_filter(minimum_filter(-out,(3,3),mode=('nearest','wrap')),(.6,.9),mode=('nearest','wrap'))
def solve(f):
 x=X[f];j=J[f+1];C=[];Y=[]
 for h in range(2):
  A=apply_sleeve(x,j,h);C+=A
  P=np.vstack([x[sl(h*4)]+A[0],(x[sl(h*4+1)]+A[1])[rings(X0[sl(h*4+1)],*wrist(J[0],h))[0]>-205]])
  Y.append(envelope(P,*wrist(j,h)))
 return np.vstack(C+garment(x,j,Y))
if __name__=='__main__':
 D=[]
 for f in range(n):
  D.append(solve(f))
  if f%100==0:print(int(T[f]),flush=True)
 D=np.array(D);data={};tab={}
 for k in range(11):
  h=(k//4)*5 if k<8 else 10
  d=D[:,sl(k)]
  # Map back to bind space. Axial cages use the evaluated rigid control.
  Z=np.einsum('tnj,tkj->tnk',d,np.linalg.inv(invframe(h)))@m[k].T
  if n>20:
   Z=gaussian_filter1d(Z,.92,axis=0,mode='nearest')
   Z*= (ramp(T,701,707)*ramp(T,1276,1268))[:,None,None]
  B=Z.reshape(n,-1)
  # Thin orthonormal basis, jointly smooth in time and material coordinates.
  ev,Q=np.linalg.eigh(B@B.T);I=np.argsort(-ev);I=I[ev[I]>.003][:([38,36,12,3,38,36,12,3,60,55,42][k])]
  U=Q[:,I];c=np.abs(U).max(0)+1e-7;U/=c
  modes=(U*c**2).T@B
  data['m%d'%k]=modes.reshape(len(I),Z.shape[1],3).astype('f')*.001
  data['u%d'%k]=U.astype('f')
  tab[k]=[len(I),round(float(np.max(norm(Z))),3),round(float(norm((B-U@modes).reshape(Z.shape)).max()),3)]
  print(k,tab[k],flush=True)
 for h in (0,1):
  for k in range(4*h,4*h+3):
   z,r,t=rings(X0[sl(k)],*wrist(J[0],h))
   weight=np.stack([ramp(-z,303,389),ramp(-z,159,272),ramp(-z,47,115)],axis=1)
   data['w%d'%k]=np.diff(np.c_[np.zeros(len(z)),weight,np.ones(len(z))],axis=1).astype('f')
 np.savez_compressed(v/(sys.argv[2]+'.npz'),T=T,names=a['names'][:11],**data)
 (v/(sys.argv[2]+'.json')).write_text(json.dumps(tab,indent=1))
