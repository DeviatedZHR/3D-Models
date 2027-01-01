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
from mathutils.geometry import intersect_ray_tri as hit
from itertools import combinations
def geometry(i):
 d,v=mesh(i)
 d.calc_loop_triangles()
 p=[tuple(t.vertices) for t in d.loop_triangles]
 return [Vector(w*1000) for w in v],p,BVHTree.FromPolygons((v*1000).tolist(),p,all_triangles=True)
def hits(a,b):
 result=[]
 for x,y in [(a,b),(b,a)]:
  for u,v in combinations(x,2):
   p=hit(*y,v-u,u,True)
   if p is not None and (p-u).length<=(v-u).length+.00001:result.append(p)
 return result
dirs=[Vector((math.sin(t),-math.cos(t),.07)).normalized() for t in [0,math.radians(-7),math.radians(45),math.radians(-45),math.pi]]
def check(f):
 frame(f)
 scene={i:geometry(i) for i in ['0937','0938','0939','0940','0943','0972']}
 def visible(p,d):
  return not any(tree.ray_cast(p+d*.05,d,650.)[0] is not None for q,w,tree in scene.values())
 out=[]
 for a,b in [('0938','0940'),('0939','0940'),('0940','0972'),('0938','0943'),('0939','0943')]:
  x,u,t=scene[a];y,v,r=scene[b]
  crosses=[]
  for i,j in t.overlap(r):
   points=hits([x[k] for k in u[i]],[y[k] for k in v[j]])
   if points and max((p-points[0]).length for p in points)>.025:crosses.append(sum(points,Vector())/len(points))
  out.append([a,b,len(crosses),*[sum(visible(p,d) for p in crosses) for d in dirs]])
 return out
data={f:check(f) for f in [180,190,195,200,208,215,235,250,300]}
print(data)
Path('V55.5/Audit/seam-M1-visibility.json').write_text(json.dumps(dict(comment='Outer visibility upper bound. In each BVH triangle pair sample mean of triangle-edge intersections spanning over .025 mm. Test rays from +.05mm. Obstructions from 0937,0938,0939,0940,0943,0972 only, excludes dress, head, cuffs etc. Closer than .05mm untested.',cols=['a','b','paired_triangles','front_0','front_-7','front_45','front_-45','back_180'],rows=data),indent=1),'utf8')
