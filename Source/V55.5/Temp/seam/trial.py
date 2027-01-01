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
from mathutils.kdtree import KDTree
def record(f):
 frame(f)
 sets=['0938','0939','0940','0943','0972']
 mats={i:mesh(i) for i in sets}
 points={i:v.copy() for i,(m,v) in mats.items()}
 polys={i:[tuple(p.vertices) for p in m.polygons] for i,(m,v) in mats.items()}
 return points,polys
def build(k,p=0):
 return BVHTree.FromPolygons((v[k] if not isinstance(p,np.ndarray) else p).tolist(),m[k])
def matches(i,j):
 d=KDTree(len(v[i]))
 for k,p in enumerate(v[i]):d.insert(p,k)
 d.balance()
 return [(q[1],k)for k,p in enumerate(v[j])if(q:=d.find(p))[2]<.000001]
def selftest(i,tt):
 return sum(1 for a,b in tt.overlap(tt) if a<b and not set(m[i][a]).intersection(m[i][b]))
def fields():
 out={}
 for i,sg in [('0938',1),('0939',-1)]:
  w=v[i]
  off=(w-np.array([sg*.117,-.004,1.247]))/[.028,.055,.045]
  a=np.linalg.norm(off,axis=1)
  t=np.clip((a-0.6)/1.15,0,1)
  out[i]=(1-t*t*(3-2*t))
 return out
v,m=record(171)
fl=fields()
c='0940';j='0943'
ms={i:np.array(matches(i,j)).T for i in fl}
for f in [171,190,194,200,208,216,232,240,249,300,85]:
 v,m=record(f)
 t=build(c);u=build('0972')
 for i,sg in [('0938',1),('0939',-1)]:
  rows=[]
  for dist in [0,2,4,6,8,10]:
   a=v[i]+fl[i][:,None]*np.array([sg,0,0])*.001*dist
   b=v[j].copy();b[ms[i][1]]=a[ms[i][0]]
   q=build(i,a);r=build(j,b)
   rows.append((len(q.overlap(t)),len(q.overlap(r)),len(t.overlap(r)),selftest(i,q),len(q.overlap(u)),selftest(j,r),len(r.overlap(u))))
  print(f,i,rows,flush=True)
