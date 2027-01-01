"""Continuous, rest-space elbow/knee/axilla/hip blend. No classifier or clock.
Solver works in mm. Export displacements in world metres after LBS."""
import sys,json,time,hashlib,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'Engine'))
from skin import matrices,bind
from scipy.sparse import coo_matrix,diags
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from numba import njit
def length(x):return np.sqrt(np.maximum(1e-18,np.einsum('...i,...i->...',x,x)))
def unit(x):return x/length(x)[...,None]
def dot(a,b):return np.sum(a*b,-1)
def smooth(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def spos(x,a=3):return .5*(x+np.sqrt(x*x+a*a))
def mul(M,v):return (M@v.transpose(1,0,2).reshape(v.shape[1],-1)).reshape(-1,len(v),3).transpose(1,0,2)
def prep(f,p):
 e=np.column_stack((f.ravel(),np.roll(f,1,axis=1).ravel()))
 v=coo_matrix((np.ones(len(e)),e.T),shape=(len(p),len(p))).tocsr()
 v=v.maximum(v.T)
 return diags(1/np.asarray(v.sum(1)).ravel())@v
body=dict(np.load(D/'body.npz'));pant=dict(np.load(D/'shorts.npz'))
p=body['pos'].astype(float)*1000;reg=body['region'];face=body['faces']
ix=np.flatnonzero((reg<8)|((reg>9)&(p[:,2]>373)))
M=prep(face,p);q=p[ix];regions=reg[ix];x,y,z=q.T
xyz0=bind*1000
xw=body['weights']
@njit(cache=True,nogil=True)
def skin(P,I,W,R,B,b0):
 result=np.zeros((len(R),len(I),3))
 for t in range(len(R)):
  for i in range(len(I)):
   for k in range(4):
    w=W[i,k]
    if w==0:continue
    a=I[i,k]
    for d in range(3):
     x=B[t,a,d]
     for j in range(3):
      x+=R[t,a,d,j]*(P[i,j]-b0[a,j])
     result[t,i,d]+=w*x
 return result
def lbs(data,R,B,indices=None):
 i=slice(None)if indices is None else indices
 return skin(data['pos'][i].astype(float)*1000,data['ids'][i],data['weights'][i],R,B,xyz0)
def fixed_axis(X,origin,up,down,s,fall,ratio,halfwidth):
 # Neutral bending plane. Separate both inner folds using signed material distance
 # from the joint, keeping the back of the joint free to gain volume.
 N=unit(up-down)
 bend=np.clip((1+dot(up,down))/2,0.,1.)
 d=dot(X-origin[:,None],N[:,None])
 sig=np.tanh(s/halfwidth)
 sharp=sig[None,:]
 minimum=s*ratio
 shift=sharp*spos(sharp*(minimum[None]-d),3.5)
 shift+= (1-sharp**2)*(minimum[None]-d)*ramp(bend,.05,.28)[:,None]
 return (shift*fall[None]*ramp(bend,.007,.162)[:,None])[...,None]*N[:,None]
def closest(x,a,b):
 v=b-a
 return a[:,None]+v[:,None]*np.clip(dot(x-a[:,None],v[:,None])/dot(v,v)[:,None],0.,1.)[...,None]
def adapt(R,B):
 n=len(R)
 base=lbs(body,R,B,ix)
 X=base.copy();F=np.zeros((n,len(ix)))
 for side in [0,1]:
  sg=1-2*side;h=101+8*side;a=37+27*side
  P=B[:,h];K=B[:,h+2];A=B[:,h+4]
  upper=unit(P-K);lower=unit(A-K)
  m=(z>722)&(z<1100)&(abs(x)<170)&((regions<=3)|(regions>=10))&(x*sg>-37)
  s=z[m]-895.
  fall=ramp(x[m]*sg,-36,36)*ramp(abs(s),181,101)
  X[:,m]+=fixed_axis(base[:,m],P,R[:,1,:,2],-upper,s,fall,.19,28)
  F[:,m]+=ramp((1-dot(R[:,1,:,2],upper))*.5,.008,.31)[:,None]*fall
  m=(regions>=10)&(abs(z-554)<155)&(x*sg>0)
  s=z[m]-554
  fall=ramp(abs(s),153,88)
  X[:,m]+=fixed_axis(base[:,m],K,upper,lower,s,fall,.20,18.)
  bend=ramp((1+dot(upper,lower))*.5,.02,.52)
  # Retain the patella projection, weighting front and side separately.
  N=unit(upper+lower)
  front=ramp(y[m],-3,-47)*np.exp(-(s/45)**2)
  X[:,m]-=N[:,None]*(bend[:,None]*front*13.)[...,None]
  joint=unit(upper-lower)
  off=X[:,m]-K[:,None]
  spread=off-joint[:,None]*dot(joint[:,None],off)[...,None]
  X[:,m]+=.214*spread*(bend[:,None]*np.exp(-(s/58)**2))[...,None]
  F[:,m]=bend[:,None]*fall
  # Forearm rotation and antecubital fold.
  S=B[:,a];E=B[:,a+2];W=B[:,a+4]
  arm=unit(E-S);fore=unit(W-E)
  t=(q-xyz0[a])@unit(xyz0[a+4]-xyz0[a])
  m=((regions==4+side)|(regions==6+side))&(t>120)
  s=247-t[m]
  fall=ramp(abs(s),112,60)
  X[:,m]+=fixed_axis(base[:,m],E,-arm,fore,s,fall,.275,15)
  bend=ramp((1-dot(arm,fore))*.5,.03,.53)[:,None]
  F[:,m]=bend*fall
  joint=unit(-arm-fore)
  off=X[:,m]-E[:,None]
  spread=off-joint[:,None]*dot(joint[:,None],off)[...,None]
  X[:,m]+=.26*spread*(bend*np.exp(-(s/43)**2))[...,None]
  # Compression under shoulder. Transfer only to the medial contour and upper arm.
  m=((regions<3)|(regions==4+side)|(regions==6+side))&(x*sg>14)&(z<1380)&(z>990)
  local=X[:,m]
  a1=closest(local,S,E);a2=closest(local,E,W)
  near=np.where((length(local-a1)<length(local-a2))[...,None],a1,a2)
  chest=closest(near,B[:,2],B[:,3]+R[:,3,:,2]*142)
  delta=near-chest
  norm=unit(delta)
  radius=length(delta)
  border=np.minimum(80.,radius-24)
  dist=dot(local-chest,norm)
  torso=regions[m]<3
  # Move the rib surface inward against the arm. The contact plane follows
  # the local shoulder, not the character root.
  gap=radius-dist
  tangent=length(local-near+norm*gap[...,None])
  pressure=ramp(tangent,54,19)*ramp(length(local-near),76,39)
  plane=(z[m]-1286.)
  clamp=ramp(plane,4,-40)*ramp(z[m],990,1040)*torso
  reserve=ramp(radius,157,109)
  step=spos(33.-gap,2.)*clamp*pressure*reserve
  X[:,m]-=norm*np.minimum(step,33.)[...,None]
  F[:,m]=np.maximum(F[:,m],reserve*pressure*clamp)
  m=(sg*x>26)&(z>1190)&(z<1380)&((regions<3)|(regions==4+side))
  N=unit(R[:,3,:,2]-arm)
  # Fold across an oblique material line, not the coordinate axes.
  u=R[:,3,:,0]*sg
  sideaxis=unit(arm-R[:,3,:,2]*dot(arm,R[:,3,:,2])[:,None]+u*.13)
  ax=R[:,3,:,2]
  close=ramp(dot(ax,arm),-.18,-.91)
  d=length(q[m]-np.array([108*sg,14,1282]))
  fall=ramp(d,99,25)
  F[:,m]=np.maximum(F[:,m],close[:,None]*fall)
 # Smooth the deformed sheet only inside joint zones.
 G=M[ix][:,ix]
 m=(np.asarray(G.sum(1)).ravel()>.99999)
 F=np.minimum(F,1.)*m
 # Two-pass low-shrink filtering in the pelvis and knee; leave the forearm
 # contact guard independent of the hip correction.
 tail=ramp(z,1018,971)
 for step in range(16):
  mask=F*(1-tail if step>=12 else 1.)
  X+=(.56-.03*tail[None,:,None])*mask[...,None]*(mul(G,X)-X)
  if step<12:X-=.29*(F*tail)[...,None]*(mul(G,X)-X)
 # Body-space separation. Establish a minimum opening between the deltoid
 # and rib cage by comparing their signed distances to the humeral axis.
 for side in (0,1):
  sg=1-2*side;a=37+27*side
  S=B[:,a];E=B[:,a+2];W=B[:,a+4]
  arm=unit(E-S)
  m=(sg*x>16)&(z>969)&(z<1347)&(regions<=3)
  H=X[:,m];G1=G[m][:,m]
  armlow=(regions==4+side)|(regions==6+side)
  centre=B[:,3]
  t=(q-xyz0[a])@unit(xyz0[a+4]-xyz0[a])
  for u in range(3):
   # Align separation with the nearer limb capsule's contact normal.
   e=closest(H,S,E);w=closest(H,E,W)
   near=np.where((length(e-H)<length(w-H))[...,None],e,w)
   radial=near-closest(near,B[:,2]-R[:,2,:,2]*100,B[:,3]+R[:,3,:,2]*125)
   d=unit(radial)
   gap=dot(near-H,d)
   sidegap=length(near-H-gap[...,None]*d)
   fac=ramp(z[m],1288,1244)*ramp(z[m],970,1020)*ramp(x[m]*sg,16,56)
   threshold=37.-np.minimum(26.,sidegap*sidegap/(2.*34))
   amount=np.minimum(17,spos(threshold-gap,1.6))*ramp(sidegap,49,20)*ramp(length(radial),158,111)*fac
   corr=d*amount[...,None]
   for _ in range(2):corr=corr*.43+mul(G1,corr)*.57
   H-=corr*.87
  X[:,m]=H
  # Narrow armhole creases through localized tangent flow.
  d=length(q-np.array([106*sg,12,1270]))
  close=ramp(dot(R[:,3,:,2],arm),.16,-.79)
  h=ramp(d,87,29)
  F1=close[:,None]*h
  for _ in range(23):X+=.48*F1[...,None]*(mul(G,X)-X)
  # Compress just the medial side of the actual soft tissue. The contact
  # direction follows the spine in world space, including forward flexion.
  armids=((regions==4+side)|(regions==6+side))
  pts=X[:,armids];along=t[armids];A=G[armids][:,armids]
  axis=np.where((along<247)[None,:,None],closest(pts,S,E),closest(pts,E,W))
  rib=closest(axis,B[:,2]-R[:,2,:,2]*79,B[:,3]+R[:,3,:,2]*95)
  hip=closest(axis,B[:,1]-R[:,1,:,2]*8,B[:,2])
  delta=axis-rib
  rel=dot(axis-B[:,2:3],R[:,2:3,:,2])
  trunk=ramp(rel,-34,66)[...,None]
  delta=trunk*delta+(1-trunk)*(axis-hip)
  norm=unit(delta)
  pressure=ramp(length(delta),182-37*trunk[...,0],108-14*trunk[...,0])
  gate=ramp(along,18,58)*ramp(along,419,355)
  facing=ramp(dot(pts-axis,norm),11,-25)
  press=pressure*gate[None]*(.29+.71*facing)
  v=norm*(press*(9+8*ramp(along,228,309)[None]))[...,None]
  for _ in range(5):v=.47*v+.53*mul(A,v)
  X[:,armids]+=v
  # Preserve inside shoulder order along the medial crease.
  rootdist=length(q-np.array([109*sg,17,1277]))
  mask=ramp(rootdist,72,24)[None]*close[:,None]
  # Unroll the concave side of the armpit under humeral adduction.
  underarm=length(q-np.array([110*sg,0,1262]))
  fold=ramp(underarm,88,27)[None]*close[:,None]
  for _ in range(8):X+=.53*fold[...,None]*(mul(G,X)-X)
  # The tangential derivative of the rest armpit is retained in the chest frame,
  # even under extension of the shoulder towards the back.
  ids0=(underarm<114)&((regions==4+side)|(regions<3))
  N=R[:,3,:,0]*sg
  axdist=dot(X[:,ids0]-S[:,None],N[:,None])
  target=(q[ids0,0]*sg-110)*.86-9
  scale=ramp(underarm[ids0],105,39)*ramp(q[ids0,2],1342,1265)
  adduct=dot(N,arm)
  W1=ramp(adduct,.38,.067)[:,None]*scale
  X[:,ids0]+=N[:,None]*((target-axdist)*W1*.91)[...,None]
  # Redistribute pressure at the side of the waist, where the distal
  # forearm meets the high hip. Keep wrist, fingers and leg weights exact.
  wall=(sg*x>33)&(z>969)&(z<1110)&(regions<4)
  wh=X[:,wall]
  spine=closest(wh,B[:,1]-R[:,1,:,2]*20,B[:,2]+R[:,2,:,2]*100)
  outward=unit(wh-spine)
  closestarm=closest(wh,E,W)
  rel=closestarm-wh
  gap=dot(rel,outward);radius=length(rel-gap[...,None]*outward)
  inside=spos(29-gap-.018*radius**2)
  amount=inside*ramp(length(rel),70,33)*ramp(radius,44,21)*ramp(z[wall],975,1010)*ramp(z[wall],1110,1050)*ramp(sg*x[wall],35,79)
  v=outward*(16*np.tanh(amount/17.))[...,None]
  A=G[wall][:,wall]
  for _ in range(5):v=.41*v+.59*mul(A,v)
  X[:,wall]-=v
  # Keep the medial forearm on the same side of the waist as its own centre.
  proj=dot(pts-axis,norm)
  high=dot(axis-B[:,1:2],R[:,1:2,:,2])
  extent=132.-42.*ramp(high,50,186)
  cpr=ramp(high,-31,16)*ramp(high,194,117)*ramp(along,218,277)*ramp(along,414,355)
  amount=12*np.tanh(spos(extent-length(delta)-proj-12)/18)
  extra=norm*(amount*cpr)[...,None]
  X[:,armids]+=extra
  # End at the original forearm edge. Fair the transfer to the old
  # wrist weights, where rotation changes the axial spacing of the last rings.
  fair=ramp(along,211,284)*ramp(along,361,334)
  AT=G[armids]
  fair*=np.asarray(AT.sum(1)).ravel()>.99999
  for _ in range(9):
   X[:,armids]+=.54*fair[None,:,None]*(mul(AT,X)-X[:,armids])
 return X-base,base
anchor=pant['anchor'];subset,back=np.unique(anchor,return_inverse=True)
back=back.ravel()
lookup=np.full(len(p),-1);lookup[ix]=np.arange(len(ix))
inc=lookup[anchor]
assert inc.min()>=0
faces=face[(lookup[face]>=0).all(1)&np.isin(face,subset).any(1)]
faces=lookup[faces]
@njit(cache=True,nogil=True)
def norms(X,T,anchor):
 out=np.zeros((len(X),len(anchor),3))
 for l in range(len(X)):
  n=np.zeros((X.shape[1],3))
  for a,b,c in T:
   for i in range(3):
    j=(i+1)%3;k=(i+2)%3
    v=(X[l,b,j]-X[l,a,j])*(X[l,c,k]-X[l,a,k])-(X[l,b,k]-X[l,a,k])*(X[l,c,j]-X[l,a,j])
    for u in (a,b,c):n[u,i]+=v
  for ii,u in enumerate(anchor):
   m=np.sqrt(n[u,0]**2+n[u,1]**2+n[u,2]**2)
   for k in range(3):out[l,ii,k]=n[u,k]/max(m,1e-16)
 return out
def follow(base,X,R,B):
 raw=lbs(pant,R,B)
 n=norms(X,faces,inc)
 smoothN=norms(mul(M[ix][:,ix],mul(M[ix][:,ix],X)),faces,inc)
 n=unit(n*.18+smoothN*.82)
 n0=norms(q[None],faces,inc)[0]
 offset=pant['offset']*1e3
 depth=dot(n0,offset)
 tangent=offset-depth[:,None]*n0
 diff=raw-base[:,inc]
 ortho=diff-dot(diff,n)[...,None]*n
 edge=length(tangent)
 # Reduce stand-off gently where local curvature would invert the inner fold.
 weight=ramp(dot(n,norms(X,faces,inc)),.965,1.)
 baseD=depth[None,:]*(.63+.37*weight)
 crease=ramp(-p[anchor,1],8,50)*ramp(abs(p[anchor,2]-892),68,39)
 strain=length((base-X)[:,inc])
 baseD*=1.-.62*crease[None]*ramp(strain,3,14)
 target=X[:,inc]+n*baseD[...,None]+unit(ortho)*edge[None,:,None]
 return target-raw
def features(a):
 R,B=matrices(a);B*=1000
 dx,base=adapt(R,B)
 sh=follow(base,base+dx,R,B)
 return dx,sh
def take(id):
 return next((D.parent/k/(id+'.bin')for k in ('Motion','Check','Show','Research/moves','Blind')if (D.parent/k/(id+'.bin')).exists()))
def run(id):
 start=time.perf_counter()
 a=np.fromfile(take(id),'<f4').reshape(-1,156,7)
 d=D/'Delta';d.mkdir(exist_ok=True)
 dd=[features(a[i:i+28])for i in range(0,len(a),28)]
 data={}
 for name,part in zip(['body','shorts'],zip(*dd)):
  v=np.concatenate(part)
  v=np.rint(v*100).astype('f')*np.float32(.00001)
  assert np.isfinite(v).all()
  cols=np.flatnonzero(np.any(v!=0,axis=(0,2)))
  data[name]=v[:,cols]
  data[name+'_idx']=ix[cols]if name=='body'else cols
 np.savez_compressed(d/(id+'.npz'),**data)
 print(id,len(a),[(k,data[k].shape,round(1e3*length(data[k]).max(),2))for k in ('body','shorts')],round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':
 for id in sys.argv[1:]:run(id)

