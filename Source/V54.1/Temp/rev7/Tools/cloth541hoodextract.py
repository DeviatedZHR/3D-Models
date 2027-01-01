from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
T=ROOT541/'Temp'
if 'prepared' not in sys.argv:
 import hood541
 hood541.apply(s,o);C.view_layer.update()
s.frame_set(171);dg=C.evaluated_depsgraph_get()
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
 np.savez(T/f'cloth_H{k}.npz',p=p,li=li,idx=f,polys=polys,uv=uv,uv0=uv0)

