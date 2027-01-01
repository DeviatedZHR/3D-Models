"""Match the first and last stance with V64 foot anchors. Change offsets while the foot is in flight only."""
import numpy as np
from scipy.spatial.transform import Rotation
from bvh385 import axis,deform,length,unit
def adapt(d,rig,walking):
 n=len(d['yaw']);spine=np.array([0.,-.02848,1.03907])
 R=lambda a:axis(0,0,a)
 root=d['root'].copy();yaw=d['yaw']
 sl=np.arange(n)
 # Fix differences from the turn-in-place calibration by yaw and ankle-space fitting.
 if not walking:
  root[:,:2]-=root[0,:2].copy()
 softness=lambda x:(lambda u:u*u*(3.-2.*u))(np.clip(x,0.,1.))
 # Use true joint lengths, not Euclidean interpolation of the skinned legs.
 caps=[];legs={}
 for side,sgn in [('L',1.),('R',-1.)]:
  h,k,a,t=rig['leg'+side];A=length(k-h);B=length(a-k)
  H=spine+deform(d['pel'],h-spine)
  offset=a+[-.005*sgn,-.013*sgn,0.]
  q=np.deg2rad(4.6*sgn+.8)
  if not walking:
   G=np.tile(offset,(n,1));F=R(np.full(n,q))
  else:
   G=d['goal'+side].copy();F=R(yaw)@d['foot'+side];sole=rig['sole'+side]
   height=np.maximum(0.,d['flight'+side])
   for start,sg in ((0,1),(n-1,-1)):
    # Accumulate phase over actual flight windows only. Correcting a
    # stationary insole while it carries weight would produce foot slide.
    ixs=(start+sg*np.arange(n))
    flight=d['flight'+side][ixs]
    mid=np.argmax(flight[:min(26,n)])
    zero=np.flatnonzero(flight[mid:]<=.002)
    end=min(n-1,mid+int(zero[0]) if len(zero) else mid+8)
    beg=np.flatnonzero(flight[:mid+1]<=.002)
    first=int(beg[-1]) if len(beg) else 0
    u=softness((np.arange(n)-first)/max(1,end-first))
    w=(1.-u)[ixs.argsort()]
    target=R(yaw[start])@offset+np.r_[root[start,:2],0.]
    targetM=R(np.array([yaw[start]+q]))[0]
    dv=Rotation.from_matrix(targetM@F[start].T).as_rotvec()
    delta=Rotation.from_rotvec(w[:,None]*dv).as_matrix()
    G+=w[:,None]*(target-G[start])
    if d['flight'+side][start]>.00008:height*=1.-w
    F=delta@F
    G[:,2]=-(sole@F.transpose(0,2,1))[:,:,2].min(1)+height
   # A stylised boot extends the recorded heel. At the end of a flight,
   # smoothly return its tangent velocity towards that of the planted sole.
   clearance=G[:,2]+(sole@F.transpose(0,2,1))[:,:,2].min(1)
   support=clearance<=.00008
   j=0
   while j<n:
    if support[j]:j+=1;continue
    begin=j
    while j<n and not support[j]:j+=1
    if j+1>=n or j-begin<4:continue
    last=G[j,:2]-G[j-1,:2]
    tangent=G[j+1,:2]-G[j,:2]
    if np.linalg.norm(last)<=np.linalg.norm(tangent)+.005:continue
    amp=np.clip(1.-np.linalg.norm(tangent)/max(.001,np.linalg.norm(last)),0.,1.)
    width=min(5,j-begin);ids=np.arange(j-width,j)
    scale=softness(np.arange(width)/(width-1))
    G[ids,:2]+=.73*scale[:,None]*(last-tangent)
    G[ids,2]+=scale*.0038*amp
  rel=deform(R(-yaw),G-np.c_[root[:,:2],np.zeros(n)])-H
  caps.append(rel[:,2]+np.sqrt(np.maximum(.001,(A+B)**2-(rel[:,:2]**2).sum(1)))-.00065)
  legs[side]=H,A,B,G,F
 cap=np.minimum(*caps)
 from scipy.ndimage import gaussian_filter1d
 root[:,2]+=np.minimum(0.,cap-root[:,2])
 root[:,2]=np.minimum(cap,gaussian_filter1d(root[:,2],.62))
 d['root']=root
 for side,sgn in [('L',1.),('R',-1.)]:
  H,A,B,G,F=legs[side]
  V=deform(R(-yaw),G-root)-H;u=unit(V);dist=length(V)
  radius=(dist*dist+A*A-B*B)/(2*dist)
  shoe=R(-yaw)@F;heading=np.arctan2(shoe[:,1,0],shoe[:,0,0])
  pole=deform(R(.55*heading+sgn*.036),[0,-1.,0])
  pole=unit(pole-u*(pole*u).sum(1)[:,None])
  K=H+u*radius[:,None]+pole*np.sqrt(np.maximum(0.,A*A-radius**2))[:,None]
  d['K'+side]=K;d['thigh'+side]=unit(K-H);d['shin'+side]=unit(H+V-K)
  d['foot'+side]=shoe;d['goal'+side]=G
 return d
