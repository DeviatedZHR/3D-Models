from pathlib import Path
import numpy as np,sys
from mathutils.bvhtree import BVHTree as BV
R=Path(__file__).resolve().parents[2]
s=np.load(R/'V53.3/Temp/refsX.npz')
def tree(p,t):
 a,i=np.unique(t.ravel(),return_inverse=True)
 return BV.FromPolygons(p[a].tolist(),i.reshape(-1,3).tolist(),all_triangles=True)
def count(p,t):
 S=tree(p,t)
 return sum(1 for i,j in S.overlap(S)if i<j and not set(t[i]).intersection(t[j]) and np.linalg.norm(p[t[i],None]-p[t[j]],axis=2).min()>.0005)
def filtert(p,t):
 return t[(p[t,2].min(1)>355)&(p[t,2].max(1)<790)&(p[t,0].min(1)>0)]
tr=filtert(s['v'][0],s['f'])
tr=tr[s['part'][tr[:,0]]==9]
for f in [0,140,150,160]:print('source',f,count(s['v'][list(s['frames']).index(f)],tr))
a=np.load(R/'V53.9/Temp/kneeold.npz');b=np.load(R/'V53.9/Temp/kneeraw.npz')
p,q,u,v=a['v'],b['v'],a['socks'],b['socks']
st=a['st'];tr=np.load(R/'V53.4/Temp/result.npz')['f'];tr=filtert(p[0],tr)
def interp(pts,a,b,c,lo=30):
 x,y,z=pts.T
 return np.clip(1-(1.-np.interp(z,[430,490,545,585,635,705],[a,a,b,c,c,1.]))*np.clip((y-5)/(lo-5),0,1),0,1)[:,None]
for aa in [0.,.15,.25,.35,.45,.55,.75,1.]:
 for bb in [.1,.3,.5,.7]:
  for cc in [.25,.5,.75,1.]:
   g=interp(p[0],aa,bb,cc);h=interp(u[0],aa,bb,cc)
   score=[]
   for i in [2,1,3]:
    P=p[i]+(q[i]-p[i])*g;U=u[i]+(v[i]-u[i])*h
    score.extend([count(P,tr),len(tree(P,tr).overlap(tree(U,st)))])
    if any(score):break
   if not any(score):print(aa,bb,cc)

