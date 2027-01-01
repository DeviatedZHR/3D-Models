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
for i in ids:
 o=obj(i)
 print(i, o.name,[(m.type,m.name) for m in o.modifiers],o.hide_render,len(o.data.vertices),[m.name for m in o.data.materials],list(o.keys()))
 print([k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else None)
for f in [171,208,300,85]:
 frame(f)
 ts={k:tree(k) for k in ids}
 print('frame',f)
 for i in ids:
  d,v=mesh(i)
  print(i,len(v),len(d.polygons),np.round(v.min(axis=0)*1000,1),np.round(v.max(axis=0)*1000,1),{j:len(ts[i].overlap(ts[j])) for j in ids if j>i})
