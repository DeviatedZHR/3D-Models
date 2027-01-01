from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
d=dict(np.load(Path(__file__).resolve().parents[1]/'Temp/zoneT1.npz'))
def ramp(v,lo,hi):
 t=np.clip((v-lo)/(hi-lo),0,1);return t*t*(3-2*t)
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
 m=ramp(g,.276,.183)*ramp(h,-.03,.158)*ramp(g,-.047,.029)
 open=ramp(s,.01,.20)
 a=.79*np.clip(s-.013,0.,.33)*np.clip(h,0,.213)*ramp(s,.84,.43)
 b=.044*ramp(s,.68,.90)*ramp(c,.15,.278)
 amount=(a+b)*m
 side=ramp(abs(x),.05,.15)*open*ramp(s,.75,.28)
 dx=x*side*.12*ramp(h,-.14,.10)*ramp(g,.28,.18)
 rear=.0065*ramp(y,-.004,.031)*ramp(z,.08,.015)*ramp(z,-.118,-.025)*ramp(s,.20,.36)*ramp(s,.72,.56)
 dx+=1.1*rear*np.sign(x)*ramp(abs(x),.053,.103)
 dy=rear-amount*c
 dz=amount*s
 r0=base[:,2]
 guard=ramp(r0,1.098,.978)
 w0=ramp(r0,.944,1.011)*ramp(r0,1.235,1.112)*ramp(base[:,1],-.023,.017)*ramp(s,.13,.36)
 buf=(.005+.004*ramp(r0,1.148,1.065))*w0*(1.5 if n=='0940' else 1.)
 buf+=.0038*ramp(abs(base[:,0]),.124,.090)*ramp(r0,1.094,1.181)*ramp(r0,1.351,1.291)*ramp(base[:,1],-.023,.012)*ramp(s,.67,.91)
 front=.0038*ramp(abs(base[:,0]),.129,.101)*ramp(r0,1.215,1.264)*ramp(r0,1.37,1.31)*ramp(base[:,1],-.011,-.054)*ramp(s,.70,.94)
 t=p+np.stack([dx*guard+buf*x*7.+front*x*7.,dy*guard+buf*.73-front*.94,dz*guard-front*.36],axis=1)
 return t
for f in sorted(int(n[4:]) for n in d if n.startswith('0972')and n[-1]!='t'):
 a=d['0972'+str(f)]
 body=tree(a,d['0972t'])
 st={}
 for n in ('Dress','0940'):
  p=d[n+str(f)];tri=d[n+'t'];q=d[n+'354']
  v=test(p,a,q)
  st[n]=tree(v,tri)
  hits=body.overlap(st[n])
  if hits:
   j=tri[[i for l,i in hits]].flatten()
   print(f,n,len(hits),mm(v[j].mean(0)),mm(q[j].min(0)),mm(q[j].max(0)),flush=True)
 hits=st['Dress'].overlap(st['0940'])
 if hits:print(f,'Layer',len(hits),mm(d['Dress354'][d['Dresst'][[i for i,j in hits]]].mean((0,1))))
