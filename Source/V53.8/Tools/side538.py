from pathlib import Path
import sys,numpy as np
from mathutils.bvhtree import BVHTree as BV
R=Path(__file__).resolve().parents[1];U=R/'Temp'
s=np.load(R.parent/'V53.3/Temp/S1.npz');lab=s['ids'][s['part']];F=s['f'];fl=lab[F[:,0]]
def get(n):
 mask=lab==n
 return mask,(mask.cumsum()-1)[F[fl==n]]
m,g=get('Cascade');D,h=get('Dress')
def tree(p,f):return BV.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def data(tag,seq):
 v=np.load(U/(tag+'.npy'),mmap_mode='r')[:,:len(lab)];a=np.load(U/(tag+'_coat.npz'))
 C,F=a['p'],a['f']
 for f in seq:
  p=v[f,m];q=C[f];z=v[f,D]
  yield f,p,q,F[f],z,v[0,m]
if __name__=='__main__':
 for tag in ('W0','W1'):
  for f,p,q,t,z,r in data(tag,range(172)):
   S=tree(p,g);L=S.overlap(tree(q,t));A=S.overlap(tree(z,h))
   if L or A:
    ids=np.unique(g[[i for i,j in L]]) if L else [0]
    if f>=140 or f<3: print(tag,f,len(L),len(A),p[ids].min(0).round(),p[ids].max(0).round(),r[ids].min(0).round(),r[ids].max(0).round())

