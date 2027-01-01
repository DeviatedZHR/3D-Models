import numpy as np,sys
from pathlib import Path
from mathutils import Matrix,Quaternion
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
ff=np.load(p/'palmF.npz')
def trial(f,sample=False):
 d=np.load(p/f'palm{f}.npz')
 V=np.vstack([d[str(i)]for i in [0,1,2,3,4]])
 T=[];n=0
 for i in [0,1,2,3,4]:T.extend((ff[str(i)]+n).tolist());n+=len(d[str(i)])
 tr=BVHTree.FromPolygons(V.tolist(),T,all_triangles=True)
 Y=[]
 for i,h in enumerate('LR'):
  a=1-2*i
  M=d['w'+h];W=M[:3,3]*1000;R=M[:3,:3]
  H=d[str(i+6)];q=(H-W)@R
  P=q[q[:,1]>-4]
  P=P[::max(1,len(P)//1300)]
  B=[]
  for ang in ([0,40,60,75,90,105]if sample else [90*gain(f)]):
   N=R@np.asarray(Matrix.Rotation(np.radians(a*ang),3,'Y'))
   X=P@N.T+W
   dx=max(0,4.-np.min(a*X[:,0]))*min(1.,gain(f)*2)
   X[:,0]+=a*dx
   hits=np.array([z-pt[0][2] if (pt:=tr.ray_cast((x,y,z+78),(0,0,-1),230))[0] else 140 for x,y,z in X])
   inside=(P[:,1]>32)&(P[:,1]<72)
   ga=np.min(hits);gb=np.min(hits[inside]);gc=np.percentile(hits[inside],20)
   if sample:print(f,h,ang,np.array([dx,ga,gb,gc]).round(1),len(H),flush=True)
   B.append([ang,a*dx,np.clip(2.2-ga,-11,15)*min(1.,gain(f)*1.6),gb-ga])
  Y.append(B[-1])
 return np.array(Y)

def gain(t):
 f=np.clip(min((t-930)/22,(1038-t)/16),0,1)
 return f*f*(3-2*f)
T=sorted(set(range(931,1039,3))|{1000,946,999,1010,1038,938,970,980,990,948,1031})
Y=np.array([trial(t) for t in T]);F=np.arange(930,1039)
V=np.stack([np.interp(F,T,q)for q in Y.reshape(len(T),8).T]).T.reshape(-1,2,4)
k=np.exp(-np.arange(-6,7)**2/9);k/=k.sum()
for i in range(2):
 V[:,i,0]=90*np.array([gain(t) for t in F])
 for c in [1,2]:
  V[:,i,c]=np.convolve(V[:,i,c],k,'same')*np.clip(np.minimum((F-930)/6,(1038-F)/6),0,1)
np.save(p/'palmo.npy',V)
print(V[70])
