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
 o=evaluate(next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render))
 mats['dress']=(o.data,np.array([o.matrix_world@p.co for p in o.data.vertices]))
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

off=(np.abs(v[c])-np.array([.117,.0,1.247]))/[.023,.05,.04]
a=np.linalg.norm(off,axis=1)
ramp=lambda t:(lambda x:x*x*(3-2*x))(np.clip(t,0,1))
cl=(1-ramp((a-.6)/1.15))*(-np.sign(v[c][:,0]))
cm=np.array(matches(c,j)).T

r=np.array([k.vector for k in mesh(c)[0].attributes['U1_seamrest'].data])
fl=(1-ramp((np.linalg.norm((np.abs(r)-[.141,0,1.248])/[.025,.043,.033],axis=1)-.65)/.85))*(-np.sign(r[:,0]))
for f in [171,190,200,208,216,232,249,300,85]:
 v,m=record(f)
 u=build('0972');h=build('dress')
 rows=[]
 left=build('0938');right=build('0939')
 g=np.array([min(u.find_nearest(p)[3],h.find_nearest(p)[3])*1000 if q else 0 for p,q in zip(v[c],fl)])
 g2=np.array([min(left.find_nearest(p)[3],right.find_nearest(p)[3])*1000 if q else 0 for p,q in zip(v[c],fl)])
 rdir=v[c][2204]-v[c][73];rdir/=np.linalg.norm(rdir)
 for dist in [0,1,2,4,6,8]:
  delta=fl*5.4*ramp((g-dist)/6)*(1-ramp((g2-6)/15))*.001 if dist else fl*0
  coat=v[c]+delta[:,None]*rdir
  t=build(c,coat);b=v[j].copy();b[cm[1]]=coat[cm[0]]
  q=build(j,b)
  rows.append((len(t.overlap(left)),len(t.overlap(right)),selftest(c,t),len(t.overlap(u)),len(t.overlap(h)),selftest(j,q),len(q.overlap(u)),len(t.overlap(q))))
 print(f,rows,flush=True)
