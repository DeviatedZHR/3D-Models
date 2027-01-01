import numpy as np,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
d=dict(np.load(base/'Temp/fit.npz'))
frames=d['frames']
def vs(k,f):return d['09'+str(k)+'_'+str(f)]*1000
def tris(k):return d['09'+str(k)+'_t']
def tree(k,v):
 return BVHTree.FromPolygons(v.tolist(),tris(k).tolist(),all_triangles=True)
def selfhit(k,t):
 ts=tris(k);return sum(1 for i,j in t.overlap(t) if i<j and not set(ts[i]).intersection(ts[j]))
def factor(k,rad=(27,50,37),center=(141,0,1248)):
 x=np.linalg.norm((np.abs(vs(k,'r'))-center)/rad,axis=1)
 t=np.clip((1.66-x)/.96,0,1);return (t*t*(3-2*t))[:,None]
def find(f,k=39):
 arm,coat,skin=[vs(i,f) for i in [k,40,72]]
 body=tree(72,skin)
 suit=BVHTree.FromPolygons((d['Dress_'+str(f)]*1000).tolist(),d['Dress_t'].tolist(),all_triangles=True)
 sg=1 if k==38 else -1
 w=factor(k)
 g=factor(40)*np.clip(sg*coat[:,0],0,1)[:,None]
 def field(v,h):
  q=(h[:,0]>0)
  out=np.ones(len(v))
  out[q]=[min(suit.find_nearest(p)[3],body.find_nearest(p)[3])for p in v[q]]
  t=np.clip((out-.65)/6.,0.,1.)
  return h*(t*t*(3.-2*t))[:,None]
 # Broad-phase triangles confined to the local interfaces for parameter fitting.
 def local(k,v,h):
  t=tris(k);ts=t[h[t].max((1,2))>.0];ids,t0=np.unique(ts.ravel(),return_inverse=True)
  q=t0.reshape(-1,3).tolist()
  return lambda p:BVHTree.FromPolygons(p[ids].tolist(),q,all_triangles=True)
 a=local(k,arm,w);b=local(40,coat,g);w=field(arm,w);g=field(coat,g)
 def h(A,B,full=False):
  tr1=a(A);tr2=b(B)
  return [len(tr1.overlap(tr2)),len(tr1.overlap(body)),len(tr2.overlap(body)),len(tr2.overlap(suit))]
 print(f,k,'base',h(arm,coat))
 from math import sin,cos,radians
 for t in range(-40,141,20):
  q=np.array([sg*cos(radians(t)),-sin(radians(t)),.18*sin(radians(t))])
  print(t,*['/'.join(map(str,h(arm+q*x*w,coat-q*y*g)))for x,y in [(4,2),(2,5),(5.5,1),(6,3)]])
if __name__=='__main__':
 for f in [171,195,199,208,456,85]:find(f)
