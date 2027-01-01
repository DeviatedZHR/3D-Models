"""Offline XPBD projected bounds on D's animated cloth. Run with system Python, numpy/scipy/numba. No frame or clip selectors."""
from pathlib import Path
import os,sys,json,time
os.environ.update(OPENBLAS_NUM_THREADS='3',OMP_NUM_THREADS='3')
import numpy as np
from scipy.ndimage import maximum_filter,gaussian_filter,gaussian_filter1d,map_coordinates
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from xpbd import roughmesh,advance
ts=time.perf_counter()
src=Path(sys.argv[1]);dest=Path(sys.argv[2]);a=np.load(src)
T=a['T'];N=a['N'];H=a['J'];R=a['R'];A=a['X'];X=A[1:];X0=A[0];n=len(T)
def sl(k):return slice(N[k],N[k+1])
def norm(x):return np.sqrt(np.sum(x*x,axis=-1))
def unit(x):return x/np.maximum(norm(x)[...,None],1e-8)
def ramp(x,lo,hi):
 u=np.clip((x-lo)/(hi-lo),0.,1.);return u*u*(3.-2*u)
def clip(d,cap):
 return d*np.minimum(1.,np.asarray(cap)/np.maximum(norm(d),.001))[...,None]
def mean(u):return np.mean(u,axis=0)
# Orthogonal moving pressure field. Keep both the outer envelope and the inner anatomical bound.
# Size 8 mm per sample. Four sample interpolation and small anti-alias filter.
def surface(q,reach):
 xy=np.rint(q[:,1:]*.125).astype(np.int32)+[74,78]
 ok=(xy[:,0]>=0)&(xy[:,0]<149)&(xy[:,1]>=0)&(xy[:,1]<157)
 F=np.full((149,157),-820.,dtype='f')
 np.maximum.at(F,(xy[ok,0],xy[ok,1]),q[ok,0])
 F=maximum_filter(F,reach)
 return gaussian_filter(F,1.,mode='nearest')
def interp(F,q):
 return map_coordinates(F,[q[:,1]*.125+74,q[:,2]*.125+78],order=1,mode='constant',cval=-820.)
def basis(u):
 n=unit(u);w=unit(np.cross([0.,0.,1.],n) if abs(n[2])<.94 else np.cross([1.,0.,0.],n))
 return np.stack([n,w,np.cross(n,w)],axis=1)
def ortho(x,Q):return x@Q
def fore(x,j,h):
 w=j[h*5];n=unit(w-j[h*5+1]);q=x-w;z=q@n
 return z,q-z[:,None]*n
def kernel(k):
 x=X0[sl(k)];r=a['F%d'%k];expand=r[:,[1,2,0]]
 D=cKDTree(x).query_pairs(2,output_type='ndarray')
 i,j=np.vstack([np.c_[r.ravel(),expand.ravel()],D]).T
 i,j=np.r_[i,j],np.r_[j,i];m=len(x)
 return coo_matrix((1./np.bincount(i,minlength=m)[i],(i,j)),shape=(m,m)).tocsr()
def smooth(k,z,count):
 for _ in range(count):z=z*.49+.51*(K[k]@z)
 return z
K=[kernel(k) for k in range(12)]
Z0=X0[:,2]
W=[];caps=[]
for k in range(12):
 r=X0[sl(k)];z=r[:,2]
 if k<6:
  t,v=fore(r,H[0],k%2)
  wi=ramp(norm(v),45.,63.) if k<=1 else ramp(t,-266,-122) if k<=3 else .46*ramp(t,-118,-67)
  if k in (2,3):wi*=ramp(abs(r[:,0]),212,303)
  caps.append([39,39,26,26,9,9][k])
 elif k<=8:
  wi=ramp(z,1150,930);caps.append([73,68,68][k-6])
 else:
  wi=ramp(z,1280,1180);caps.append(30. if k!=11 else 42.)
 W.append(wi)
wfull=np.concatenate(W)
pan=slice(N[6],N[9]);sc=slice(N[9],N[12]);nn=N[12]
tri=np.vstack([a['F%d'%k][::2]+N[k] for k in range(6,9)])
def pressures(x,j):
 # hip stance defines the coordinate frame, including turns
 c=(j[3]+j[8])*.5;qa=x-c;j=j-c
 lateral=unit((j[3]-j[8])*[1,1,0]);front=np.cross(lateral,[0.,0.,1.]);up=np.array([0.,0.,1.])
 thigh=.5*(j[4]+j[9]);sit=ramp(float(thigh@front),132,306)
 pg=qa[pan];skin=qa[N[17]:N[19]];skinQ=np.vstack([skin,qa[N[20]:N[22]]]);target=np.zeros((nn,3))
 # body-space clearance for points near the lining, directional not isotropic globally.
 dg=cKDTree(skinQ).query(pg)[0]
 maxpanel=np.minimum(np.maximum(dg-7.,0.)*.89,72.)
 maxpanel*=ramp(dg,6,23)
 rel=Z0[pan];dz=pg[:,2]
 # sag at the unsupported wing of the skirt. Fade out with anatomical support.
 out=np.abs(pg@lateral)
 crest=ramp(out,145,258)*ramp(rel,964,798)*sit
 drape=crest*(17+26*ramp(j[4,2]+j[9,2],100,-300))*ramp(dg,14,75)
 target[pan]-=drape[:,None]*up
 # bound cloth above seat. Permit contact at the thighs without pulling cloth through the safety layer.
 gate=ramp(c[2],477,620)
 target[pan]*=(gate+(1-gate)*ramp(dz,-12,56))[:,None]
 for h in range(2):
  w=j[h*5];el=j[h*5+1];side=lateral*(1-2*h)
  # Keep a stable separator while the hand leaves the thigh and moves from anterior to side.
  vec=w*.72+el*.28
  wide=ramp(vec@side,95,193);reach=ramp(vec@front,60,205)
  top=sit*ramp(w@front,90,240)*ramp(w[2],-50,150)
  nor=unit(side*(wide+.20)*(1.-top*.67)+front*(reach+.12)*(1.-top*.6)+up*(1.85*top))
  M=basis(nor)
  pd=pg@M
  cuff=qa[sl(h)];long=qa[sl(2+h)];inner=qa[sl(h+4)]
  hand=qa[sl(15+h)]
  # Exclude shoulder cap vertices from the constraint surface.
  arm=np.vstack([cuff,long[W[h+2]>.13],inner])
  barrier=surface(-np.vstack([arm,hand])@M*np.array([1.,-1.,-1.]),9)
  wall=-interp(barrier,pd)
  kernelWidth=4.5
  pen=np.maximum(0.,pd[:,0]-wall+kernelWidth)
  pen*=ramp(pd[:,0],-3,72)*ramp(w[2],440,241)
  # soft textile pressure. Project the continuous sleeve and anatomical surfaces separately.
  use=np.minimum(maxpanel,pen*1.09)
  use*=ramp(rel,1145,984)
  # the skirt can compress against support, not into a chair
  use*=np.maximum(gate,ramp(dz,0,85)) if sit>.25 else 1.
  pre=target[pan]@nor
  target[pan]-=np.maximum(0.,use+pre)[:,None]*nor
  # clothing vs sleeve. Sample at both vertices and triangle centres.
  mp=qa[tri].mean(1)+target[tri].mean(1)
  envelope=surface(np.vstack([pg+target[pan],mp,skin[::3]])@M,7)
  for k in (h,h+2,h+4):
   P=qa[sl(k)];U=P@M;z,r=fore(P,j,h);rr=norm(r)
   depth=np.maximum(0.,interp(envelope,U)+4.0-U[:,0])*ramp(U[:,0],-21,70)
   away=unit(-r)
   good=ramp(away@nor,-.23,.83)
   # Respect the liner and the wrist. A shallow radial flattening can displace a full fold.
   lim=np.clip((rr-[30.,27.,23.][k//2])+4,1.,caps[k])
   amount=np.minimum(depth*1.12,lim+.14*caps[k])*good
   normal=unit(.76*nor+.24*away)
   target[sl(k)]+=amount[:,None]*normal*W[k][:,None]
  # Shoulder scarf: separate the cloth face from the actual near hand or cuff.
  if w[2]>-5:
   ribbon=qa[sc];M2=basis(front+.36*side+.17*up)
   Y=ribbon@M2;Z=np.vstack([arm,hand])@M2
   dep=Y[:,0]+interp(surface(Z*[-1.,1.,1.],7),Y)+3.
   floor=interp(surface(qa[sl(6)]@M2,7),Y)
   off=np.minimum(np.clip(dep,0,32),np.clip((Y[:,0]-floor)-3,0,28))
   off*=ramp(w[2],-3,130)*ramp(w@front,85,195)
   target[sc]+=off[:,None]*(-.72*front-.36*side-.18*up)
 target[pan]=clip(target[pan],maxpanel)
 for k in range(12):
  q=sl(k)
  target[q]=clip(smooth(k,target[q],3 if k>=6 else 2),caps[k])
 target[pan]=clip(target[pan],maxpanel)
 return target,maxpanel
# Proxy rest metric uses the pre-existing layer and its calibrated drape.
C=np.zeros((n,nn,3),'f');safe=[]
for t in range(n):
 C[t],q=pressures(X[t],H[t+1]);safe.append(q)
 if t%100==0:print('volume',t,round(time.perf_counter()-ts,1),flush=True)
safe=np.stack(safe)
C=gaussian_filter1d(C,.93,axis=0,mode='nearest')
# step mm, rel mass, velocity decay, gravity multiplier, tensile and flex compliance, friction
params=[(20.,.89,.69,.19,.00022,.0032,.38),(24.,1.1,.68,.11,.00023,.0038,.34),(19.,.75,.58,.054,.00036,.008,.3),(27.,.98,.71,.25,.00027,.008,.39),(25.,.79,.73,.22,.00034,.007,.4),(24.,1.,.67,.18,.00025,.006,.37),(15.,.59,.72,.19,.00045,.008,.3),(15.,.59,.72,.19,.00045,.008,.3),(16.,.68,.73,.24,.00044,.008,.32)]
def times(M,X):
 return np.asarray((M@X.transpose(1,0,2).reshape((M.shape[1],-1)))).reshape(M.shape[0],len(X),3).transpose(1,0,2)
D=np.zeros((n,N[15],3),'f');output={};info={}
for k in range(12):
 step,*par=params[k//2 if k<6 else k-3]
 q=sl(k)
 A1,L,rest,faces,edges,nedge=roughmesh(X0[q],a['F%d'%k],step)
 Y=times(A1,X[:,q]);G=times(A1,C[:,q]);w=A1@W[k].astype('d')
 if k in (0,1):w[w<.22]=0.0
 d=advance(np.ascontiguousarray(Y,'d'),np.ascontiguousarray(G,'d'),w,np.ascontiguousarray(edges),nedge,*par,caps[k])
 delta=times(L,d)
 # blend the smooth cage and its high-frequency contact residual, retain texture details
 delta+=.43*(C[:,q]-times(L,G))
 delta=gaussian_filter1d(delta,.61,axis=0,mode='nearest')
 if k<6 or k>=9:delta*=np.minimum(1,W[k][None,:,None]*1.6)
 if k in (6,7,8):
  delta*=np.minimum(1,W[k][None,:,None]*1.45)
  delta=clip(delta,safe[:,N[k]-N[6]:N[k+1]-N[6]])
 D[:,q]=delta
 output[f'proxy{k}']=rest;output[f'face{k}']=faces;output[f'weights{k}']=w
 output[f'pose{k}']=(Y+d).astype('f');output[f'link{k}']=edges
 info[k]=dict(source=int(q.stop-q.start),proxy=len(w),edges=nedge,bend=len(edges)-nedge,material=par,cell=step,maxShift=float(norm(delta).max()),p95=float(np.percentile(norm(delta),95)),anchor=int(sum(w<.015)),semi=int(sum((w>=.015)&(w<.95))),free=int(sum(w>=.95)))
 print(k,len(w),round(norm(delta).max(),2),round(time.perf_counter()-ts,1),flush=True)
# Separate rigid hardware. All vertices of one metal assembly receive an identical translation.
for k in (12,13,14):
 q=sl(k);zone=sl(k-12) if k!=14 else pan
 dist,idx=cKDTree(X0[zone]).query(X0[q])
 if k<14:
  wt=np.exp(-dist*.19);D[:,q]=np.average(D[:,zone][:,idx],weights=wt,axis=1)[:,None,:]
 else:
  from scipy.sparse.csgraph import connected_components
  f=a['F14'];u=f.ravel();vv=f[:,[1,2,0]].ravel()
  _,labels=connected_components(coo_matrix((np.ones(len(u)),(u,vv)),shape=(len(idx),len(idx))),directed=False)
  for h in np.unique(labels):
   ids=labels==h;D[:,q][:,ids]=np.mean(D[:,zone][:,idx[ids]],axis=1)[:,None,:]
# Stage local PCA bases through the actual weighted bone matrices, using no changes to armature modifiers.
for k in range(15):
 q=sl(k);I=a[f'I{k}'];Wk=a[f'W{k}'];B=D[:,q].copy()
 for t in range(n):
  M=np.einsum('nijk,ni->njk',R[t+1][I],Wk)
  u,v,w=M.transpose(2,0,1);v1=np.cross(v,w);v2=np.cross(w,u);v3=np.cross(u,v)
  B[t]=np.stack([(z*B[t]).sum(1)for z in (v1,v2,v3)],axis=1)/np.maximum(1.e-4,(u*v1).sum(1))[:,None]
 print('modes',k,round(time.perf_counter()-ts,1),flush=True)
 A2=B.reshape(n,-1).astype(float)
 val,Q=np.linalg.eigh(A2@A2.T);ix=np.argsort(-val);ix=ix[val[ix]>.0008][:min(120 if k in (6,7,8)else 45 if k<12 else 22,n)]
 U=Q[:,ix];scale=np.abs(U).max(0)+1.e-7;U/=scale
 modes=(U*scale**2).T@A2
 output['mode%d'%k]=modes.reshape(len(ix),q.stop-q.start,3).astype('f')*.001;output['coef%d'%k]=U.astype('f')
 info.setdefault(k,{})['residual_mm']=float(norm((A2-U@modes).reshape(B.shape)).max())
output.update(T=T,names=a['names'][:15])
np.savez_compressed(dest,**output)
dest.with_suffix('.json').write_text(json.dumps(info,indent=1,default=float),'utf8')
print('XPBD OK',n,round(time.perf_counter()-ts,2))

