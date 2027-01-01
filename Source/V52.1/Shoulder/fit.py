"""V52.1. Shoulder seam coordinated warp in mm, base and exports in metres."""
from pathlib import Path
import numpy as np, hashlib,json,sys
D=Path(__file__).resolve().parent; R=D.parents[1]
src=R/'V52/Fit/fit-V52.npz';faces=R/'V51.1/Temp/tri.npz';bridge=R/'V50.1/Blender/bridge.npz'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='58958e711ee40ac50161d58f7547e4dcf3257431efa4e069a43b2c9a30999894'
with np.load(src) as a: P={int(k[-4:]):a[k].astype(float)*1000 for k in a.files}
with np.load(faces)as a:F={int(k):a[k] for k in a.files if k.isnumeric()}
with np.load(bridge)as a:B={k:a[k] for k in ['joined','anchors974','anchors975']}
assert set(F)==set(P) and len(F)==128
def sm(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
targets={'S1':8.,'S2':14.,'S3':17.}
which=(0,937,938,939,940,943,954,958,974)
h=1340.5732138240346
def fit(p,a):
 # Shoulder sweep span and vertical slope. Keep the shell below the turned edge.
 d,s={0:(42.,.24),8:(42.0,.24),14:(42.5,.225),17:(41.5,.185)}[a]
 x,y,z=p.T
 r=abs(x)
 # Outside projection normal to the E2 upper arm. Lock its seam and underarm.
 n=(r-108.78)*.733+(z-h)*.680
 u=(r-159.1)/d
 v=(n-31.5)/35.
 m=np.clip(np.minimum(u,v),0,1.1)*sm(z,1220,1302)
 dx=-a*m
 dz=-a*m*s
 return p+np.column_stack([np.sign(x)*dx,0*x,dz])
def make(a):
 q={i:fit(p,a) if i in which else p for i,p in P.items()}
 # Compensate the rear rim of the clasp on the compressed shell.
 q[954][:,1]+=min(a*.066,.90)*sm(P[954][:,1],24,43)
 return {i:(p*.001).astype('<f4')for i,p in q.items()}
def cross(p,f,h):
 a=p[f].reshape(-1,3);b=p[f[:,[1,2,0]]].reshape(-1,3)
 sel=(a[:,2]>h)!=(b[:,2]>h);a=a[sel];d=b[sel]-a
 return a+d*((h-a[:,2])/d[:,2])[:,None]
def width(q,h=h):
 a,b=[cross(q[i].astype(float)*1000,F[i],h) for i in (938,939)]
 return a[:,0].max()-b[:,0].min()
if __name__=='__main__':
 for name,a in targets.items():
  q=make(a)
  for i,j,m,n in B['joined']: assert np.array_equal(q[i][j],q[m][n])
  for i in [974,975]:
   for j,m,n in B[f'anchors{i}']:assert np.array_equal(q[i][j],q[m][n])
  print(name,width(q),[i for i in P if not np.array_equal((P[i]*.001).astype('f'),q[i])])
  p=D/(name+'.npz');np.savez_compressed(p,**{f'Game_{i:04d}':x for i,x in q.items()})

