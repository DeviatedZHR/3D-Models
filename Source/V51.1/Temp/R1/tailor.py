"""D fitting experiment. Coordinates are millimetres until export. All masks are spatial and independent of action or frame."""
from cross import *
from scipy.interpolate import PchipInterpolator as PCHIP
from scipy.spatial import cKDTree
import json
B=src('B')
body=np.load(D/'Body/D.npy').astype(float)*1000
def clip(t):return np.clip(t,0,1)
def ramp(x,a,b):
 t=clip((x-a)/(b-a));return t*t*(3-2*t)
def cv(x,xs,ys):return PCHIP(xs,ys)(np.clip(x,xs[0],xs[-1]))
def silhouette():
 # Section radii about a point 20 mm in front of the model origin. Take the first hit, excluding the arms.
 z=np.arange(935,1306,5);az=np.arange(-180,181,3)
 radial=[]
 for h in z:
  seg=section(B,972,h)
  hits=[ray(seg,a,(0,-20)) for a in az]
  radial.append([v[0] if len(v) else 130. for v in hits])
 return np.array(radial)
from scipy.ndimage import map_coordinates,gaussian_filter
profile=gaussian_filter(silhouette(),(.92,1.3),mode='nearest')
def rbody(z,ang):
 return map_coordinates(profile,[(z-935)/5,(np.rad2deg(ang)+180)/3],order=1,mode='nearest')
delta=body-B[972];kt=cKDTree(B[972])
def propagate(p):
 r,ix=kt.query(p,k=6);w=np.exp(-.06*r);w/=w.sum(axis=1,keepdims=True)
 return (w[:,:,None]*delta[ix]).sum(1)*ramp(r[:,0],35,12)[:,None]
def radial(q,i,v):
 x,y,z=q.T;u=abs(x);sign=np.sign(x)
 theta=np.arctan2(x,-y-20);a=abs(theta);r=np.hypot(x,y+20)
 d=r-rbody(z,theta)
 # Preserve the body, its lining, and the small clearance at the innermost garment.
 amount=cv(z,[820,865,905,945,990,1030,1085,1125,1160,1190,1225,1260,1290],[0,.01,.08,.22,.34,.49,.54,.54,.43,.32,.21,.07,0])
 fade=[0,.88,1.,1.][v]
 aspect=.66+.34*ramp(a,.32,1.15)
 cut=amount*aspect*(fade-(fade-.88)*ramp(z,1080,1150)*ramp(z,1250,1190)*ramp(a,1.4,1.9))
 excess=np.maximum(0.,d-5.)
 cut*=ramp(d,7,32)
 cut*=1-.44*ramp(z,1140,1040)*ramp(z,890,982)*ramp(a,1.32,2.12)
 if i in (946,944,940):cut*=ramp(z,1240,1190)+(1-ramp(z,1240,1190))*ramp(a,.45,1.3)
 # Apply a common smooth transform across overlapping side/back pleats.
 pleat=ramp(z,1106,1052)*ramp(z,875,943)*ramp(a,.32,.92)
 rr=r-excess*cut*(1-pleat)-pleat*np.logaddexp((r-144)/11,0)*11*.33
 # A wider opening is graduated through the front panel, not through the dress.
 if i in (940,953):
  strength=[0,5,36,45][v]
  expand=ramp(z,1300,1170)*ramp(a,1.55,.35)*ramp(u,0,21)
  shift=strength*expand*ramp(z,745,990)
  xx=rr*np.sin(theta)+sign*shift
  yy=-rr*np.cos(theta)-20+shift*ramp(a,.22,1.25)*.56
 else:xx=rr*np.sin(theta);yy=-rr*np.cos(theta)-20
 # Drape length varies independently of where the hips were raised.
 zz=z-[0,19,20,16][v]*ramp(z,995,860)
 if i in (944,946,951,952):
  zz=z-[0,19,20,16][v]*ramp(z,995,860)
  if i==946:yy-=1.6*ramp(z,1160,1215)*ramp(z,1290,1260)*ramp(y,-60,-91)
 if i in (940,953):
  yy-=3*ramp(z,1200,1240)*ramp(z,1300,1275)*ramp(y,-85,-116)
  swing=ramp(z,1060,837)
  if v==2:
   zz-=ramp(z,997,840)*(54+45*ramp(a,.40,2.3))
   xx+=sign*32*ramp(u,0,85)*ramp(z,1040,920)*ramp(a,.50,1.45)
   yy+=ramp(z,1050,920)*28*ramp(a,1.45,2.3)
  if v==3:
   zz+=swing*(82+20*ramp(a,.45,1.45))
   xx-=sign*9*swing*ramp(a,.4,1.3)*ramp(u,0,87)
 # The short collar tails leave the centre seam and clasp visible.
 if i==952 and v==3:yy-=6.4
 if i in (948,949,950):
  s=ramp(z,1305,1120)
  zz+=s*[0,3,17,36][v];xx+=sign*s*[0,0,3,8][v]
  yy-=s*4
 return np.stack((xx,yy,zz),1)
def cuff(q,v):
 x,y,z=q.T;u=abs(x)
 axis=np.array([.727,0,-.686])
 a=np.stack([u-106,y-24,z-1335],1)
 t=a@axis;perp=a-t[:,None]*axis
 # Narrow the sleeve at the upper arm. Preserve the upper seam and flare the cuffs.
 change=-[0,.060,.085,.111][v]*ramp(t,97,163)*ramp(t,349,241)+[0,0,.008,.04][v]*ramp(t,310,409)
 perp[:,0]*=np.sign(x)
 return q+change[:,None]*perp
def trail(q,v):
 anchor=np.array([110.,88.,1108.]);x,y,z=q.T
 a=q.copy();a[:,0]=np.abs(x);r=a-anchor
 weight=ramp(np.linalg.norm(r,axis=1),14,155)
 base=radial(np.stack([np.minimum(np.abs(x),137.),np.minimum(y,118.),np.clip(z,1088,1124)],1),1,v)
 u0=np.stack([np.minimum(np.abs(x),137.),np.minimum(y,118.),np.clip(z,1088,1124)],1)
 # Move the bow and its streamers off the waist, relaxing the local warp after the knot.
 mid=np.array([[124.,96.,1108.]])
 central=radial(mid,1,v)-mid
 a+=(base-u0)*(1-weight[:,None])+central*weight[:,None]
 theta=weight*[0,.12,.155,.202][v];c=np.cos(theta);s=np.sin(theta)
 a[:,0]+=r[:,0]*(c-1)+r[:,2]*s*.62
 a[:,2]+=r[:,2]*(c-1)-r[:,0]*s
 a[:,1]+=weight*[0,22,50,32][v]
 a[:,0]*=np.sign(x)
 return a
def rigid(p,o,i):
 from scipy.sparse.csgraph import connected_components
 from scipy.sparse import coo_matrix
 # Preserve the individual metal studs and chain links as rigid islands, including UV seams.
 f=F[i];_,ind=np.unique(p.round(3),axis=0,return_inverse=True)
 a=ind.ravel()[f.ravel()];b=ind.ravel()[np.roll(f,1,axis=1).ravel()]
 n,L=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(ind.max()+1,)*2),directed=False)
 out=o.copy()
 for g in range(n):
  mask=L[ind.ravel()]==g
  if mask.sum()<3:continue
  x=p[mask];y=o[mask];x=x-x.mean(0)
  u,s,w=np.linalg.svd(x.T@(y-y.mean(0)))
  if np.linalg.det(u@w)<0:u[:,-1]*=-1
  rotation=u@w
  if np.trace(rotation)<2.22:
   from scipy.spatial.transform import Rotation
   axis=Rotation.from_matrix(rotation).as_rotvec()
   rotation=Rotation.from_rotvec(axis*.87/np.linalg.norm(axis)).as_matrix()
  out[mask]=x@rotation+y.mean(0)
 return out
def make(v):
 Q={}
 for i,p in B.items():
  if i==972:o=body
  elif i in (973,975):o=p+propagate(p)
  elif 610<=i<=842:o=trail(p,v)
  elif i in (935,936,938,939,941,942,955,956):o=cuff(p,v)
  elif i in (940,944,946,948,949,950,951,952,953) or 1<=i<=8:o=radial(p,i,v)
  else:o=p
  if i in (952,953):o=rigid(p,o,i)
  Q[i]=o.copy()
  if i==937 and (D/'MotionProbe/hood.npy').is_file():
   Q[i]=np.load(D/'MotionProbe/hood.npy').astype(float)*1000
 join=np.load(D.parent/'V50.1/Blender/bridge.npz')['joined']
 for i,j,m,n in join:Q[i][j]=Q[m][n]
 for i,p in Q.items():
  assert np.isfinite(p).all()
 np.savez_compressed(T/f'fit-{v}.npz',**{f'Game_{i:04d}':(q*.001).astype('f') for i,q in Q.items()})
 print(v,'lateral widths',[round(np.ptp(section(Q,940,z).reshape(-1,2)[:,0]))for z in [1200,1160,1125,1090,1050,990,950]])
if __name__=='__main__':
 for v in [1,2,3]:make(v)
