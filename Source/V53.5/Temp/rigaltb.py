from pathlib import Path
import numpy as np,sys,os
os.environ.setdefault('OMP_NUM_THREADS','2')
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'Tools'))
def pose(p,idx,ws,M):
 A=np.einsum('nk,nkij->nij',ws,M[idx])
 return np.einsum('nij,nj->ni',A[:,:3,:3],p)+A[:,:3,3]
def norm(a):return np.linalg.norm(a,axis=-1)
from mathutils.bvhtree import BVHTree
d=np.load(D/'Temp/rigalt.npz');b=np.load(D/'Temp/bones.npz');V=D.parent/'V53.3'
p,f,idx,ws,names=[d[k]for k in ('p','f','idx','ws','names')]
s=np.load(V/'ProbeX/j.npz')
a=np.load(V/'Temp/S1.npz')
w0=s['weights'];ii=np.array([list(names).index(k)for k in s['names']])
n0=np.argsort(-w0,axis=1)[:,:4];i0=ii[n0];w0=np.take_along_axis(w0,n0,axis=1)
sel=a['ids'][a['part']]=='0972'
h=a['f'];vf=np.cumsum(sel)[h[sel[h[:,0]]]]-1
m0=b['S1'][0]
def edge(f):return np.unique(np.sort(np.column_stack([f.ravel(),np.roll(f,1,axis=1).ravel()]),axis=1),axis=0)
def dt(q,e):return norm(q[e[:,0]]-q[e[:,1]])
def hits(v,f):
 m=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 pair=np.array(m.overlap(m),int).reshape(-1,2)
 pair=pair[pair[:,0]<pair[:,1]]
 return pair[np.all(f[pair[:,0],:,None]!=f[pair[:,1],None,:],(1,2))]
e=edge(f);ev=edge(vf);x,y,z=p.T;u=abs(x);t0=dt(p,e);t1=dt(m0,ev)
np.set_printoptions(precision=2,suppress=True)
print('source exact',np.max(abs(a['v'][0,sel]-m0)))
for i,fi in enumerate(b['frames']):
 m=b['M'][fi]
 q=pose(p,idx,ws,m);o=pose(m0,i0,w0,m);target=b['S1'][i]
 strain=dt(q,e)/t0;strain0=dt(o,ev)/t1
 pair=hits(q,f);pair0=hits(o,vf)
 print('Frame',fi,'hits',len(pair),len(pair0),'strain',np.round(np.percentile(strain,[.1,99,99.9,100]),2),np.round(np.percentile(strain0,[.1,99,99.9,100]),2),'S1 error',np.round(np.percentile(norm(o-target),[50,95,99,100]),2),flush=True)
 if len(pair):
  sub=np.unique(f[pair]);print('src range',p[sub].min(0),p[sub].max(0),'first',p[f[pair[:3]]].mean(2))
 if strain.max()>2.:
  for k in np.argsort(-strain)[:2]:
   i,j=e[k]
   print('max',i,j,p[[i,j]],names[idx[[i,j]]],ws[[i,j]])

