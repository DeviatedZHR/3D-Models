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

orig=np.load(D.parent/'V53.4/Temp/result.npz')['p']
new=np.load(D/'Temp/body.npy')
p+=new-orig
t0=dt(p,e)
res=[]
for fi in range(172):
 q=pose(p,idx,ws,b['M'][fi])
 strain=dt(q,e)/t0
 pair=hits(q,f)
 res.append([fi,len(pair),float(strain.min()),float(strain.max())])
 if len(pair):print('hit',fi,len(pair),p[f[pair[0]]].mean(1).round(2).tolist(),flush=True)
 if fi%15==0:print('frame',fi,'strain',strain.max(),flush=True)
print('summary',np.array(res).max(0),np.array(res).min(0))
np.savetxt(D/'Temp/rigall.txt',res)

