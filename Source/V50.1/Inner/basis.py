from pathlib import Path
import numpy as np,os,sys
v=Path(__file__).resolve().parents[2]/'V50'
sys.path.insert(0,str(v/'Physics/engine'))
import skin as sk
l=np.load(v/'Lining/lining.npz');b=np.load(v/'Physics/Anatomy/body.npz')
p=sk.xyz[sk.sel(946)]*1e3;ids=sk.ids[sk.sel(946)];w=sk.w[sk.sel(946)];t=sk.tris(946)

from scipy.spatial import cKDTree
from functools import lru_cache
sys.path.insert(0,str(v/'Physics'))
os.environ['NUMBA_CACHE_DIR']=str(Path(__file__).resolve().parent/'jit')
def lbs(P,J,W,R,B):
 return np.sum(W[...,None]*(np.einsum('nkij,nkj->nki',R[J],P[:,None]-sk.bind[J]*1e3)+B[J]),axis=1)
@lru_cache(None)
def get(name,j):
 A=np.fromfile(v/f'Motion/Clips/{name}.bin','<f4').reshape(-1,156,7)[j-1:j];r,s=sk.matrices(A)
 R=r[0];B=s[0]*1000
 d=np.load(v/f'Cache/Anatomy/Delta/{name}.npz')
 V=lbs(b['pos']*1e3,b['ids'],b['weights'],R,B)
 dV=np.zeros_like(V)
 dV[d['body_idx']]=d['body'][j-1].astype(float)*1e3
 return R,B,V,dV
def query(x,v,f=None):
 # exhaustive if f is omitted. x and v in mm. Returns signed depth positive in air.
 if f is None: f=b['faces']
 a,bb,c=v[f].transpose(1,0,2)
 n=np.cross(bb-a,c-a)
 norm=np.maximum(1e-24,np.sum(n*n,axis=1))
 def dot(a,b):return (a*b).sum(-1)
 def mag(a):return np.sqrt(dot(a,a))
 u=[]
 for y in x:
  v0,v1,v2=a-y,bb-y,c-y
  l0,l1,l2=mag(v0),mag(v1),mag(v2)
  solid=np.sum(np.arctan2(dot(np.cross(v0,v1),v2),l0*l1*l2+dot(v0,v1)*l2+dot(v1,v2)*l0+dot(v2,v0)*l1))/(2*np.pi)
  vn=np.sum(v0*n,axis=1)/norm
  inside=np.ones(len(f),bool); dist=np.full(len(f),1e9)
  for z,q in ((v0,v1),(v1,v2),(v2,v0)):
   e=q-z
   inside &= dot(np.cross(z,e),n)>0
   d=z+e*np.clip(-dot(z,e)/np.maximum(1e-18,dot(e,e)),0,1)[:,None]
   dist=np.minimum(dist,dot(d,d))
  dist[inside]=vn[inside]**2*norm[inside]
  i=dist.argmin()
  u.append((np.sqrt(dist[i])*(1 if abs(solid)<.5 else -1),solid,i))
 return np.asarray(u)

