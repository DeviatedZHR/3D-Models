import numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
T=Path('Temp');d=np.load(T/'hoodGeo.npz');p=d['0940v'];f=d['0940f'];m=d['0940m']
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(1.e-10,norm(x))[...,None]
def adjacent(f,n):
 w=np.zeros((n,n),'f')
 for i in range(3):
  a,b=f[:,i],f[:,(i+1)%3];w[a,b]=w[b,a]=1
 return w
def adj(f,k):return np.setdiff1d(f[(f==k).any(1)],k)
def cp(v,f,pts):
 import open3d as o3
 sc=o3.t.geometry.RaycastingScene(nthreads=2);sc.add_triangles(np.ascontiguousarray(v,'f'),np.ascontiguousarray(f,'uint32'));r=sc.compute_closest_points(np.ascontiguousarray(pts,'f'),nthreads=2);q=r['points'].numpy();return q,norm(pts-q)
if __name__=='__main__':
 b=d['Dressv'];u=d['Dressf'];q,dr=cp(b,u,p);b=d['0972v'];u=d['0972f'];z,sk=cp(b,u,p)
 for i in [245,248,251,253,254,258,259,260,*range(261,287),294,295,312,313,317,318,319,320,321,2276,2285,2294]:
  print(i,*p[i].round(1),'  ',*q[i].round(1),'  ',dr[i].round(1),sk[i].round(1),'  ',*np.round((q[i]-p[i])/dr[i],1))
 h=np.load(T/'hoodAnim.npz');print([(k,h[k].shape)for k in h.files])
 a=h['0940']
 for i in [271,274,275,279,281,317,319]:
  t=a[:,i]-a[:,adj(f,i)].mean(1)
  print(i,'mean bias',t[[171,37,60,102,122,130,150,160]].round(1).tolist())
