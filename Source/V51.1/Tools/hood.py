import numpy as np,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
from cross import *
p=src('B')[937];t=F[937];target=t[[1179,1188]].ravel()
close=np.min(np.linalg.norm(p[:,None]-p[target][None,:],axis=2),axis=1)<26
f=t[close[t].any(1)]
def getn(p):
 q=p[f];return np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
old=getn(p)
def check(p):
 if np.any((np.sum(getn(p)*old,axis=1)<=0)&(np.linalg.norm(old,axis=1)>.0001)):return False
 b=BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
 a=np.array([(i,j)for i,j in b.overlap(b) if i<j],int)
 if not len(a):return True
 u,v=a.T
 d=p[f[u]][:,:,None]-p[f[v]][:,None]
 return not np.any(np.min(np.linalg.norm(d,axis=3),axis=(1,2))>.002)
rng=np.random.default_rng(511)
for radius in [.0625,.12,.20,.32,.52,.75]:
 for idx in target:
  mask=np.linalg.norm(p-p[idx],axis=1)<.002
  for dv in rng.normal(size=(36,3)):
   a=p.copy();diff=dv*radius/np.linalg.norm(dv);a[mask]+=diff
   if check(a):
    print('Adjusted index',idx,'vector',diff.tolist());sys.exit(0)
print('trying local patch')
dx=np.array([.308,.316,.897])
for group in [[750,752,753],[755,666,655],[750,752,753,755,666,655]]:
 masks=[np.linalg.norm(p-p[j],axis=1)<.002 for j in group]
 for r in [.08,.13,.18,.26,.36,.5,.7]:
  for trial in range(500):
   a=p.copy();dvs=[]
   for ix,mask in zip(group,masks):
    dv=(dx*(1 if ix>753 or ix<670 else -1)+rng.normal(size=3)*.6)*r
    a[mask]+=dv;dvs.append(dv.tolist())
   if check(a):
    print('group',group,'disp',dvs,flush=True);sys.exit(0)
print('no solution')
