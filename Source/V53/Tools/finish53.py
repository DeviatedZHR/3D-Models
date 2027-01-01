"""Sewn relief plates. Mesh slots are independent of the original skin/cloth vertex order."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent));sys.dont_write_bytecode=True
from core53 import *
from sleeve12 import points,mesh
from sewing53 import evaluate,make
from bind53 import attach
from mathutils.bvhtree import BVHTree
from hits53 import hits
name=U/(args[0]+'.blend')
rr.load(P if 'create' in args else name)
sc=next(s for s in B.scenes if s.get('trial')=='P3')
activate(sc,171);ob=ids(sc);host=ob['Dress']
p=points(mesh(host));d=np.load(U/'P3.npz')
tag=d['ids'][d['part']];ix=np.flatnonzero(tag=='Dress')
tri=d['f'][tag[d['f'][:,0]]=='Dress']-ix[0]
assert abs(p-np.load(U/'naturalP3.npz')['v'][0,ix]).max()<.001
idx,w,h,uv,f,r=make(p,tri)
if 'create'in args:
 m=B.meshes.new('V53 · 白裙裁褶')
 m.from_pydata((evaluate(p,idx,w,h)*.001).tolist(),[],f.tolist());m.update()
 layer=m.uv_layers.new(name='UVMap')
 for j,poly in enumerate(m.polygons):
  poly.use_smooth=True
  for li in poly.loop_indices:
   i=m.loops[li].vertex_index
   g=np.searchsorted(r[:,1],i)
   layer.data[li].uv=uv[i]*[.96,.108]+[.02,g*.123+.016]
 ma=B.materials.new('V53 · 象牙白折边');ma.use_nodes=True
 ma.diffuse_color=(.94,.91,.95,1.);node=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 node.inputs['Base Color'].default_value=(.93,.89,.93,1);node.inputs['Roughness'].default_value=.59
 m.materials.append(ma)
 o=B.objects.new('P3 / V53 白领折边 · 放射褶 · 前裙压线',m);o['surface53']=True
 coll=B.collections.new('P3 / V53 白裙缝制细节');sc.collection.children.link(coll);coll.objects.link(o)
 o.matrix_world=host.matrix_world.copy()
 info=attach(sc,host,o,idx,w,h*.001)
 print(info,flush=True)
 assert not name.exists()
 C.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(name),compress=True,relative_remap=False)
else:o=next(a for a in sc.objects if a.get('surface53'))
v=[];report={};err=0.;diff=0.;worst=0.
def bvh(m,p):
 q=p*.001;m.calc_loop_triangles();t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return q,t,BVHTree.FromPolygons(q.tolist(),t.tolist(),all_triangles=True)
e=np.c_[f.ravel(),np.roll(f,1,1).ravel()]
def lengths(a):return np.linalg.norm(a[e[:,0]]-a[e[:,1]],axis=1)
poses=np.load(U/'filmP3.npy',mmap_mode='r')
for j in range(172):
 activate(sc,j);m=mesh(o);loc=points(m);ref=points(mesh(host))
 if j<171:diff=max(diff,float(abs(poses[j,ix]-ref).max()))
 err=max(err,float(abs(loc-evaluate(ref,idx,w,h)).max()));v.append(loc)
 if j==1:l0=lengths(loc)
 if j>=1:worst=max(worst,float((lengths(loc)[l0>2]/l0[l0>2]).max()))
 tree=bvh(m,loc)
 if j==171:ft=tree[1].copy()
 for k in ('self','0972','Metal','0937','0940','Cascade','0953','0948','0949','0950','0010','0538','0539'):
  if k=='self':t=tree
  else:
   other=mesh(ob[k]);t=bvh(other,points(other))
  a=hits(*tree,*t,unique=k=='self')
  if a:report.setdefault(k,[]).append((j,a))
print('contacts',[(k,len(v),v[:3])for k,v in report.items()],'max err mm',err,'diff vs original host',diff,'peak',worst,flush=True)
assert err<.001 and diff<.001
np.savez(U/'sewn.npz',v=np.stack(v).astype('f'),f=ft)
rr.dump(D/'Audit/sewing.json',dict(error_mm=err,host_error_mm=diff,peak=worst,contacts=report,vertices=len(h),quads=len(f),segments=r.tolist(),uv='eight non-overlapping islands',max_surface_relief_mm=float(h.max()),checked='F000:171. Self + skin / torso coat / lapel / metal / side / chain / ribbons / head. Base Dress shares the sewn surface, excluded.'))
print('FINISH',flush=True)
