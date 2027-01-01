from pathlib import Path
import json,hashlib,sys,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];R=D.parent
P={int(k[-4:]):a.astype(float)*1000 for k,a in dict(np.load(R/'V52/Fit/fit-V52.npz')).items()}
F={int(k):a for k,a in dict(np.load(R/'V51.1/Temp/tri.npz')).items() if k.isnumeric()}
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def sm(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def ray(t,a,z,last=True):
 a=np.radians(float(a));V=Vector((np.sin(a),-np.cos(a),0));C=Vector((0,-14,z))
 if last:p,_,_,d=t.ray_cast(C+V*400,-V)
 else:p,_,_,d=t.ray_cast(C,V)
 if p is not None:return np.linalg.norm(np.array(p-C))
 return np.nan
ids=[946,944,940,952];trs={i:tree(P[i],F[i])for i in ids}
for z in (1140,1110,1080,1020,955,880,850,817):
 print(z,list(range(20,81,5)))
 for i in ids:
  print(i,' '.join([str(round(v))if np.isfinite(v:=ray(trs[i],a,z,i in (946,944)))else '---' for a in range(20,81,5)]))
print('others')
for i in [0,969,970,951,845,846,847]:
 print(i,len(P[i]),P[i].min(0),P[i].max(0))

