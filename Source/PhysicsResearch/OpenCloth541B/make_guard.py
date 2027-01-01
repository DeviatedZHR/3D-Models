"""Fit four compact supports to evaluated contacts, in millimetres.
No per-frame corrections or vertex IDs are authored by hand. Calibrated to this B1 garment only.
"""
import sys,json,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify as m
import numpy as np
from mathutils import Vector
# centres and radii on the bind surface, push directions at contact in scene space
centres=[[169,-127,905],[32,126,855],[-50,114,813],[-208,-6,856]]
radii=[[170,175,136],[99,110,135],[99,113,143],[113,120,134]]
directions=np.array([[.93,-.055,.37],[.01,.725,-.7],[-.21,.65,-.73],[-.88,.02,.48]],float)
directions/=np.linalg.norm(directions,axis=1)[:,None]
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def basis(rest):
 w=smooth(1-np.linalg.norm((rest[None,:,:]-np.array(centres)[:,None,:])/np.array(radii)[:,None,:],axis=-1))
 w*=smooth((1000.-rest[None,:,2])/46.)
 return w[:,:,None]*directions[:,None,:]
def distances(v,f,b,other,of,target):
 a=m.tree(v,f)
 if a.overlap(b):return 0.
 d=target
 for verts,faces,tr in [(v,f,b),(other,of,a)]:
  for j in np.unique(faces):
   q=tr.find_nearest(verts[j],float(d))[3]
   if q!=None and q<d:d=q
 return d
def fit(v,f,white,mid,features):
 coeff=np.zeros(4,float);v=v.copy()
 for j,disp in enumerate(features):
  h=mid if j==0 else white
  # Only visit triangles with nonzero support plus their complete nearby opposing faces.
  u=f[(np.linalg.norm(disp[f],axis=-1)>.02).any(1)]
  lo=v[u].min((0,1))-14;hi=v[u].max((0,1))+14
  y,t=h;g=t[((y[t].min(1)<hi)&(y[t].max(1)>lo)).all(1)]
  if not len(g):continue
  b=m.tree(y,g)
  # Avoid allowing neighbouring supports to count each other's constraints.
  target=[.95,1.55,1.55,1.45][j]
  def bad(a):return distances(v+disp*a,u,b,y,g,target)<target-1.e-4
  if not bad(0.):continue
  l=0.;r=[9.,4.,4.,3.][j]
  if bad(r):
   # Correct first close vertex inside the central part of this region only.
   u=f[(np.linalg.norm(disp[f],axis=-1)>.45).any(1)]
   if not len(u) or not bad(0.) or bad(r):continue
  for it in range(7):
   a=(l+r)/2
   if bad(a):l=a
   else:r=a
  coeff[j]=r;v+=(r*disp).astype('f')
 return coeff
if __name__=='__main__':
 m.init();F=basis(m.full['out']['p'][-1]);c=[];t=time.perf_counter()
 for i in range(172):
  v,f=m.raw('out',i)
  k=fit(v,f,m.raw('in',i),m.raw('mid',i),F)
  if any(k):print(i,k.round(2),flush=True)
  c.append(k)
 np.savez(m.T/'fit.npz',coeff=c,features=F,ids=np.flatnonzero(np.linalg.norm(F,axis=-1).max(0)>0),seconds=time.perf_counter()-t)