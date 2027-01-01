import numpy as np,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Matrix,Quaternion
U=np.array((0.,0.,1.))
def ss(x,a,b):
 x=min(1.,max(0.,(x-a)/(b-a)));return x*x*(3-2*x)
def unit(v):return v/max(1.e-8,np.linalg.norm(v))
def cast(H,t,n,d=212):
 neg=tuple(-n);return np.array([d-z if (z:=t.ray_cast(r,neg,1.75*d)[3]) is not None else -999. for r in (H+d*n).tolist()])
def shift(v):
 j=np.arange(-6,7);g=np.exp(-.5*(j/1.59)**2);g/=g.sum()
 return np.stack([np.convolve(np.pad(row,(6,6),mode='edge'),g,'valid')for row in v.reshape(len(v),-1).T],1).reshape(v.shape)
def project(H,n,w,E):
 # couple a short wrist arc to translation to reduce the displacement of the arm end effector.
 lever=np.cross(H-w,n)
 force=np.maximum(E,0);j=force.argmax();a=lever[j]
 vec=a*min(force[j]/(130**2+a@a),.247/max(1.,np.linalg.norm(a)))
 delta=np.max(force-np.cross(np.broadcast_to(vec,H.shape),H-w)@n)
 return max(0.,delta),vec
def solve(d):
 X,H,M=d['x'],d['h'],d['m'];start=len(X)
 nt=int(d['nt'][:2].sum());nv=int(d['nv'][:2].sum())
 FL=d['topo'][:nt].tolist();FC=(d['topo'][nt:]-nv).tolist()
 # pos, world rotation log, curl, distal, inter-hand pressure
 targets=np.zeros((len(X),2,10));stats=[]
 for it,(Z,R,A) in enumerate(zip(X,H,M)):
  W=A[:2,:3,3]*1e3;T=A[2:4,:3,3]*1e3
  O=T.mean(0);L=T[0]-T[1];L[2]=0;L=unit(L);F=np.cross(L,U)
  low=ss(O[2],806,562);hh=W[0]-W[1];cls=ss(np.linalg.norm(hh),294,232)
  tr={}
  def bvh(k):
   if k not in tr:tr[k]=BVHTree.FromPolygons((Z[:nv] if not k else Z[nv:]).tolist(),FL if not k else FC,all_triangles=True)
   return tr[k]
  frame=[]
  for j in range(2):
   side=L*(1-2*j);w=W[j];R0=A[j,:3,:3];q=(R[j]-w)@R0;v=w-O
   x=v@side;y=v@F;z=v[2];h=R[j];g=targets[it,j]
   if z>241 or x<3:frame.append([0.]*8);continue
   lap=low*ss(y,137,210)*ss(z,66,144)
   flat=lap*ss(R0[2,0]*(1-2*j),.38,.86)
   crest=low*ss(y,120,192)*ss(z,174,82)
   # limit body test to outer half-space. Side, front and rising support share a continuous local frame.
   proj=max(18.,x-82)
   N=unit(side*proj+F*max(-20.,y-.15*max(0.,790-O[2]))+U*max(0,z-68)*low)
   N=unit(N*(1-lap)+U*lap)
   Msk=q[:,1]>-36;h=h[Msk];q=q[Msk]
   soft=ss(x,96,159)*ss(z,102,30)
   if z<136 or lap>.05:
    V=cast(h,bvh(0),N); C=cast(h,bvh(1),N)
   else:V=C=np.full(len(h),-999.)
   if lap>.73:
    root=(q[:,1]>6)&(q[:,1]<34);palm=(q[:,1]>34)&(q[:,1]<78)&(q[:,2]>-26)
    fingers=(q[:,1]>102)&(q[:,2]>-25);thumb=(q[:,1]>32)&(q[:,2]<-25)
    Y=cast(h,bvh(1),U,93);Zr,Zp,Zf,Zt=[-max(Y[a],default=-999)for a in (root,palm,fingers,thumb)]
    # solve palm support only where the wrist has rotated towards the lap. Thumb and MCP keep their envelope.
    if flat>.03 and max(Zr,Zp)<35 and Zf<95:
     # use the graded finger chain in FK space for candidate contact. The rig's rotational
     # Copy Transforms layer has a blend ratio of 0.25.
     G=d['fps'][it,j,:4];origins=1000*G[:,:,:3,3]
     Rj=[np.where((np.linalg.norm(h[:,None]-origins[None,:,1],axis=2).argmin(1)==k)&(q[:,1]>76)&(q[:,2]>-27))[0] for k in range(4)]
     full=0.;zbest=0.;bestangle=np.zeros(3);best=1e6;bestdz=0.;v0=-min(Zr,Zp,Zt)
     for ang in [0.,.115,.195,.255,.31,.358,.405]:
      X=h.copy()
      for k,idx in enumerate(Rj):
       for e,fac in ((2,.42),(1,.78),(0,.76)):
        c=ang*fac*.75*[.89,1,1.08,1.15][k]
        orig=origins[k,e]
        X[idx]=orig+(X[idx]-orig)@np.array(Quaternion(G[k,e,:3,0],c).to_matrix()).T
      pitch=max(0.,ang-.196)*.67
      vec=pitch*L-pitch*.73*F*(1-2*j)
      if pitch>.0:X=w+(X-w)@np.array(Quaternion(unit(vec),np.linalg.norm(vec)).to_matrix()).T
      yh=cast(X,bvh(1),U,93)
      dz=max(-3.,min(14.,yh.max()+2.05))
      z1,z2,z3,z4=[min(50.,-yh[m].max()+dz)for m in [root,palm,fingers,thumb]]
      score=(z1-2.)**2*.55+(z2-2.)**2+(z3-3.)**2+max(0.,-z4+1)**2+dz**2*.35+ang*ang*21
      if score<best:best=score;bestangle=vec;bestdz=dz;full=ang
     g[2]+=bestdz*flat;g[3:6]=bestangle*flat
     g[6]=max(0.,full-.017)*flat
     g[7]=flat
    g[2]+=max(0.,V.max()+4)
   elif lap<.22 and z<136 and x>40:
    # measured cloth pressure may elicit a local distal response, never a constant spacing threshold
    V1=np.maximum(0.,V+6.3)
    Wt=ss(y,66,188)*ss(z,178,86)*ss(O[2],910,794)
    want=np.minimum(33.,np.maximum(0.,C-52.)*.43)*soft+np.minimum(27.,np.maximum(0.,C-22.)*.46)*Wt
    outer=ss(x,224,188)*ss(z,88,15)*ss(O[2],734,847)
    want=np.maximum(want,np.minimum(21.,np.maximum(0.,C-19.)*.57)*outer)
    e=np.maximum(V1,want);delta,vec=project(h,N,w,e)
    # check post-rotation geometry and prevent hard contact even on poorly aligned approach
    if np.linalg.norm(vec)>1.e-5:
     h2=(h-w)@np.array(Quaternion(unit(vec),np.linalg.norm(vec)).to_matrix()).T+w
     corr=np.max(cast(h2,bvh(0),N))+6.3;delta=max(delta,corr)
    g[:3]+=N*min(delta,94.);g[3:6]+=vec
   frame.append([x,y,z,V.max(),C.max(),lap,flat,soft])
  # separate clasped palms in their measured stacking direction before they intersect
  if cls>.0 and O[2]>734 and min((W-O)@F)>83 and min((W-O)@U)>38:
   n=unit(U+.46*F);sside=unit(np.cross(n,L));B=np.stack([L,sside,n],1)
   a=(R[0]+targets[it,0,:3])@B;b=(R[1]+targets[it,1,:3])@B
   tree=KDTree(len(a))
   for i,pt in enumerate(a.tolist()):tree.insert((pt[0],pt[1],0.),i)
   tree.balance()
   hgap=max((a[i,2]-z-.08*dist**2 for x,y,z in b.tolist()for _,i,dist in tree.find_range((x,y,0.),7.)),default=-999.)
   pressure=min(39.,max(0.,hgap+6.4))*cls
   separation=ss(np.linalg.norm(hh),191,219)*min(6.,pressure*.16)
   targets[it,0,:3]+=L*separation;targets[it,1,:3]-=L*separation
   targets[it,1,:3]+=n*.82*pressure;targets[it,0,:3]-=n*.18*pressure;targets[it,:,8]=pressure
  stats.append(frame)
  if it%100==0:print('solve',it,flush=True)
 # C2-like smoothing and envelope inflation for rapid finger passages through the collision margin
 Q=shift(targets)
 for _ in range(3):
  residual=targets[:,:,:6]-Q[:,:,:6];den=np.linalg.norm(targets[:,:,:3],axis=2)
  valid=(np.sum(residual[:,:,:3]*targets[:,:,:3],axis=2)>0)&(den>2.5)
  Q[:,:,:6]+=shift(residual*(valid[:,:,None]))*.94
 return Q,np.array(stats),targets
if __name__=='__main__':
 p=Path(__file__).parent
 X,S,T=solve(dict(np.load(p/'src.npz')))
 np.savez(p/'controls.npz',q=X,stats=S,raw=T)
 print('peak',np.linalg.norm(X[:,:,:3],axis=-1).max(0))
