"""Diagnostic rasterizer for a three-surface anatomical pass. Actual Blender tessellation, z buffer, smooth normal interpolation, 2x linear sampling."""
from pathlib import Path
import cv2,numpy as np,json
from numba import njit
p=Path(__file__).resolve().parent
@njit(cache=True)
def draw(x,f,mat,w,h):
 z=np.ones((h,w),np.float32)*-10000
 idx=np.full((h,w),-1,np.int32)
 N=np.zeros_like(x)
 for tri in f:
  a,b,c=tri;u=x[b]-x[a];v=x[c]-x[a]
  r0=u[1]*v[2]-u[2]*v[1];r1=u[2]*v[0]-u[0]*v[2];r2=u[0]*v[1]-u[1]*v[0]
  for i in tri:
   N[i,0]+=r0;N[i,1]+=r1;N[i,2]+=r2
 intensity=np.zeros(len(x),np.float32)
 for i in range(len(x)):
  v=N[i];m=max(1.e-6,np.sqrt((v*v).sum()))
  k=(v[0]*(-.37)+v[1]*.57+v[2]*.72)/m
  if v[2]<0:k*=-1
  intensity[i]=.48+.5*max(0.,k)+.19*(1.-min(1.,abs(v[2])/m))**3
 x[:,0]=w*.5+x[:,0]*(w/363.)
 x[:,1]=h*.5-x[:,1]*(w/363.)
 rgb=np.zeros((h,w,3),np.uint8)
 for j in range(h):rgb[j,:,:]=np.array([17,28,42])+int(16.*j/h)
 pal=np.array([[101.,231.,209.],[187.,204.,235.],[110.,127.,179.],[255.,100.,59.]])
 for ii in range(len(f)):
  a,b,c=f[ii];kind=mat[ii]
  ax,ay,az=x[a];bx,by,bz=x[b];cx,cy,cz=x[c]
  det=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
  if abs(det)<1e-6:continue
  x0=max(0,int(min(ax,bx,cx)));x1=min(w,int(max(ax,bx,cx))+1)
  y0=max(0,int(min(ay,by,cy)));y1=min(h,int(max(ay,by,cy))+1)
  for j in range(y0,y1):
   for i in range(x0,x1):
    u=((by-cy)*(i-cx)+(cx-bx)*(j-cy))/det
    if u<0.:continue
    v=((cy-ay)*(i-cx)+(ax-cx)*(j-cy))/det
    if v<0. or u+v>1.:continue
    d=u*az+v*bz+(1.-u-v)*cz
    if d<z[j,i]:continue
    z[j,i]=d;idx[j,i]=kind
    m=u*intensity[a]+v*intensity[b]+(1.-u-v)*intensity[c] if kind!=3 else 1.
    for k in range(3):rgb[j,i,k]=min(255.,pal[kind,k]*m)
 return rgb
def view(tag,t):
 a=np.load(p/'sectiondata'/(tag+str(t)+'.npz'))
 return cv2.resize(draw(a['x'],a['f'],a['material'],1040,864),(520,432),interpolation=cv2.INTER_AREA)
out=p/'sectionview';out.mkdir(exist_ok=True)
for i,t in enumerate(list(range(895,931))+list(range(1055,1091))):
 img=np.column_stack([view(tag,t)for tag in ('D','Final')])
 cv2.imwrite(str(out/f'{i:02d}.png'),img[:,:,::-1])
 if not i%10:print('isolated',t,flush=True)
