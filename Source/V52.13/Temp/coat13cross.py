import sys,json
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd().parent/'V52.12/Tools'))
from core12 import *
r=Path('../V52.12')
s=dict(np.load(r/'Temp/T1.npz'));labels=s['ids'][s['part']]
film=np.load(r/'Temp/filmT1.npy',mmap_mode='r')
tris=np.load(r/'Temp/trisT1.npy',mmap_mode='r')
hits=json.loads((r/'Audit/fullhits.json').read_text('utf8'))['models']['T1']
def part(n):
 ix=np.flatnonzero(labels==n);f=np.flatnonzero(labels[tris[0,:,0]]==n)
 return film[:,ix[0]:1+ix[-1]],tris[:,f[0]:1+f[-1]]-ix[0]
v,f=part('0940')
def edges(f): return np.unique(np.sort(np.concatenate([f[:,mask]for mask in [(0,1),(1,2),(2,0)]]),axis=1),axis=0)
def dist(v,e):return np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
from mathutils.bvhtree import BVHTree
def tree(v,f):return BVHTree.FromPolygons((v*.001).tolist(),f.tolist(),all_triangles=True)
def hit(p,t,q=None,s=None):
 a=tree(p,t)
 if q is None:q=p;s=t;b=a
 else:b=tree(q,s)
 j=np.asarray(a.overlap(b),dtype='i').reshape((-1,2))
 if b is a:
  j=j[j[:,0]<j[:,1]]
  j=j[~(t[j[:,0],:,None]==s[j[:,1],None,:]).any((1,2))]
 if len(j):j=j[np.linalg.norm(p[t[j[:,0]]][:,:,None]-q[s[j[:,1]]][:,None,:],axis=3).min((1,2))>.002]
 return j

z=json.loads(Path('../V52.12/Audit/seams11.json').read_bytes());seams=np.unique([i for k,l in z.items()for i,j in l if k.startswith("0940")])
p=v[0].astype('d');x,y,z=p.T
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3.-2.*t)
def patch(p,c,r,scale=.9,end=.55,count=12):
 d=(p-c)/r;h=np.linalg.norm(d,axis=1)
 # sample basis vectors by farthest point among vertices inside support ellipsoid
 ix=[int(np.argmin(h))];dis=np.full(len(p),np.inf)
 for _ in range(count-1):
  dis=np.minimum(dis,np.linalg.norm(d-d[ix[-1]],axis=1))
  ix.append(int((dis*(h<scale)).argmax()))
 V=np.c_[np.ones(len(p)),d]
 w=V@np.linalg.pinv(V[ix])
 a=smooth((1.-h)/(1.-end))
 a[seams]=0
 return np.array(ix),w,a
def apply_patch(v,p,c,r,scale=.9,end=.55,count=12):
 ix,w,a=patch(p,c,r,scale,end,count)
 idx=np.where(a>.0)[0];u=v.copy()
 u[:,idx]=v[:,idx]+a[idx,None]*(w[idx]@v[:,ix]-v[:,idx])
 return u
def test(v0,frames):
 total=0;fail=[]
 for i in frames:
  j=hit(v0[i],f[i]);total+=len(j)
  if len(j):fail.append((i,len(j),v[0,f[i,j[0,0]]].mean(0).round().astype(int).tolist()))
 print('count',total,len(fail),fail[:8])
 def closest(n):
  q,g=part(n);frames2=[];errs=[]
  for i in frames:
   j=hit(v0[i],f[i],q[i],g[i])
   if len(j):frames2.append(i);errs.append(len(j))
  if frames2:print(n,frames2[:14],sum(errs))
 for n in ['0937','0938','0939','0972','Dress','Cascade','Middle','0953','0941']:closest(n)
 print('delta max',np.linalg.norm(v0-v,axis=2).max(),np.linalg.norm(v0[1]-v[1],axis=1).max())
 return total
def rotations(f):
 f=f.copy()
 for i,j in [(597,591),(2009,2004),(2379,2382)]:
  idx=np.flatnonzero(np.isin(f[0],(i,j)).sum(1)==2)
  a,b=idx
  p=next(k for k in f[0,a] if k!=i and k!=j)
  q=next(k for k in f[0,b] if k!=i and k!=j)
  f[:,a]=[p,q,i];f[:,b]=[p,q,j]
 return f
f=rotations(f)
def u_test(scale=.7,option=0,gain=1.,size=1):
 u=v.copy()
 for sg in [1,-1]:
  u=apply_patch(u,p,[sg*133.,1.,1233.],np.array([68,49,70])*size,scale,.49)
 u=v+gain*(u-v)
 return u

u=u_test(size=.83,gain=.78)
v_col,fd=part('0937')
for delta in [(5,0,0),(7,0,-6),(12,0,-6),(15,1,-12),(22,0,-9),(12,8,-5),(10,-3,-10),(10,0,-18),(12,-4,-9)]:
 a=u.copy()
 for sg in (-1,1):
  w=smooth((sg*x-95)/21)*smooth((-y-35.)/27.)*smooth((z-1250)/39.)
  w[seams]=0.
  a+=np.float32(w[:,None]*np.array([delta[0]*sg,*delta[1:]]))
 print(delta,[(fr,len(hit(a[fr],f[fr])),len(hit(a[fr],f[fr],v_col[fr],fd[fr])))for fr in [130,150]])
q,g=part('0941')
w=smooth((x-117.)/69.)*np.exp(-((z-987.)/82.)**2)
for dx in [3,5,8,10,13,15,18,21]:
 a=u.copy();a[:,:,0]-=dx*w
 print('cuff',dx,[(fr,len(hit(a[fr],f[fr],q[fr],g[fr])),len(hit(a[fr],f[fr])))for fr in [136,138]])

