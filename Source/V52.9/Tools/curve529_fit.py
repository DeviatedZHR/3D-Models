"""Reconstruct the 13.4 mm endpoint used by curve529.apply().
1. blender -b --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 -P V52.9/Tools/curve529_source.py
2. python -B -X utf8 V52.9/Tools/curve529_fit.py [--verify]
Requires NumPy and Numba. The field is written only to Temp/curve/rebuilt.npz.
Use --verify to compare each output array with Tools/curve529.npz. In an
empty rebuild, copy rebuilt.npz to Tools/curve529.npz before assembly.

Coordinates are in mm, X and Z fixed. Intersect pairs of projected triangles
and impose signed depth separation at all vertices of the overlap polygon.
The 0943 seam supplies the shared unknowns on garment boundary vertices.
Signed clearance is clamped to the existing available space. The objective
penalises deviations of garment vertices from a smooth reference field, with
higher penalties on the body and white underdress. This is a rest geometry
solve. The motion contact checks remain separate from its constraints.
"""

from pathlib import Path
import numpy as np
import sys
tool=Path(__file__).resolve().parent
base=tool.parent/'Temp/curve'
d=np.load(base/'base.npz')
mov=['0972','Dress','0940','0937','0943']
fix=['Metal','Pin','Seat','0948','0949','0950']
p={k:d['p'+k]for k in mov+fix};f={k:d['f'+k] for k in p}
q={k:d['q'+k]for k in mov}
goal=[0.];weight=[1.];vi={}
for k in mov:
 x,y,z=q[k].T
 target=d['desired'+k]
 sel=(abs(x)<89.9)&(y>20)&(z>1251)&(z<1372)
 vi[k]=np.zeros(len(x),'i')
 vi[k][sel]=len(goal)+np.arange(sel.sum())
 w={'0972':7,'Dress':14,'0940':1,'0937':1,'0943':1}[k]*np.ones(len(x))
 goal+=target[sel].tolist()
 weight+=w[sel].tolist()
for k in fix:vi[k]=np.zeros(len(p[k]),'i')
for k in ['0940','0937']:
 ix=np.rint(d['blended'+k]).astype(int)
 if k=='0937':
  j=np.argmin(np.linalg.norm(p[k]-p['0943'][0],axis=1));print('seam',j,p[k][j],p['0943'][0]);ix[j]=-1
 mask=ix!=0;ix[ix==-1]=0
 vi[k][mask]=vi['0943'][ix[mask]]
# Weld UV splits in movement space and test potential diagonal flips.
for k in ['0940','0937','Dress']:
 ms={}
 for i,pt in enumerate(p[k].round(4)):
  if vi[k][i] and not d['blended'+k][i]:vi[k][i]=ms.setdefault(tuple(pt),vi[k][i])
goal=np.array(goal);weight=np.array(weight)
def cross(a,b):
 return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def bary(U,V):
 b=V[:,1]-V[:,0];c=V[:,2]-V[:,0];q=U-V[:,0,None,:]
 det=cross(b,c)
 det[abs(det)<1e-10]=np.nan
 x=cross(q,c[:,None,:])/det[:,None]
 y=cross(b[:,None,:],q)/det[:,None]
 return np.stack((1-x-y,x,y),-1)
def tests(U,V):
 I=np.broadcast_to(np.eye(3),(len(U),3,3))
 for A,B in [(I,bary(U,V)),(bary(V,U),I)]:
  i,j=np.where((A.min(2)>-1e-8)&(B.min(2)>-1e-8))
  yield i,np.column_stack((A[i,j],-B[i,j]))
 a=U[:,:,None,:];b=V[:,None,:,:];r=np.roll(a,-1,1)-a;s=np.roll(b,-1,2)-b
 det=cross(r,s)
 det[abs(det)<1e-10]=np.nan
 t=cross(b-a,s)/det;u=cross(b-a,r)/det
 i,j,l=np.where((t>=0)&(t<=1)&(u>=0)&(u<=1))
 x=t[i,j,l,None];y=u[i,j,l,None]
 yield i,np.column_stack(((1-x)*I[i,j]+x*I[i,(j+1)%3],-(1-y)*I[i,l]-y*I[i,(l+1)%3]))
def make():
 vv=[];cc=[];bb=[];ll=[]
 # Prevent extremely thin inward folds by limiting depth compression of short edges.
 for k in ['0940','0937','0943']:
  edges=np.unique(np.sort(np.stack((f[k].ravel(),np.roll(f[k],-1,axis=-1).ravel()),1),axis=1),axis=0)
  v1,v2=vi[k][edges].T
  x,y,z=(p[k][edges[:,1]]-p[k][edges[:,0]]).T
  same=(v1==v2);length=np.hypot(x,z)
  keep=(~same)&(length<9)&(abs(y)>.3)
  tab=np.zeros((int(keep.sum()),6),int);tab[:,0]=v1[keep];tab[:,1]=v2[keep]
  co=np.zeros_like(tab,float);co[:,1]=np.sign(y[keep]);co[:,0]=-co[:,1];co[tab==0]=0
  rhs=-.66*abs(y[keep])-length[keep]*.35
  vv.append(tab);cc.append(co);bb.append(rhs);ll.extend([k+'-edge']*len(tab))
 F={}
 for k in p:
  a=f[k];t=p[k][a];lo=t.min(1);hi=t.max(1)
  m=(hi[:,0]>-90)&(lo[:,0]<90)&(hi[:,1]>30)&(hi[:,2]>1250)&(lo[:,2]<1375)
  F[k]=a[m]
  if k in ('0940','0937') and k+'alt' in d.files and len(d[k+'alt']):F[k]=np.vstack((F[k],d[k+'alt']))
 for en,k in enumerate(mov[:4]):
  U=p[k][F[k]];lo=U.min(1);hi=U.max(1)
  for l in (mov[en:4]+fix):
   if l==k and k=='0972':continue
   V=p[l][F[l]];vlo=V.min(1);vhi=V.max(1)
   for off in range(0,len(U),120):
    i,j=np.where((lo[off:off+120,None,0]<=vhi[:,0])&(hi[off:off+120,None,0]>=vlo[:,0])&(lo[off:off+120,None,2]<=vhi[:,2])&(hi[off:off+120,None,2]>=vlo[:,2])&(lo[off:off+120,None,1]<vhi[:,1]+17)&(hi[off:off+120,None,1]>vlo[:,1]-17))
    i+=off
    if l==k:
     m=(i<j)&~(F[k][i,:,None]==F[k][j,None,:]).any((1,2));i=i[m];j=j[m]
    if not len(i):continue
    face=np.column_stack((vi[k][F[k][i]],vi[l][F[l][j]]));y=np.column_stack((U[i,:,1],V[j,:,1]))
    for ix,a in tests(U[i][:,:,[0,2]],V[j][:,:,[0,2]]):
     g=(a*y[ix]).sum(1);ids=face[ix]
     mask=(abs(g)>1e-5)&(abs(g)<16)
     a=a[mask]*np.sign(g[mask,None]);ids=ids[mask];g=abs(g[mask])
     rhs=-g+np.minimum(.55*g,.8 if k!=l else .22)
     a[ids==0]=0
     sel=((a*goal[ids]).sum(1)<rhs+3)&(np.abs(a).sum(1)>.0001)
     vv.append(ids[sel]);cc.append(a[sel]);bb.append(rhs[sel]);ll.extend([k+'-'+l]*sum(sel))
 print('constraints',len(ll),len(goal),flush=True)
 np.savez(base/'limits2.npz',v=np.concatenate(vv),c=np.concatenate(cc),b=np.concatenate(bb),l=ll)
make()
g=np.load(base/'limits2.npz')
v,c,b,l=g['v'],g['c'],g['b'],g['l']
# Dual coordinate updates correspond to exact half-space projections, cumulatively on the displacement field.
from numba import njit
@njit(cache=False)
def solve(x,w,v,c,b,steps):
 md=np.zeros(len(b));lam=np.zeros(len(b))
 for i in range(len(b)):
  for j in range(6):md[i]+=c[i,j]**2/w[v[i,j]]
 for it in range(steps):
  err=0.
  for i in range(len(b)):
   r=b[i]
   for j in range(6):r-=c[i,j]*x[v[i,j]]
   if r<=0 and lam[i]<=0:continue
   delta=max(-lam[i],r/md[i])
   lam[i]+=delta;err=max(err,r)
   for j in range(6):x[v[i,j]]+=c[i,j]*delta/w[v[i,j]]
  if err<.0005:break
 return x
x=solve(goal.copy(),weight,v,c,b,1500)
r=b-(c*x[v]).sum(1)
print(r.max(),np.unique(l[r>.001],return_counts=True))
delta={k:x[vi[k]] for k in mov}
for k,j in delta.items():print(k,j.min(),j.max(),abs(j-d['desired'+k]).max(),np.count_nonzero(j))
np.savez_compressed(base/'rebuilt.npz',**delta)

assert r.max()<.001
if '--verify' in sys.argv:
 with np.load(tool/'curve529.npz',allow_pickle=False) as ref:
  assert set(ref.files)==set(delta)
  for k,v in delta.items():assert np.allclose(v,ref[k],atol=1e-6,rtol=0),k
 print('Verified five synchronized arrays',flush=True)
