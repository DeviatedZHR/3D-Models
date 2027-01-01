"""Side-panel pressure pass. Measured palm projections, two compliant shells and local leg clearance."""
import numpy as np
from scipy.ndimage import gaussian_filter,gaussian_filter1d,maximum_filter
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from pathlib import Path
p=Path(__file__).resolve().parent
a=np.load(p/'field.npz');N=a['N'];X=a['X'];J=a['J'];T=a['T'];M=a['M']
def sm(x):
 x=np.clip(x,0.,1.);return x*x*(3-2*x)
def ramp(x,l,h):return sm((x-l)/(h-l))
def sl(k):return slice(N[k],N[k+1])
def mean(v):return v.mean(axis=0)
def norm(a):return np.linalg.norm(a,axis=-1)
def grids(x,h,radius):
 z=np.zeros((135,115));y=np.rint(x[:,1:]*.125).astype(int)+[75,55]
 w=(y.min(1)>=0)&(y[:,0]<135)&(y[:,1]<115)
 np.maximum.at(z,(y[w,0],y[w,1]),(1-2*h)*x[w,0])
 return maximum_filter(z,size=radius)
def sample(z,x):
 y=np.rint(x[:,1:]*.125).astype(int)+[75,55]
 return z[y[:,0].clip(0,134),y[:,1].clip(0,114)]
def cut(t):
 return max(ramp(t,900,908)*ramp(t,935,923), ramp(t,1086,1097)*ramp(t,1276,1266))
V=np.zeros((576,N[12]-N[8],3),'f');G=np.zeros((576,2,3),'f')
for t in T:
 k=t-701;mask=cut(t)
 if not mask:continue
 i=k+1;j=J[i];c=(j[4,:3,3]+j[9,:3,3])*500;g=X[i,N[8]:N[12]]-c;leg=X[i,sl(14)]-c
 for h in range(2):
  s=1-h*2;u=j[5*h+1,:3,3]*1000-c
  if s*u[0]<65:continue
  hand=X[i,sl(12+h)]-c
  L=grids(leg,h,5);z=grids(g,h,6)
  arm=X[i,sl(h*4)]-c
  over=sample(z,hand)-s*hand[:,0];strain=sample(L,hand)+13.-s*hand[:,0]
  contact=sm((np.percentile(over,95)+2)/24)*mask
  amp=contact*np.clip(np.percentile(strain,91),0,16 if t>1082 else 24)
  G[k,h,0]=s*amp
  # Project local cloth around the side of the hand, with a compliant inner shell at the measured thigh.
  patch=hand[(hand[:,2]<u[2]+41)]
  samples=np.vstack([patch[::3],arm])
  # Use a local surface splat, with wider falloff on the garment than on the arm.
  coords=np.rint(samples[:,1:]*.125).astype(int)+[75,55]
  Z=np.zeros((135,115))
  np.maximum.at(Z,(coords[:,0].clip(0,134),coords[:,1].clip(0,114)),np.maximum(0,290-amp-s*samples[:,0]))
  lim=290-sample(gaussian_filter(maximum_filter(Z,size=(13,14)),(4,4)),g)
  target=np.maximum.reduce([sample(L,g)+14,lim-4,np.full(len(g),146.)])
  x=g[:,0]*s
  relief=np.maximum(0,x-target)*ramp(x,135,216)*ramp(g[:,2],225,87)
  V[k,:,0]-=s*contact*np.minimum(relief*.94,65.)
print('live',abs(V).max(),np.mean(np.abs(G[391:546,:,0]),0),flush=True)
np.save(p/'unlock.npy',gaussian_filter1d(G,1.43,axis=0))
data={};r=N[8]
for k in range(8,12):
 n=N[k];end=N[k+1];y=V[:,n-r:end-r];edges=a[str(k)]
 W=np.unique(X[0,n:end].round(1),axis=0,return_inverse=True)[1].reshape(-1)
 q=coo_matrix((1/np.bincount(W)[W],(W,np.arange(len(W))))).tocsr()
 ij=np.unique(np.sort(W[edges[:,[[0,1],[0,2],[1,2]]]].reshape(-1,2),axis=1),axis=0)
 l,b=ij.T;g=coo_matrix((np.ones(len(l)*2),(np.r_[l,b],np.r_[b,l])),shape=(max(W)+1,max(W)+1)).tocsr()
 if k==11:
  from scipy.sparse.csgraph import connected_components
  _,idx=connected_components(g)
  z=idx[W];q2=coo_matrix((1/np.bincount(z)[z],(z,np.arange(len(W))))).tocsr();d=(q2@y[:,:,0].T)[z].T
 else:
  P=g.multiply(1/np.maximum(1,g.sum(axis=1))).tocsr();U=q@y[:,:,0].T
  for _ in range(4):U=.58*U+.42*(P@U)
  d=U[W].T
 d=gaussian_filter1d(d,1.25,axis=0)
 # Recover local X from the small yaw of the rig.
 R=J[1:,10,:3,:3]@np.linalg.inv(J[0,10,:3,:3]);d=d[:,:,None]*np.linalg.inv(R)[:,None,:,0]
 flat=d.reshape(576,-1);eig,Q=np.linalg.eigh(flat@flat.T);I=np.argsort(-eig);I=I[eig[I]>.01][:46];U=Q[:,I];m=np.abs(U).max(0)
 data['u%d'%k]=(U/m).astype('f');data['m%d'%k]=((U*m).T@flat).reshape(-1,len(W),3).astype('f')*.001
np.savez_compressed(p/'sides.npz',**data,T=T,names=a['names'])
