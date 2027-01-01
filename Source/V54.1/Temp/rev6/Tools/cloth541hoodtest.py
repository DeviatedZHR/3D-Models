from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
T=ROOT541/'Temp'
if 'prepared' not in sys.argv:
 import hood541
 hood541.apply(s,o);C.view_layer.update()
s.frame_set(171)
import cloth541hood;cloth541hood.apply(s,o);C.view_layer.update()
print('UV',o['0943'].data.uv_layers.keys(),o['0943'].data.uv_layers.active.name,'nodes',[(a.name,a.type) for a in o['0943'].data.materials[-1].node_tree.nodes if a.type in ['ATTRIBUTE','TEX_IMAGE']])
print('driver',[(d.driver.is_valid,d.driver.expression)for d in o['0943'].data.materials[-1].node_tree.animation_data.drivers])
dg=C.evaluated_depsgraph_get()
for k in ['0937','0940','0943']:
 ev=o[k].evaluated_get(dg)
 m=ev.data;m.calc_loop_triangles()
 old=np.load(T/f'clothHoodSrc_{k}.npz')
 count=len(old['li'])
 print(k,len(m.vertices),len(m.loops),len(m.loop_triangles),count,m.uv_layers.keys(),flush=True)
 p=np.array([(ev.matrix_world@v.co)[:]for v in m.vertices])*1000
 li=np.array([a.vertex_index for a in m.loops])
 f=np.array([t.loops[:]for t in m.loop_triangles])
 polys=np.array([t.polygon_index for t in m.loop_triangles])
 uv=np.array([a.uv[:]for a in m.uv_layers['KS_Bake16'].data])
 uv0=np.array([a.uv[:]for a in m.uv_layers.active.data])
 assert np.array_equal(uv[:count],old['KS_Bake16'])
 assert np.array_equal(li[:count],old['li'])
 assert np.array_equal(uv0[:count],old['衔接带' if k=='0943' else 'PMX_UV'])
 if k=='0937':
  a=m.attributes['V523_Roll'];print(a.domain,a.data_type)
  vals=np.array([t.vector[:] for t in a.data]);print(vals.min(0),vals.max(0),vals[[559,447,441,437,450]] if a.domain=='POINT' else vals[np.isin(li,[559,447,441,437,450])])
 if k=='0943':
  print([(a.name,getattr(a,'attribute_name',''),getattr(a,'uv_map',''),[(l.from_socket.name,l.to_node.name) for u in a.outputs for l in u.links]) for a in m.materials[-1].node_tree.nodes if a.type in ['ATTRIBUTE','UVMAP','NORMAL_MAP','TEX_IMAGE']])
  print('origin',m.has_custom_normals,m.attributes.keys())
  print('normals',np.array([m.corner_normals[xx].vector[:] for xx in f[-10:].ravel()]).round(3))
 np.savez(T/f'cloth_HT{k}.npz',p=p,li=li,idx=f,polys=polys,uv=uv,uv0=uv0)
