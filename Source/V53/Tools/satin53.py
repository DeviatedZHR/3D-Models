"""Transfer the underlying Dress material with its two mapping layers by triangle sampling."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));sys.dont_write_bytecode=True
from core53 import *
from sleeve12 import points,mesh
from sewing53 import make
rr.load(U/'raised.blend')
sc=next(s for s in B.scenes if s.get('trial')=='P3')
activate(sc,171);host=ids(sc)['Dress'];o=next(a for a in sc.objects if a.get('surface53'));m=o.data
p=points(mesh(host));d=np.load(U/'P3.npz');tag=d['ids'][d['part']];ix=np.flatnonzero(tag=='Dress')
tri=d['f'][tag[d['f'][:,0]]=='Dress']-ix[0];idx,w,h,uv,f,r=make(p,tri)
assert len(idx)==len(m.vertices)
src=host.data
slots=[{} for _ in src.vertices]
for poly in src.polygons:
 for i in poly.loop_indices:slots[src.loops[i].vertex_index][poly.index]=i
dst=[]
for a,b,c in idx:
 shared=set(slots[a])&set(slots[b])&set(slots[c])
 assert shared,(a,b,c)
 j=min(shared)
 dst.append([slots[t][j]for t in (a,b,c)])
loops=np.array([k.vertex_index for k in m.loops])
for l in src.uv_layers:
 base=np.array([k.uv[:]for k in l.data])
 sampled=np.einsum('ij,ijk->ik',w,base[dst])
 new=m.uv_layers.new(name=l.name);new.data.foreach_set('uv',np.ascontiguousarray(sampled[loops],'f').ravel())
 if l.active_render:new.active_render=True
m.uv_layers.active_index=0
old=m.materials[0];m.materials[0]=src.materials[0]
if old.users==0:B.materials.remove(old)
m.update();o.update_tag();activate(sc,171)
print('satin',m.materials[0].name,m.uv_layers.keys())
C.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(U/'satin.blend'),compress=True,relative_remap=False)
