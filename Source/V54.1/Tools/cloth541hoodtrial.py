from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
sc=s;R541=ROOT541
import hood541,cloth541hood,cloth541,bpy
hood541.apply(s,o);C.view_layer.update()
s.frame_set(171)
cloth541hood.apply(s,o);C.view_layer.update()
print('loaded',flush=True)
hood='KS_Textile541' in o['0943'].data.uv_layers
hoodframes=[]
if hood:
 arch=dict(np.load(R541/'Temp/clothUV_H0943.npz'))
 hdr=dict(np.load(R541/'Temp/clothHoodDye.npz'))
 hbase=dict(np.load(R541/'Temp/clothHoodSrc_0943.npz'))
 hcount=int(hdr['basecount'])
 hm=o['0943'].data;mat=hm.materials[-1]
 assert len(hm.loops)==hcount+30 and len(hm.polygons)==126
 assert mat['KS541_atlas']=='H0943' and mat['pitch_mm']==o['0937'].data.materials[0]['pitch_mm']
 assert mat.node_tree.animation_data.drivers[0].driver.is_valid
 assert mat.node_tree.nodes['KS541_HoodDye'].outputs['Color'].is_linked
 assert mat.node_tree.nodes['织纹切线法线'].uv_map=='KS_Textile541'
 assert 'V523_Roll'in hm.attributes
 assert all(n.image.packed_file for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
 assert np.isclose(mat.node_tree.nodes['物理密度 · 64 根纱线'].inputs['Scale'].default_value, float(arch['res'])/(float(arch['ppm'])*64*mat['pitch_mm']))
 assert all(u.use_smooth and u.material_index==1 for u in hm.polygons[-10:]) and not any(u.material_index for u in hm.polygons[:-10])
 for ky,field in [('衔接带','art'),('KS_Bake16','bake')]:
  val=np.array([u.uv[:]for u in hm.uv_layers[ky].data]);assert np.array_equal(val[:hcount],hbase[ky]) and np.array_equal(val[hcount:],hdr[field])
 mask=np.array([a.color[:]for a in hm.attributes['KS541_HoodDye'].data])
 assert np.array_equal(mask[hcount:],hdr['color']) and not mask[:hcount].any()
 def evalxyz(ob,dg):
  ev=ob.evaluated_get(dg)
  v=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',v.ravel())
  return (v.astype('d')@np.asarray(ev.matrix_world)[:3,:3].T+np.asarray(ev.matrix_world.translation))*1000
 def hoodcheck(j,dg):
  me=o['0943'].evaluated_get(dg).data;me.calc_loop_triangles()
  face=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',face.ravel())
  extra=face[face.min(1)>=hcount]
  assert len(extra)==10 and np.array_equal(extra-hcount,hdr['faces'])
  cs=np.empty((len(me.loops),2),'f');me.uv_layers['KS_Textile541'].data.foreach_get('uv',cs.ravel())
  assert np.array_equal(cs,arch['uv'])
  data=cs[face].astype('d')
  size=.5*np.linalg.det(data[:,1:]-data[:,0:1])
  assert size.min()>5.e-12
  t=cs[extra].astype('d')*(float(arch['res'])/float(arch['ppm']))
  vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi)
  assert np.array_equal(vi[hcount:],hdr['li'])
  p=evalxyz(o['0943'],dg)
  v=p[vi[extra]];dp=np.linalg.norm(v-np.roll(v,1,1),axis=2)
  du=np.linalg.norm(t-np.roll(t,1,1),axis=2)
  ratio=du/np.maximum(dp,1e-10)
  n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);nn=np.linalg.norm(n,axis=1)
  assert nn.min()>1.e-9
  n/=nn[:,None]
  normals=np.array([me.corner_normals[int(q)].vector[:]for q in extra.ravel()]).reshape(10,3,3)
  dot=(normals*n[:,None,:]).sum(2)
  assert np.isfinite(dot).all()
  dist=[]
  for k in ('0937','0940'):
   match=hdr['source']==int(k);c=evalxyz(o[k],dg)
   dist.extend(np.linalg.norm(c[hdr['reference'][match]]-p[hdr['li'][match]],axis=1))
  return dict(frame=j,decimated_uv_or_negative=int((size<=5.e-12).sum()),min_uv_area=size.min(),max_seam_mm=max(dist),min_normal_alignment=dot.min(),min_area_mm2=nn.min()/2,minimum=ratio.min(),maximum=ratio.max(),out_of_range_edges=int(np.count_nonzero((ratio<.5)|(ratio>2))))

for j in [171,37,130,101,160]:
 sc.frame_set(j);dg=bpy.context.evaluated_depsgraph_get()
 print(hoodcheck(j,dg),flush=True)

