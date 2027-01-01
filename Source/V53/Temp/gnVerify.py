from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from core53 import *
import bind53
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='P3')
activate(sc,171)
host=ids(sc)['Dress']
host.data.calc_loop_triangles()
tri=np.asarray([list(t.vertices)for t in host.data.loop_triangles],dtype='i')[::33][:129]
rnd=np.random.default_rng(437)
w=rnd.random(tri.shape)
w/=w.sum(1,keepdims=True)
h=rnd.uniform(-.003,.003,len(w))
m=B.meshes.new('V53-test');m.from_pydata(np.zeros((len(h),3)),[],np.arange(len(h)//3*3).reshape(-1,3).tolist())
o=B.objects.new('V53-test',m);sc.collection.objects.link(o);o.matrix_world=host.matrix_world.copy()
print(bind53.attach(sc,host,o,tri,w,h),flush=True)
def points(o):
 m=o.evaluated_get(C.evaluated_depsgraph_get()).data
 p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
 return p.astype('d')
def verify(host,o):
 for fr in [0,37,85,120,130,150,160,171]:
  activate(sc,fr)
  x=points(host)[tri];q=points(o)
  n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
  n=n/np.maximum(1e-16,np.linalg.norm(n,axis=1)[:,None])
  expected=(x*w[:,:,None]).sum(1)+h[:,None]*n
  error=np.linalg.norm(q-expected,axis=1)
  peak=error.max()*1e3
  print(fr,peak,'mm',flush=True)
  assert peak<.002
verify(host,o)
for t in list(B.scenes):
 if t!=sc:B.scenes.remove(t)
bpy.ops.wm.save_as_mainfile(filepath=str(U/'gnVerify.blend'),compress=True)
rr.load(U/'gnVerify.blend')
sc=next(s for s in B.scenes if s['trial']=='P3')
host=next(o for o in sc.objects if o.type=='MESH' and o.name.endswith(' / Dress'))
verify(host,sc.objects['V53-test'])
