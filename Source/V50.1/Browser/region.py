"""In-memory rear coverage check, independent of the browser ID pass. Local broad phase for V50.1 weight iteration.
A diagnostic projection of selected cloth and body surfaces, not a render or depth validation.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from base import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cameras import camera
from numba import njit
@njit
def buffer(p,T,image):
 h,w=image.shape
 for a,b,c in T:
  X,Y,Z=p[a];x,y,z=p[b];u,v,t=p[c]
  if min(Z,z,t)<=0:continue
  ax=x-X;ay=y-Y;bx=u-X;by=v-Y;det=ax*by-ay*bx
  if abs(det)<1e-10:continue
  for j in range(max(0,int(min(y,v,Y))),min(h,1+int(max(y,v,Y)))):
   for i in range(max(0,int(min(x,u,X))),min(w,1+int(max(x,u,X)))):
    s=i+.5-X;r=j+.5-Y
    q=(s*by-r*bx)/det;g=(r*ax-s*ay)/det
    if q>=0 and g>=0 and q+g<=1:
      image[j,i]=max(image[j,i],Z+q*(z-Z)+g*(t-Z))
def projection(k,pos):
 d=camera(k);c=d['cam'];s=c['span']
 a,b=c['yaw'],c['pitch'];ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b)
 x,y,z=(pos-d['target']).T
 t=1/(1-.18*((sa*x-ca*y)*cb+sb*z))
 return np.ascontiguousarray(np.c_[(1+c['x'])*430+(ca*x+sa*y)*790*t/s,(1-c['y'])*395-((-sa*x+ca*y)*sb+cb*z)*790*t/s,t])
CLOTH=I[np.isin(owner[I[:,0]],[937,938,939,940,941,942,943,944,945,946,947])]
def count(k,m,b,full=False,inner=None):
 z=np.zeros((790,860));skin=z.copy();p=projection(k,m)
 buffer(p,CLOTH,z)
 buffer(p[extra[974]['anchors']],extra[974]['faces'],z)
 buffer(projection(k,b),extra[972]['faces'],skin)
 if inner is not None:
  z=np.maximum(z,skin);skin[:]=0;buffer(projection(k,inner),extra[975]['faces'],skin)
 mask=skin>z
 if full:return mask
 def region(x,y,w,h):return int(mask[y:y+h,x:x+w].sum())
 return [region(*a)for a in ([(288,335,45,47),(522,337,45,47),(180,278,246,263),(426,278,246,263)] if k=='guide-007' else [(235,517,49,59),(133,470,193,180)])]
if __name__=='__main__':
 from tailor import create
 _,p,j,w0=create()
 for k in ['guide-007','left-063']:
  old=np.load(D/'Pilot'/(k+'.npz'))
  print(k,[count(k,old[n],old[n+'972'])for n in ['raw','pose','final']])
  nm,f=k.split('-');r,b=at(nm,int(f))
  print('candidate',count(k,lbs(p,j,w0,r,b),old['raw972']))

