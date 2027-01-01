import numpy as np,bpy,sys,time,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
def tree(X,F):
 return BVHTree.FromPolygons(X.tolist(),F.tolist(),all_triangles=True)
def check(X,F,target):
 print('X',X.shape,F.shape,flush=True)
 T=tree(X,F);i,j=np.array([(i,j)for i,j in T.overlap(T) if i<j]).T
 touch=np.any(F[i,:,None]==F[j,None,:],(1,2));i,j=i[~touch],j[~touch];print('self',len(i),len(touch),flush=True)
 np.savez(p/(target+'.npz'),ii=i,jj=j)
 q=np.round(X[F[i]].mean(1),1)
 print('x z',np.histogram2d(q[:,0],q[:,2],bins=([ -187,-120,-88,-70,-36,36,70,88,120,188],[1350,1410,1430,1460,1490,1520,1560,1590,1620,1700]))[0].astype(int))
if __name__=='__main__':
 a=np.load(p.parents[1]/'v34/final.npz')
 check(a[a.files[0]],a[a.files[1]],'base')
