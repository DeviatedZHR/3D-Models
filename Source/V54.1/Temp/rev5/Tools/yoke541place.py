from pathlib import Path
import sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R.parent/'V53.16';sys.path[:0]=[str(R/'Tools'),str(A/'Tools')]

import cv2
D=dict(np.load(T/'yoke541fit.npz'));f=D['ff'];p=D['base'];x=p[f].copy()
norm=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);print((norm[:,0]*np.sign(x[:,0,0])).min())
q=x[:,:,1:].copy()
q[:,:,0]*=np.sign(x[:,0,0,None]);q[:,:,1]+=(x[:,0,0,None]<0)*56
q-=q.min((0,1))
for key in ['KS_Bake16','KS_Textile54']:
 uv=np.load(T/f'yoke541-{key}.npy')
 scale=1600
 img=np.zeros((scale,scale),'uint8')
 for tri in (uv*scale).astype('i'):
  cv2.fillConvexPoly(img,tri,1)
 size=1.
 for i in range(35):
  u,v=np.ceil(q.max((0,1))*size).astype(int)+6
  occ=cv2.boxFilter(img,cv2.CV_32F,(int(u),int(v)),anchor=(0,0),normalize=False)
  indices=np.argwhere(occ[:-v,:-u]==0)
  if len(indices)>0:break
  size*=.87
 iy,ix=indices[0]
 a=(q*size+[ix+3,iy+3])/scale
 D[key]=a.astype('f').reshape(-1,2)
 print(key,ix,iy,u,v,size,a.min((0,1)),a.max((0,1)))
np.savez(T/'yoke541place.npz',**D)
