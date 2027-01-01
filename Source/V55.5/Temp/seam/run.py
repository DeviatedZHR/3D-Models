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

def check():
 global v,m
 v,m=record(s.frame_current)
 ts={i:build(i) for i in m}
 row=[len(ts[a].overlap(ts[b])) for a,b in [('0938','0940'),('0939','0940'),('0940','0943'),('0940','0972'),('0940','dress'),('0943','0972'),('0938','0943'),('0939','0943')]]
 return row+[selftest(i,ts[i]) for i in ['0940','0943']]+[len(matches(i,'0943')) for i in ('0938','0939','0940')]
code=Path('V55.5/Tools/seam555.py').read_text('utf-8-sig')
exec(code.replace('354','171'))
evals=seam555(s,180,354)
print(evals,flush=True)
md=obj('0940').modifiers[-1]
rows=[]
for f in [171,180,190,194,195,198,208,215,248,249,250,253,300,315,354,85]:
 md.show_viewport=False;frame(f);r1=check();v1=v['0940'].copy()
 md.show_viewport=True;frame(f);r2=check();delta=float(1000*np.linalg.norm(v1-v['0940'],axis=1).max())
 print(f,r1,r2,round(delta,3),flush=True)
 rows.append({'frame':f,'before':r1,'after':r2,'delta_mm':delta})
Path('V55.5/Audit/seam-M1-test.json').write_text(json.dumps({'test':'M1 in-memory clip retarget only','params':evals,'columns':['0938/0940','0939/0940','0940/0943','0940/0972','0940/dress','0943/0972','0938/0943','0939/0943','0940self','0943self','pins_0938','pins_0939','pins_0940'],'rows':rows},indent=2,ensure_ascii=False),'utf8')
