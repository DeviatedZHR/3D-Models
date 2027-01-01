"""Compute a reusable pose space compressed FEMEND thigh and hip clearance basis from evaluated input samples."""
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
S=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
unit=lambda x:x/np.linalg.norm(x,axis=-1,keepdims=True)
a0=np.load(p/'j0_1.npz')
anchors=[910,911,912,913,914,915,916,917,918,919,920,922,924,926,928,930,932,935,940,944,950,963,978,991,1000,1010,1020,1030,1045,1049,1050,1053,1055,1057,1059,1060,1061,1062,1063,1064,1065,1066]
A=[];D=[]
def field(i):
 V=a0['a'+str(i)];X=a['a'+str(i)];x,y,z=V.T
 J=np.stack([u['a'+str(i)]-X for u in samples[1:]],axis=2)
 theta=.5*sum(a['input'][:2])
 raw=x/150
 fwd=S(y,32,-88)
 side=S(abs(x),48,156)
 plane=S(z,730,900)*S(z,1144,1054)
 need=S(theta,.82,1.12)
 yfold=S(y,45,-76)
 d=np.zeros_like(X)
 sideband=S(np.abs(x),58,150)
 for h,k in [(1,'L'),(-1,'R')]:
  H=a['Thigh.'+k];T=unit(a['Knee.'+k]-H);N=unit(np.cross(T,[1,0,0]));U=np.cross(N,T)*h
  u,t,r=((X-H)@axis for axis in (U,T,N))
  w=S(x*h,-25,25)
  # preserve original wrap on the outside of the thighs; release the middle front fold
  # by removing contact pressure toward the thigh normal.
  radius=96.0 + [0,4,7,8][i]-18*S(t,180,272)
  extra=8*S(t,-35,65)*S(t,175,50)
  r0=radius+extra
  # curved projection normal, preserving pattern spacing toward the hem 
  crest=S(r,-42,67)
  guard=S(u,5,100)
  sideN=(.25+.75*(1-crest))*guard
  hv=1.0-sideN*.81
  uv=sideN*1.8
  p0=np.maximum(0.,u)
  gap=np.sqrt((r*hv+p0*uv)**2+(hv*hv+uv*uv)*np.maximum(0,r0*r0-(p0**2+r**2)))
  step=np.maximum(0.,gap-(r*hv+p0*uv))/(hv*hv+uv*uv)
  step*=S(y,45,-58)*S(t,-20,62)*S(t,324,241)*S(z,1140,1062)
  # Smooth the compression zone. Move the skirt out over the hip instead of pinching it at the fold.
  corr=(z-950)
  panel0=168-.75*corr+.0008*corr*corr-40*guard
  gt=S(step,0,22)*S(z,832,896)*S(z,1080,1002)*S(y,-5,-83)
  fixT=(panel0-t)*gt*.54
  d+=w[:,None]*(step[:,None]*(hv[:,None]*N+uv[:,None]*U)+fixT[:,None]*T)
 return np.linalg.solve(J,d[...,None])[...,0]*need
for t in anchors:
 samples=[np.load(p/f'j{j}_{t}.npz') for j in range(4)]
 a=samples[0];A.append(a['input']);D.append(np.vstack([field(i)for i in range(4)]))
 for b in samples:b.close()
A=np.array(A);D=np.array(D)
X=np.c_[A[:,0:2].mean(1),A[:,3],A[:,4]]
scale=np.array([.106,.055,.056])
def K(x):return np.exp(-np.sum(((x[:,None]-X[None])/scale)**2,-1))
x=K(X)
W=np.linalg.solve(x+.005*np.eye(len(X)),D.reshape(len(X),-1))
u,q,v=np.linalg.svd(D.reshape(len(D),-1),full_matrices=False)
L=15
coeff=W@v[:L].T
gain=np.max(np.abs(x@coeff),axis=0)*1.24
coeff/=gain
delta=(v[:L]*gain[:,None]).reshape(L,-1,3)
print('max(local mm)',np.linalg.norm(D,axis=-1).max(),'error max(mm)',np.linalg.norm(D-(x@coeff@delta.reshape(L,-1)).reshape(D.shape),axis=-1).max())
np.savez_compressed(p/'thigh.npz',X=X,scale=scale,W=coeff,delta=delta*.001)

