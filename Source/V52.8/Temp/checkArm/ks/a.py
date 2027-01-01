from pathlib import Path
import sys, numpy as np, json, math
sys.dont_write_bytecode=True
D=Path('D:/model/V52.8');path=Path(__file__).parent
sys.path.insert(0,str(D/'Tools'))
from rig import *
from validate import meshdata,getid
from mathutils.bvhtree import BVHTree
load(dst)
S={sc['trial']:sc for sc in B.scenes}
def meshes(s):return {k:(v[0]*1000,v[1])for k,v in meshdata(s).items()}
def weights(ob,ids=None):
 g={};ct=0
 for i in range(len(ob.data.vertices)) if ids is None else ids:
  ct+=1
  for v in ob.data.vertices[i].groups:
   if v.weight<0.000001:continue
   n=ob.vertex_groups[v.group].name
   g[n]=g.get(n,0)+v.weight
 return {n:round(g[n]/ct,4) for n in sorted(g,key=lambda x:-g[x])if g[n]/ct>1e-4}
def oblist(s):return {getid(o):o for o in s.objects if o.type=='MESH'}
def arm(s):return next(o for o in s.objects if o.type=='ARMATURE')

sc=S['UD3'];m=meshes(sc);obs=oblist(sc)
for k,(p,f) in sorted(m.items()):
 if p[:,2].min()>1590 or p[:,2].max()<1200 or max(abs(p[:,0]))<90:continue
 o=obs[k]
 print(k,len(p),o.name,[s.material.name for s in o.material_slots],np.round([p.min(0),p.max(0)]).astype(int).tolist(),str(weights(o))[:200])
print('BONES', [b.name for b in arm(sc).pose.bones])
