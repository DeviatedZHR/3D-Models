from pathlib import Path
import numpy as np,sys
from mathutils.bvhtree import BVHTree
d=dict(np.load(Path(__file__).resolve().parents[1]/'Temp/fitT1.npz'))
def ramp(x,a,b):
 u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def tree(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def df(x,y,z,X,Y,Z,hip,left,right):
 xl=x-hip[0];yl=y-hip[1]
 w=ramp(X,-.088,.088)
 lateral=np.maximum(0,left[0]-hip[0]-.079)*w+np.maximum(0,hip[0]-right[0]-.079)*(1-w)
 d=(left[1]-hip[1])*w+(right[1]-hip[1])*(1-w)
 pos=np.maximum(0,d+.004)
 neg=np.maximum(0,-d-.112)
 gain=ramp(Z,1.002,.79)
 side=ramp(abs(X),.061,.148)
 dx=np.sign(X)*gain*side*(lateral*.49+pos*.125+neg*.032)
 dy=gain*(ramp(Y,-.047,.054)*pos*.50-ramp(Y,.036,-.081)*neg*.32)
 dz=dy*np.where(d<0,-.25,.14)
 return dx,dy,dz
for f in range(870,966):
 a=d['0972'+str(f)];c=a[[6080,6288]].mean(0)
 l,r=[a[idx].mean(0) for idx in [[2314,2194],[8751,8631]]]
 t=d['0972t'];a0=d['0972r']
 tr=tree(a,t[(a0[t,2].min(1)<1.036)])
 alltrees={}
 for n in ('Dress','0940'):
  p=d[n+str(f)];tri=d[n+'t'];q=d[n+'r']
  v=p+np.stack(df(*p.T,*q.T,c,l,r),axis=1)
  active=tri[q[tri,2].min(1)<1.035]
  body=tree(v,active);hits=tr.overlap(body)
  alltrees[n]=body
  if hits:
   ids=active[[j for i,j in hits]]
   print(f,n,len(hits),'pos',np.round(v[ids].mean((0,1))*1000).astype(int),'base',np.round(q[ids].mean((0,1))*1000).astype(int))
 hits=alltrees['Dress'].overlap(alltrees['0940'])
 if hits:print(f,'layers',len(hits))
