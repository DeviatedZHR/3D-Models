from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
d=dict(np.load(Path(__file__).resolve().parents[1]/'Temp/hem.npz'))
def ramp(v,lo,hi):
 t=np.clip((v-lo)/(hi-lo),0,1);return t*t*(3-2*t)
mask=np.array([x.startswith(('DEF-Thigh','DEF-Knee','DEF-Foot')) for x in d['group']])
t=d['0972t']; t=t[mask[t].sum(1)>=2]
def tree(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def mm(v):return np.round(v*1000).astype(int).tolist()
def test(p,body,base):
 u=body[[6080,6288]].mean(0)
 x,y,z=(p-u).T
 l,r=[body[idx].mean(0) for idx in [[2314,2194],[8751,8631]]]
 w=ramp(x,-.105,.105)
 ky=r[1]+w*(l[1]-r[1]);kz=r[2]+w*(l[2]-r[2])
 C=u[2]-kz;S=u[1]-ky;D=np.sqrt(C*C+S*S)
 c=C/D;s=S/D
 h=-y*s-z*c;g=-y*c+z*s
 m=ramp(h,-.03,.158)*ramp(g,-.047,.029)
 open=ramp(s,.01,.20)
 a=.79*np.clip(s-.013,0.,.33)*np.clip(h,0,.213)*ramp(s,.84,.43)
 b=.044*ramp(s,.68,.90)*ramp(c,.15,.278)
 amount=(a+b)*m
 side=ramp(abs(x),.05,.15)*open*ramp(s,.75,.28)
 dx=x*side*.11*ramp(h,-.11,.108)
 return p+np.stack([dx,-amount*c,amount*s],axis=1)
for f in d['fs']:
 a=d['0972'+str(f)]
 body=tree(a,t)
 k=np.array([a[j].mean(0) for j in [[2314,2194],[8751,8631]]])
 for n in ('Dress','Trim'):
  p=d[n+str(f)];tri=d[n+'t'];q=d[n+'354']
  v=test(p,a,q)
  hits=body.overlap(tree(v,tri))
  if (hits or f in (354,701)) and (n=='Dress' or not f%4):
   j=tri[[i for l,i in hits]].flatten()
   print(f,n,len(hits),'k',mm(k[0]),mm(k[1]),'hit xyz / rest',mm(v[j].mean(0)) if len(j) else '',mm(q[j].mean(0)) if len(j) else '',flush=True)
