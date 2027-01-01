"""Transfer a shin section to the stocking. Distance is in metres."""
from pose import *
from surface47 import d
@lru_cache(None)
def correspond(k):
 side=k-959;points=d.body['pos'];p=xyz[sel(k)]
 idx=np.flatnonzero(np.isin(d.reg,[10+side,12+side,14+side])&(points[:,2]<.595))
 dist,ids0=cKDTree(points[idx]).query(p,k=8)
 w=1./(.000018+dist**2)**1.55;w/=w.sum(1)[:,None]
 ids0=idx[ids0]
 map=csr_matrix((w.ravel(),(np.arange(len(p)).repeat(w.shape[1]),ids0.ravel())),shape=(len(p),len(points)))
 anchor=map@points
 # radial direction from the neutral cross section of the calf
 axis=bind[103+8*side];v=unit(bind[105+8*side]-axis)
 off=p-axis;rad=unit(off-(off@v)[:,None]*v)
 return map,p-anchor,rad
def cover(anim,X,full=None):
 R,B=matrices(anim);out={}
 if full is None:
  buf=[]
  for i in range(0,len(anim),28):
   sl=slice(i,i+28);pts=d.lbs(d.body,R[sl],1000*B[sl])
   pts[:,d.ix]+=np.rint(d.adapt(R[sl],1000*B[sl])[0]*100)*.01
   buf.append(pts*.001)
  full=np.concatenate(buf)
 for k,h in [(959,101),(960,109)]:
  p=xyz[sel(k)];z=p[:,2]
  A,offset,dir=correspond(k)
  pose=R[:,h+2]
  span=ease(z,.085,.151)*ease(z,.493,.465)
  pad=(.0022+.0015*ease(z,.377,.477))*span
  target=apply(A,full)+(offset+dir*pad[:,None])@pose.transpose(0,2,1)
  low=unit(B[:,h+4]-B[:,h+2]);high=unit(B[:,h]-B[:,h+2])
  tuck=ease(angle(high,-low),1.1,2.24)
  rib=ease(z,.401,.479)*ease(p[:,1],-.01,.051)
  target+=low[:,None]*(.014*rib*tuck[:,None])[...,None]
  # Preserve the boot junction and let the compressed back of the rib slide distally.
  old=low[:,None]*(.022*ease(z,.383,.477)*ease(p[:,1],-.001,.067)*ease(angle(high,-low),.97,2.15)[:,None])[...,None]
  fraction=ease(z,.121,.204)*ease(z,.476,.383)
  delta=old+fraction[None,:,None]*(target-X[k]-old)
  base=blur(delta,.42)*ease(z,.064,.154)[None,:,None]
  # Recover the radial stand-off from the actual shin. At the rim, account
  # for curvature and for the posterior fold approaching the thigh.
  radial=dir@pose.transpose(0,2,1)
  gap=dot(X[k]+base-apply(A,full),radial)
  rib=ease(z,.373,.458)
  clearance=.0032+.0029*rib[None]*tuck[:,None]
  loss=np.maximum(0.,clearance-gap)*ease(z,.077,.126)
  out[k]=base+radial*blur(loss,.59)[...,None]
 return out
