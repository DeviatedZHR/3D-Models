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

  g=gain(f);ang=90*g
  N=R@np.asarray(Matrix.Rotation(np.radians(a*ang),3,'Y'))
  X=P@N.T
  yaw=np.clip(np.max((5.-a*(X[:,0]+W[0]))/np.maximum(47,-X[:,1])),0,.31)*min(1,4*g)
  N=np.asarray(Matrix.Rotation(a*yaw,3,'Z'))@N
  pitch=0.
  for j in range(3):
   X=P@(np.asarray(Matrix.Rotation(-pitch,3,'X'))@N).T+W
   hits=np.array([z-pt[0][2] if (pt:=tr.ray_cast((x,y,z+75),(0,0,-1),185))[0] else 130 for x,y,z in X])
   mask=P[:,1]>15
   angle=np.max((1.9-hits[mask])/np.maximum(27.,W[1]-X[mask,1]))
   pitch=np.clip(pitch+angle,-.112,.35)*min(1,4*g)
  Y.append([ang,a*yaw,pitch,min(hits)])
 return np.array(Y)
def gain(t):
 f=np.clip(min((t-944)/17,(1038-t)/16),0,1)
 return f*f*(3-2*f)
T=sorted(set(range(946,1039,3))|{1000,946,999,1010,1038,970,980,990,948,1031})
Y=np.array([trial(t) for t in T]);F=np.arange(930,1039)
V=np.stack([np.interp(F,T,q)for q in Y.reshape(len(T),8).T]).T.reshape(-1,2,4)
k=np.exp(-np.arange(-3,4)**2/3.0);k/=k.sum()
for i in range(2):
 V[:,i,0]=90*np.array([gain(t) for t in F])
 for c in [1,2]:
  V[:,i,c]=np.convolve(V[:,i,c],k,'same')*np.clip(np.minimum((F-944)/5,(1038-F)/4),0,1)
 V[:,i,2]+=np.maximum(0,.075*(1-abs(2*V[:,i,0]/90-1)))
V[:,1,2]+=np.interp(F,[930,944,946,948,953,956,960,1038],[0.,0.,.04,.062,.047,.019,0.,0.])
np.save(p/'flat.npy',V)
for t in [946,950,965,1000,1031,1034,1037]:print(t,V[t-930].round(3))
