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
exec(Path('V55.5/Tools/seam555.py').read_text('utf8'));seam555(s,360,531)
md=obj('0940').modifiers[-1];report={}
for f in [0,85,171,180,208,300,354,360]:
 md.show_viewport=False;frame(f);a=[mesh(i)[1] for i in ['0940','0943']]
 md.show_viewport=True;frame(f);b=[mesh(i)[1] for i in ['0940','0943']]
 report[str(f)]=[float(np.max(np.linalg.norm(v-w,axis=1)*1000))for v,w in zip(a,b)]
print(report)
Path('V55.5/Audit/seam-archive.json').write_text(json.dumps({'units':'mm','scope':['0940','0943'],'max_vertex_delta':report},indent=1),'utf8')
