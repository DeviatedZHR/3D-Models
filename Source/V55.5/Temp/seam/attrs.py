from pathlib import Path
import sys,bpy,numpy as np,math,json,time,hashlib
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
path=next(Path('D:/model/V55.4/Blender').glob('*-M1.blend'))
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s
def obj(id):return next(o for o in s.objects if o.name.startswith('K2 / '+id+'.') or o.name=='K2 / '+id)
def evaluate(o):return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
def mesh(id):
 m=evaluate(obj(id));M=m.matrix_world;d=m.data
 verts=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',verts.ravel())
 verts=verts@np.array(M.to_3x3()).T+np.array(M.translation)
 return d,verts
def tree(id):
 d,v=mesh(id);return BVHTree.FromPolygons(v.tolist(),[p.vertices[:] for p in d.polygons],all_triangles=False)
def frame(f): s.frame_set(f);bpy.context.view_layer.update()
ids=['0937','0938','0939','0940','0941','0942','0943']
temp=Path('D:/model/V55.5/Temp/seam')
frame(171)
for i in ('0938','0939','0940'):
 d,v=mesh(i)
 at=d.attributes['U1_seamrest']
 p=np.array([k.vector for k in at.data])
 print(i, p.min(axis=0),p.max(axis=0),np.linalg.norm(p-v,axis=1).mean())
 for sign in [1,-1]:
  k=np.linalg.norm(v-[.117*sign,-.004,1.247],axis=1).argmin()
  print(k,v[k],p[k])
