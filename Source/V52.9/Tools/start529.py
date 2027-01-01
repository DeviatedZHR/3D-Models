from pathlib import Path
import sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT.parent/'V52.8'
sys.path[:0]=[str(ROOT/'Tools'),str(OLD/'Tools')]
from rig import *
import validate as v8,forge,links
from pose529 import apply_pose
from mathutils.bvhtree import BVHTree
def original():
 load(dst)
 sc=next(s for s in B.scenes if s['trial']=='AR2')
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 return sc
def read_meshes(sc,names=None):
 dg=C.evaluated_depsgraph_get();out={}
 for o in sc.objects:
  if o.type!='MESH':continue
  name=v8.getid(o)
  if names and name not in names:continue
  o=o.evaluated_get(dg);m=o.data;w=np.array(o.matrix_world);m.calc_loop_triangles()
  p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
  p=(p@w[:3,:3].T+w[:3,3])*1000
  i=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',i.ravel())
  out[name]=(p,i)
 return out
def bvh(t):
 p,i=t;return BVHTree.FromPolygons(p.tolist(),i.tolist(),all_triangles=True)
