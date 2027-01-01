from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
Y=[np.load(p/'combo.npz')[str(i)]for i in range(len(X))]
def norm(A):return np.linalg.norm(A,axis=-1)
def unit(A):return A/norm(A).clip(1e-9)[...,None]
def fn(Z):return np.cross(Z[:,1]-Z[:,0],Z[:,2]-Z[:,0])
def opt(i,j,verts,radius,sign):
 V=pv(Y[i],F[i])
 corners=np.unique(V[verts]);inds=np.where(np.isin(V,corners))[0]
 ix=np.where(np.isin(F[i],inds).any(1))[0]
 other=[k for k in range(len(Y))if k==i or k==j]
 T=F[i][ix]
 A=Y[i].copy()
 ids=np.arange(len(F[i]));B=F[i][~np.isin(ids,ix)]
 inc=np.unique(np.r_[T.ravel()]);W=A[T]
 nx=unit(fn(W))
 def BV(Q,U):return tree(Q,U)
 rest=[(BV(A,B),B)]
 if j!=i:rest.append((BV(Y[j],F[j]),None))
 def cost(D):
  P=A.copy();P[inds]+=D
  ns=fn(P[T]);align=(unit(ns)*nx).sum(1);ar=norm(ns)/norm(fn(W)).clip(1e-9)
  if np.min(align)<.25 or ar.min()<.34:return 99
  tr=BV(P,T);hits=0
  for t,q in rest+[(tr,T)]:
   pr=tr.overlap(t)
   if q is None:hits+=len(pr)
   else:
    for a,b in pr:
     if not set(V[T[a]])&set(V[q[b]]):hits+=1
  return hits+.05*norm(D)+.12*(1-align.min())
 best=cost(np.zeros(3));bd=np.zeros(3)
 rng=np.random.default_rng(62)
 for k in range(360):
  d=unit(rng.normal(size=3))*radius*(k+8)/360
  v=cost(d)
  if v<best:best=v;bd=d
  if best<.11:break
 print('opt',i,verts,round(best,3),bd.round(3),flush=True)
 Y[i][inds]+=bd
opt(3,3,[655,666,755],2.5,1)
opt(6,3,[247,249,248,250],3.75,1)
opt(3,6,[212,204,208,213],2.75,1)
opt(10,10,[375,379,386],1.75,1)
opt(10,10,[377,378,381],1.,1)
opt(10,10,[492,493,494],1.,1)
opt(10,10,[488,505,498],.9,1)
for ids in [[753,752,750],[750],[752],[753],[655],[666],[755]]:
 opt(3,3,ids,2.,1)
for ids in [[374,378,377],[379,376,375],[378],[374],[377],[375],[376],[379]]:
 opt(10,10,ids,.83,1)
print('extra',check(Y))
for (i,j),d in audit(Y,F).items():
 if i==0:continue
 print(i,j,len(d))
 for u,r in d[:4]:
  a,z=F[i][u],F[j][r];print(i,j,u,r,a,z,Y[i][a].mean(0).round(1),Y[j][z].mean(0).round(1))
np.savez(p/'last.npz',**{str(i):q for i,q in enumerate(Y)})
