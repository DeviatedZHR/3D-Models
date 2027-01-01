from pathlib import Path
import sys,json,numpy as np,bpy
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
a=np.load(p/'input.npz');N=a['N'];J=a['J'][1:];n=N[15];A=a['X'];X=A[1:];F=[a['F'+str(k)]for k in range(22)]
D=np.load(p/(args[0]+'.npy'));T=a['T']
def sl(k):return slice(N[k],N[k+1])
def tree(x,f):return BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/max(norm(x),1e-9)
for t in [915,928,1058,1065,1084,1130,1225]:
 i=t-701;Y=X[i].copy();Y[:n]+=D[i]
 j=J[i];o=(j[3]+j[8])*.5;lf=unit((j[3]-j[8])*[1.,1.,0.]);up=np.array((0.,0.,1.));forward=np.cross(lf,up);Q=np.stack([lf,forward,up],1)
 body=tree(Y[N[17]:N[19]],np.vstack([F[17],F[18]+N[18]-N[17]]))
 for a1 in (15,16):
  z=tree(Y[sl(a1)],F[a1])
  for b in [6,7,8,14]:
   cuts=z.overlap(tree(Y[sl(b)],F[b]))
   if not cuts:continue
   r,u=np.array(cuts).T;ids=np.unique(F[b][u])
   pts=Y[sl(b)][ids];cen=(pts-o)@Q;D0=D[i,sl(b)][ids]@Q
   dist=np.array([body.find_nearest(q)[3]for q in pts])
   print(t,a1,b,len(cuts),'center',cen.mean(0).round().astype(int),'std',cen.std(0).round().astype(int),'disp',D0.mean(0).round().astype(int),'gap',np.percentile(dist,[0,50,95]).round(),'rest',np.percentile(A[0,sl(b)][ids,2],[5,95]).round(),flush=True)
