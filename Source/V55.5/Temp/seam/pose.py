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
for f in [171,190,194,195,196,197,198,199,200,208,216,232,249,300,85]:
 frame(f)
 v=mesh('0940')[1]
 print(f, 'chest',np.round((v[2204]-v[73])*1000), 'arm',*[np.round((mesh(i)[1][k]-v[l])*1000) for i,k,l in [('0938',0,2204),('0939',0,73)]])
