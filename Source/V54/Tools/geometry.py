from pathlib import Path
import numpy as np,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent/'V53.16/Tools'))
from b16 import *
print('R',R)
R=Path(__file__).resolve().parents[1]
s,o,_=get16('D1');activate(s,171)
dg=bpy.context.evaluated_depsgraph_get()
for key in ['Dress','0940']:
 ob=o[key];ev=ob.evaluated_get(dg);m=ev.data;src=ob.data
 print(key, 'source & evaluated loops',len(m.loops),len(src.loops))
 assert len(m.loops)==len(src.loops)
 a,b=[np.array([z.uv[:] for z in u.uv_layers['KS_Bake16'].data])for u in [m,src]]
 print(abs(a-b).max())
 assert abs(a-b).max()<1.e-7
 m.calc_loop_triangles()
 polys=np.array([q.polygon_index for q in m.loop_triangles])
 tri=np.array([q.loops[:] for q in m.loop_triangles])
 p=np.array([(ev.matrix_world@v.co)[:] for v in m.vertices])*1000
 li=np.array([q.vertex_index for q in m.loops])
 print('size',p.min(0),p.max(0),len(p))
 print('mix',src.materials[0].node_tree.nodes['Mix Shader'].inputs[0].default_value)
 np.savez(R/'Temp'/f'{key}.npz',p=p,li=li,idx=tri,uv=a,polys=polys)
