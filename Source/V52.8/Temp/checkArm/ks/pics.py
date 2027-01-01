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

for k in ['UD3','RD3','AD3']:
 for j in ['R','L']:
  sc=S[k];C.window.scene=sc;sc.frame_set(1)
  yaw=35 if j=='R' else -8
  sz=273
  x=(-158 if j=='R' else 153)
  z=1380 if k=='UD3' else 1299
  local['check']=(yaw,0,x,-54,z,sz)
  camera(sc,'check')
  sc.render.resolution_x=746;sc.render.resolution_y=670
  sc.cycles.samples=6
  sc.render.filepath=str(path/(k+'-'+j+'.webp'))
  C.view_layer.update()
  assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=sc.name)
