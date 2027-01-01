"""Local pressure correction from evaluated moving E surfaces. Scene coordinates mm; no pose overrides."""
import os,sys,time
os.environ['OPENBLAS_NUM_THREADS']='2'
import numpy as np,json
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import gaussian_filter1d,gaussian_filter,maximum_filter,map_coordinates
from numba import njit
t0=time.perf_counter()
a=np.load('input.npz');N=a['N'];T=a['T'];J=a['J'][1:];A=a['X'];X=A[1:];ref=A[0]
def sl(k):return slice(N[k],N[k+1])
def norm(q):return np.linalg.norm(q,axis=-1)
def unit(q):return q/np.maximum(norm(q)[...,None],1e-6)
up=np.array([0.,0.,1.])
def basis(j):
 o=.5*(j[3]+j[8]);l=unit((j[3]-j[8])*[1.,1.,0.]);f=np.cross(l,up);return o,np.stack([l,f,up],1)
F=[a['F'+str(k)] for k in range(22)]
R=a['R'][1:];I=[a['I'+str(k)]for k in range(15)];W=[a['W'+str(k)]for k in range(15)]
def ramp(x,y,z):
 u=np.clip((x-y)/(z-y),0.,1.);return u*u*(3-2*u)
def clip(x,z):return x*np.minimum(1.,z/np.maximum(norm(x),.0001))[...,None]
def smooth_net(x,sz,rad):
 D,c=cKDTree(x).query(x,sz);q=np.exp(-.5*(D/rad)**2);q/=q.sum(1)[:,None]
 return coo_matrix((q.ravel(),(np.repeat(np.arange(len(x)),sz),c.ravel())),shape=(len(x),)*2).tocsr()
def fore(x,j,h):
 w=j[h*5];n=unit(w-j[h*5+1]);q=x-w;z=q@n
 return z,q-z[:,None]*n
pan=slice(N[6],N[9])
K=smooth_net(ref[pan],36,20.)
KS=[smooth_net(ref[sl(k)],15,18.)for k in range(6)]
sleeve_mask=[]
for k in range(6):
 a0,q=fore(ref[sl(k)],a['J'][0],k%2)
 if k<2:wi=ramp(norm(q),36.,59.)
 elif k<4:wi=ramp(np.abs(ref[sl(k),0]),160.,223.)*ramp(a0,-356.,-215.)
 else:wi=.78*ramp(a0,-119.,-69.)
 sleeve_mask.append(wi)
# Rectilinear 3 mm pressure rasters. Elevation and thickness are independent, without baking anatomy into cloth.
step=3.;nr=261
@njit(cache=True)
def field(pts,sign):
 m=np.full((nr,nr),-500.,np.float32)
 for i in range(len(pts)):
  d=pts[i,0]*sign
  ix=int(np.rint(pts[i,1]/step))+130;iy=int(np.rint(pts[i,2]/step))+130
  if 0<=ix<nr and 0<=iy<nr and d>m[ix,iy]:m[ix,iy]=d
 return m
def interp(img,q):
 return map_coordinates(img,(q[:,1:3]/step+130).T,order=1,mode='constant',cval=-500.)
def project(points,dp,rad,sign=1):
 m=field(points,sign)
 return interp(gaussian_filter(maximum_filter(m,rad),.95),dp)*sign
def view(n):
 u=unit(np.cross(up if abs(n[2])<.82 else [1.,0.,0.],n));return np.stack([n,u,np.cross(n,u)],axis=1)
def lo(v):return v[:,0]
def samples(q,f):
 return np.vstack([q,.5*(q[f.ravel()]+q[f[:,[1,2,0]].ravel()]),q[f].mean(1)])
skintri=np.vstack([F[k]+N[k]-N[17]for k in (17,18)])
paneltri=np.vstack([F[k]+N[k]-N[6]for k in (6,7,8)])
def bodyfield(x,Y,origin,M):
 z=(x[N[17]:N[19]]-origin)@M
 return project(samples(z,skintri),Y,4)
def solve(x,j):
 o,M=basis(j);lf=M[:,0];fd=M[:,1]
 q=x[pan];z=ref[pan,2];target=np.zeros((N[15],3));Nrm=[]
 t=((j[4]+j[9])*.5-o);sit=ramp(t@fd,138,295)
 hgt=o[2]
 for h in range(2):
  w=j[h*5];el=j[h*5+1];r=w-o;side=lf*(1.-h*2)
  arm=x[sl(15+h)]
  # When arm lies on lap, vertical support grows with knee travel and hand elevation.
  lat=r@side;front=r@fd;above=r[2]
  lap=sit*ramp(front,141.,215.)*ramp(above,-40.,137.)
  around=ramp(front,97.,-28.)*sit
  n=unit(side*np.maximum(lat-64.,13.)*(1.-.85*lap)+fd*(front-.4*sit*np.maximum(front,0.))*(1-lap*.55)+up*(lap*300.+sit*max(0.,above)*.10))
  P=view(n);Nrm.append((P,n,side))
  if above>342:continue
  # Project from character centre to avoid affecting the garment on the far side.
  Y=(q-o)@P
  H=(arm-o)@P
  a1=project(H[::3],Y,19,-1)
  a2=project(H[::2],Y,11,-1)
  S=[(x[sl(k)]-o)@P for k in (h,h+2)]
  A=np.vstack([samples(y,F[k]) for y,k in zip(S,(h,h+2))])
  b=project(A,Y,15,-1)
  support=bodyfield(x,Y,o,P)
  low=ramp(Y[:,0],-1.,70.)
  # Maximum swing toward body behind wrist, apportioned among fabric, lining and sleeve.
  de=Y[:,0]-np.minimum(.47*a1+.53*a2-7.5,b+7.)
  de=np.maximum(0.,de)*low
  de*=ramp(z,1190.,975.)*ramp(above,331.,191.)
  # no loading when a stable hand already rests on the lap
  stable=ramp(above,118.,157.)*ramp(o[2],557.,524.)*lap
  de*=1.-stable
  anchor=ramp(z,1058.,930.)
  room=(.55+anchor*.45)*np.clip(Y[:,0]-support-1.3,0.,87.)
  room=np.minimum(room,10.+74.*anchor)
  # Support from existing E carrier near waist and behind the lining.
  room*=ramp(z,1192.,1015.)
  cut=np.minimum(room,de*1.18)
  cut=np.minimum(room,cut*.52+.69*(K@cut))
  cut=np.minimum(room,cut*.67+.51*(K@cut))
  target[pan]-=cut[:,None]*n
 # During deep flexion the chest and hand meet under the draped tie.
 # Allow superficial fabric to compress only when over the thighs and falling forward.
 upper=q-o;spine=unit(j[12]-j[10]);sn=unit(np.cross(lf,spine))
 if sn@fd<0:sn=-sn
 reach=ramp(spine@fd,.18,.53)*sit
 if reach>.001:
  M2=view(sn)
  Y=upper@M2
  nearw=np.vstack([x[sl(15)][::5],x[sl(16)][::5]])
  H=(nearw-o)@M2
  bound=project(H,Y,9,-1)
  ex=np.clip(Y[:,0]-bound+3.,0.,8.)*ramp(Y[:,0],10.,99.)*ramp(z,1050.,1135.)*ramp(z,1260.,1200.)
  di=ex*.56+.44*(K@ex)
  target[pan]-=sn*di[:,None]*reach
 # Only second contact stage changes sleeves. The hand animation is not edited.
 P0=q+target[pan]
 for h,(P,n,side) in enumerate(Nrm):
  w=j[5*h];el=j[h*5+1]
  if min(w[2],el[2])>o[2]+350.:continue
  Y=(P0-o)@P;neg=np.minimum(w[2]-o[2],el[2]-o[2])
  proj=maximum_filter(field(samples(Y,paneltri),1),9)
  proj=gaussian_filter(proj,1.)
  for k in [h,h+2,h+4]:
   V=x[sl(k)];S=(V-o)@P;ax,r=fore(V,j,h);rr=norm(r)
   dep=np.maximum(0.,interp(proj,S)+5.-S[:,0]);dep*=ramp(S[:,0],-51.,50.)
   # Press inward around the forearm axis only where the cloth faces the side seam.
   away=-unit(r)
   good=ramp(away@n,-.47,.64)
   cap=[28.,24.,15.][k//2]
   lim=np.clip(rr-[29.,30.,19.][k//2],2.,cap)
   wt=sleeve_mask[k]
   amount=np.minimum(lim,dep*1.16)*good*wt
   delta=unit(.71*n+.29*away)*amount[:,None]
   delta=.59*delta+.48*(KS[k]@delta)
   target[sl(k)]=clip(delta,cap)
 return target
def components(f,count):
 a,b=f.ravel(),f[:,[1,2,0]].ravel()
 m=coo_matrix((np.ones(len(a)),(a,b)),shape=(count,count))
 return connected_components(m,directed=False)[1]
def run(which):
 D=np.zeros((len(X),N[15],3),'f')
 for i in which:
  D[i]=solve(X[i],J[i])
  if i%45==0:print('solve',T[i],round(time.perf_counter()-t0,1),flush=True)
 D=gaussian_filter1d(D,.82,axis=0,mode='nearest')
 for k in (12,13,14):
  zone=pan if k==14 else sl(k-12)
  idx=cKDTree(ref[zone]).query(ref[sl(k)])[1];ch=D[:,zone][:,idx]
  labels=np.zeros(len(idx),int)if k!=14 else components(F[14],len(idx))
  for h in np.unique(labels):
   where=labels==h
   D[:,sl(k)][:,where]=np.mean(ch[:,where],axis=1)[:,None]
  print('hardware',k,len(np.unique(labels)),flush=True)
 np.save("v2.npy",D)
if __name__=='__main__':
 which=range(len(X)) if len(sys.argv)==1 else sorted({i for t in sys.argv[1:]for i in range(int(t)-703,int(t)-698)})
 run(which)
