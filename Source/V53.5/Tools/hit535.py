from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit535 import *
from mathutils.bvhtree import BVHTree
def tree(p,f):
 idx,iv=np.unique(f.ravel(),return_inverse=True)
 return BVHTree.FromPolygons(p[idx].tolist(),iv.reshape(-1,3).tolist(),all_triangles=True)
def hits(t,u):return np.array(t.overlap(u),int).reshape(-1,2)
def selfcheck(t,f):
 a=hits(t,t);a=a[a[:,0]<a[:,1]]
 return a[(f[a[:,0],:,None]!=f[a[:,1],None,:]).all((1,2))]
parts=('Dress 0937 0938 0939 0940 0943 0948 0949 0950 Metal Seat Pin 0959 0960 0961 0963 Cascade Middle Turn 0941 0942 0952 0953').split()
def audit(p,t,V,S=None,L=None,log=True):
 skin=tree(p,t);ext={};N={};iS={}
 if S is not None:
  ext['0973']=tree(S,L);N['0973']=len(hits(skin,ext['0973']))
  iS['0973']=len(selfcheck(ext['0973'],L))
 for k in parts:
  f=F[fl==k];g=ext[k]=tree(V,f);h=hits(skin,g)
  N[k]=len(h)
  iS[k]=len(selfcheck(g,f))
  if log and k in ['Dress','0937','0940','0943']:
   def stats(y):return np.unique(np.floor(y[:,2]/20).astype(int)*20,return_counts=True)
   def brief(y):return list(zip(*[g.tolist()for g in stats(y)]))
   print(k,'joins',brief(V[f[h[:,1]]].mean(1)),'self',brief(V[f[selfcheck(g,f)[:,0]]].mean(1)))
  if len(h) and log:
   u=V[f[h[:,1]]].mean(1)
   print(k,len(h),u.min(0).round().astype(int),u.max(0).round().astype(int))
 nd={k:len(hits(ext['Dress'],ext[k]))for k in ['0973','0940','0937','Metal','Seat','Pin','0948','0949','0950','0943']if k in ext}
 print('skin',sum(N.values()),{k:a for k,a in N.items()if a>0},'dress',nd,'self', {k:a for k,a in iS.items()if a>0},flush=True)
 return N,nd,iS
if __name__=='__main__':
 p=body();D=np.load(U/'offset.npy')
 b=np.load(U/'shorts.npz')
 for V in [v+D]:audit(p,T,V,b['p'],b['f'])
