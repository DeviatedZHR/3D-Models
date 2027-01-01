"""Evaluate pose-space waist ease on surfaces hidden by the outer coat."""
import numpy as np,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree as BV
def ramp(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2*t)
def norm(a):return np.linalg.norm(a,axis=1)
base=Path(__file__).resolve().parents[1]
tag=sys.argv[-1]
d=np.load(base/'Temp'/('fit'+tag+'.npz'))
groups=['0972','Dress','0940']
tri={}
for obj in groups:
 p=d[obj+'r'];t=d[obj+'t'];q=p[t,2].mean(1)
 tri[obj]=t[(q>.88)&(q<1.18)]
def tree(v,ob):return BV.FromPolygons(v.tolist(),tri[ob].tolist(),all_triangles=True)
r=d['Dressr'];x,y,z=r.T
back=ramp(y,-.007,.023)*ramp(z,.98,1.036)*ramp(z,1.13,1.078)
flank=ramp(abs(x),.084,.108)*ramp(z,.941,.99)*ramp(z,1.085,1.034)*ramp(y,.025,-.025)
q=np.stack([np.sign(x)*(.70*back+flank),back-flank*.36,back*.48],1)
for f in range(870,1062):
 if 'Dress'+str(f) not in d:continue
 u,w,c=[d[k+str(f)]for k in groups]
 b=tree(u,'0972');coat=tree(c,'0940')
 n=lambda v:(len(v.overlap(b)),len(v.overlap(coat)))
 if n(tree(w,'Dress'))[0]:
  print(f,[n(tree(w+q*mult*.001,'Dress')) for mult in range(0,5)],flush=True)
