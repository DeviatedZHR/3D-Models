"""Continuous garment-space projection. Distances in metres. No take names or frame events."""
from .pose import *
from .tissue import kernels,spread
from numba import njit
from scipy.sparse.csgraph import connected_components
import time
@njit(cache=True,nogil=True)
def barrier(X,H,N,rad,margin,maximum,look):
 # local paraboloid contact on transverse sections along each garment separation direction.
 # Project all samples within a finite search tube onto its axis. The peak is a support bound.
 o=np.zeros_like(X)
 for i in range(len(X)):
  lo=np.ones(3)*100
  hi=np.ones(3)*-100
  for h in H[i]:
   for j in range(3):lo[j]=min(lo[j],h[j]);hi[j]=max(hi[j],h[j])
  for v in range(X.shape[1]):
   x,y,z=X[i,v];nx,ny,nz=N[i,min(v,N.shape[1]-1)];w=look+rad
   if x<lo[0]-w or x>hi[0]+w or y<lo[1]-w or y>hi[1]+w or z<lo[2]-w or z>hi[2]+w:continue
   bound=0.
   for h in H[i]:
    dx=h[0]-x
    if abs(dx)>w:continue
    dy=h[1]-y
    if abs(dy)>w:continue
    dz=h[2]-z
    if abs(dz)>w:continue
    proj=dx*nx+dy*ny+dz*nz
    if proj < -margin or proj>look:continue
    d2=dx*dx+dy*dy+dz*dz-proj*proj
    if d2>=rad*rad:continue
    taper=min(1.,(1.-d2/(rad*rad))*2)*min(1.,(look-proj)/.041)
    val=(proj+margin-d2/(1.55*rad))*taper
    bound=max(bound,val)
   b=min(bound,maximum)
   o[i,v,0]=nx*b;o[i,v,1]=ny*b;o[i,v,2]=nz*b
 return o
def push(X,H,N,r,m,cap,look=None):
 return barrier(np.ascontiguousarray(X),np.ascontiguousarray(H),np.ascontiguousarray(N),r,m,cap,look if look else cap+.034)
def capsule_gap(X,a,b,r):
 d=(b-a)[:,None];v=X-a[:,None]
 return length(v-d*np.clip(dot(v,d)/np.maximum(1.e-9,dot(d,d)),0,1)[...,None])-r
def samples(k,stride):
 p=xyz[sel(k)];q=np.unique(np.rint(p/stride),axis=0,return_index=True)[1]
 return q
def soften(x,W,a=.41,s=.66):return blur(a*apply(W,x)+(1-a)*x,s)
def hardware(raw,D,Hs):
 # Rigid islands retain one translation; long connected hems use a line of short links.
 for k in [951,952,953,955,956]:
  p=xyz[sel(k)]
  s=[940,944,946] if k==951 else [940,946] if k<955 else [938,941] if k==955 else [939,942]
  cloth=np.concatenate([xyz[sel(i)] for i in s])
  T=tris(k);pairs=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]])
  _,cols=np.unique(np.round(p,5),axis=0,return_inverse=True)
  E=cols[pairs];n,g=connected_components(csr_matrix((np.ones(len(E)),E.T),shape=(cols.max()+1,)*2),directed=False)
  lab=g[cols]
  # Subdivide flexible runs, not rigid stars or studs.
  if k==951:
   for a in range(n):
    idx=lab==a
    if idx.sum() and np.ptp(p[idx],axis=0).max()>.052:lab[idx]=n+100*a+np.floor((p[idx,1]+.24)/.026).astype(int)
  _,lab=np.unique(lab,return_inverse=True)
  centers=np.stack([p[lab==q].mean(0) for q in range(lab.max()+1)])
  u=weight(centers,cloth,.014,9)
  # Rigid translation from the change of the local mounting point, not the deformed link tips.
  v=np.concatenate([raw[i]+D[i]-xyz[sel(i)] for i in s],1)
  orig=raw[k]-p
  Mp=csr_matrix((1/np.bincount(lab)[lab],(lab,np.arange(len(lab)))),shape=(len(centers),len(p)))
  if k==951:
   d=apply(u,v)-apply(Mp,orig)
   for sign,hand in zip([1,-1],Hs):
    a=hand.mean(1);a[:,2]=0.;a[:,0]+=sign*.02
    n=unit(blur(a,.86))
    dd=push(raw[k]+d[:,lab],hand,-n[:,None],.048,.009,.029,.084)
    dd*=ease(sign*p[:,0],-.06,.01)[None,:,None]
    # Keep whole studs rigid, allowing a short inward slide on flexible mounting strips.
    d+=blur(apply(Mp,dd),.78)
  else:d=apply(u,np.concatenate([D[i] for i in s],1))
  if k in (952,953):
   # Mount front links on the coat rather than allowing a second, moving
   # lining sample to swallow them. Translate each rigid mount as a whole.
   front=ease(centers[:,1],-.064,-.097)*ease(centers[:,2],.921,1.015)
   u0=weight(centers,xyz[sel(940)],.014,12)
   exterior=apply(u0,D[940])
   exterior[:,:,1]-=.0065
   d+=front[None,:,None]*(exterior-d)
  D[k]=blur(d,.46)[:,lab]
def solve(j,L,m,P,shell,region,inspect=None):
 now=time.perf_counter();cost={}
 def mark(label):
  nonlocal now
  t=time.perf_counter();cost[label]=(t-now)*1000/len(j);now=t
 M=[940,944,946];cloth=np.concatenate([xyz[sel(i)] for i in M])
 A=np.concatenate([L[i]+P[i] for i in M],1)
 v=(cloth[:,2]<1.248)
 p=cloth[v];x,y,h=p.T;X=A[:,v].copy()
 W=weight(p,p,.017,26);K=kernels(p,.023)
 cv={k:L[k]+P[k] for k in P}
 # Light pressure from hands and cuff envelope on waist. The hand's true skin provides the support.
 Hs=[]
 for sign,a,k,c in [(1,37,848,941),(-1,64,844,942)]:
  d=unit(bind[a+8]-bind[a+4])
  from . import surface47
  ids=(surface47.v[surface47.hand[k]]-bind[a+4])@d>.005
  hand=L[k][:,ids]
  center=hand.mean(1);facing=center.copy();facing[:,2]=0
  facing[:,1]*=1.28;facing[:,0]+=sign*.022
  n=unit(blur(facing,1.05));Hs.append(hand)
  gate=ease(sign*x,-.115,-.005)*ease(h,1.242,1.168)
  proxy=capsule_gap(X,j[:,a+4],j[:,a+8],.034)
  dp=push(X,hand,-n[:,None],.069,.020,.085,.164)
  dp*=ease(proxy,.257,.154)[...,None]
  dp*=gate[None,:,None]
  cuff=cv[c][:,::5];a1=cuff.mean(1);a1[:,2]=0;a1[:,1]*=1.3;a1[:,0]+=sign*.035
  dc=push(X,cuff,-unit(a1[:,None]),.060,.010,.045,.137)
  dt=dp+.74*dc*gate[None,:,None]*(1.-ease(length(dp),.008,.031))[...,None]
  X+=spread(K,dt,.65,.85)*1.10
 mark('palm_pressure')
 # Body clearance: material direction rotates with flexion, increasing bridge support across the two thighs.
 leg=np.concatenate([L[849],L[850]],1)
 thigh=(h<.987)

 q=p[thigh];a,b,c=q.T
 Z=X[:,thigh].copy()
 front=ease(b,.032,-.07);back=ease(b,-.022,.079)
 left=ease(a,-.08,.08)
 alpha=(m['hipL'][:,None]*left+m['hipR'][:,None]*(1-left))
 theta=np.maximum(alpha,0)*front+np.minimum(alpha,0)*back
 def normals():
  return unit(np.stack([np.broadcast_to(a*.91,theta.shape),np.cos(theta)*(b+.009),-np.sin(theta)*(b+.009)],-1))
 N=normals()
 W2=weight(q,q,.016,26)
 # Preserve extra stand-off on the outer panels.
 factor=np.repeat([1.,.77,.44],[len(L[k][0]) for k in M])[v][thigh]
 for step in range(2):
  proximity=np.minimum(capsule_gap(Z,j[:,101],j[:,103],.074),capsule_gap(Z,j[:,109],j[:,111],.074))
  delta=push(Z,leg,N,.049,.012 if step==0 else .009,.114,.17)
  delta*=ease(proximity,.184,.094)[...,None]
  delta*=((.89+.24*factor)*ease(c,.987,.952))[None,:,None]
  Z+=soften(delta,W2,.66,.72)
 X[:,thigh]=Z
 mark('thigh_support')
 # Hand clearances in the exterior leading edge. Intersecting arm and thigh volumes are not fixed by moving either limb.
 for sign,hand in zip([1,-1],Hs):
  a=hand.mean(1);a[:,2]=0.;a[:,1]*=1.3;a[:,0]+=sign*.021
  n=unit(blur(a,.86))
  corr=push(X,hand,-n[:,None],.051,.015,.041,.114)
  gate=ease(sign*x,-.087,-.012)*ease(h,1.228,1.16)
  corr*=gate[None,:,None]
  X+=soften(corr,W,.61,.68)
 # A common smooth displacement on the material neighbourhood prevents layers being flattened independently.
 X0=A[:,v].copy()
 X=.48*X+.52*(X0+spread(K,X-X0,.07,.79))
 # The smoothing step may give up clearance at a fingertip. One bounded residual
 # projection before the final body guard protects both sides of the cloth sandwich.
 for sign,hand in zip([1,-1],Hs):
  a=hand.mean(1);a[:,2]=0.;a[:,1]*=1.3;a[:,0]+=sign*.021
  n=unit(blur(a,.79))
  press=push(X,hand,-n[:,None],.038,.010,.018,.079)
  X+=soften(press*(ease(sign*x,-.112,-.019)*ease(h,1.237,1.18))[None,:,None],W,.53,.56)
 rr=push(X[:,thigh],leg,N,.040,.007,.078,.129)
 X[:,thigh]+=soften(rr*ease(c,.986,.956)[None,:,None],W2,.43,.59)
 A[:,v]=X
 pieces=np.split(A,np.cumsum([len(L[k][0]) for k in M[:-1]]),1)
 for k,z in zip(M,pieces):cv[k]=z
 mark('layer_recovery')
 from . import seat
 seat.contact(j,L,m,P,cv,shell,region,push,samples)
 mark("membrane_and_support")
 # The coat is the obstacle for the flexible sleeve. Work from forearm centre towards its outside.
 obstacle=np.concatenate([cv[k][:,samples(k,.012)] for k in M],1)
 for sign,k,c,a in [(1,938,941,37),(-1,939,942,64)]:
  for u in (k,c):
   T=cv[u]
   axis=(j[:,a+2]*.65+j[:,a+4]*.35) if k==u else (T.mean(1)*.65+j[:,a+2]*.35)
   axis[:,0]+=sign*.069;axis[:,1]*=1.23;axis[:,2]=0.
   n=unit(blur(axis,.81))
   rest=xyz[sel(u)];gate=ease(rest[:,2],1.298,1.235)
   K3=kernels(rest,.033)
   for step in range(3):
    q=push(T,obstacle,n[:,None],.067,.012,.083 if step==0 else .032,.18)
    d=spread(K3,q*gate[None,:,None],.62,.85)
    T=T+d*([1.12,1.03,.95][step])
   # Preserve wrist attachment. Cap post-skin cuff offset independently from the body's elbow motion.
   anchor=blur(ease(np.maximum(m['hipL'],m['hipR']),.55,1.15)*seat.engaged(m),.78)[:,None,None]
   ref=L[u]+P[u]
   extra=ease(np.maximum(m['hipL'],m['hipR']),1.03,1.48)[:,None]
   cap=limit(T-ref,(.011 if u==c else .022)+extra*(.024 if u==c else .021))
   cv[u]=T+anchor*(ref+cap-T)
 mark('sleeve_support')
 # Evaluate both boundaries together, then update cuffs, tie and hardware in this same frame.
 from . import joint48,refit
 if inspect is not None:
  for k in (938,939,940,944,946):inspect['pre'+str(k)]=cv[k].copy()
 goals={}
 for k,a,side in [(938,37,1),(939,64,-1)]:
  W=cv[k];skin0=(surface47.live-m['rootpos'][:,None])@m['pelvis_R']+bind[1]
  goals[k]=W+refit.sleeve(a,skin0,W,side,k)
 joint48.dual(j,cv,m,goals,inspect,shell[:,np.isin(region,[1,4])])
 joint48.follow(j,cv,m,Hs)
 mark('joint_support')
 # Compress the hood under the tips of the existing hair shell. No facial vertices or locks are edited.
 T=cv[937]
 down=unit(j[:,3]-j[:,5])
 delta=push(T,np.concatenate([L[538],L[539]],1),down[:,None],.034,.006,.016,.042)
 cv[937]=T+spread(kernels(xyz[sel(937)],.016),delta,.82,.87)
 mark('hair_hood')
 from .seam50 import finish
 finish(L,cv)
 # Flexible scarf leaves: spread across the contact, tips outward from the chest.
 other=np.concatenate(Hs+[cv[k][:,::4] for k in [938,939,941,942]],1)
 for k in (948,949,950):
  T=cv[k];p=xyz[sel(k)];wgt=ease(p[:,2],1.294,1.209)
  n=unit(j[:,3]-j[:,2]);forward=unit(np.cross(n,j[:,64]-j[:,37]))
  Ks=kernels(p,.031)
  d=push(T,other,forward[:,None],.069,.019,.066,.156)
  d=spread(Ks,d,.82,.91)*1.12
  # Tilt the entire leaf around its pinned top instead of stretching its tip.
  dr=length(d);lift=dr*dr/.29
  T=T+wgt[None,:,None]*(d+lift[...,None]*n[:,None])
  d=push(T,other,forward[:,None],.056,.009,.032,.13)
  cv[k]=T+wgt[None,:,None]*spread(Ks,d,.84,.91)
 mark('scarf')
 D={k:cv[k]-L[k] for k in cv}
 hardware(L,D,Hs)
 mark('attachments')
 return D,cost
