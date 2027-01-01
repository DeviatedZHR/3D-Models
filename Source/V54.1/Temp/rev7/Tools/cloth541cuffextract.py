"""Pose and loop extraction for the inside of the folded cuff. Operate on a throwaway copy only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
import cuff541
s,o=load541('B1',out)
T=ROOT541/'Temp'
if 'prepared' not in sys.argv:
 cuff541.apply(s,o);C.view_layer.update();s.frame_set(171);C.view_layer.update()
dg=C.evaluated_depsgraph_get()
poses={'0941':[],'0942':[]}
for frame in [37,3,130,165,171]:
 s.frame_set(frame);dg=C.evaluated_depsgraph_get()
 for k in poses:
  ev=o[k].evaluated_get(dg);poses[k].append(np.array([(ev.matrix_world@v.co)[:]for v in ev.data.vertices])*1000)
for k in ['0941','0942']:
 ev=o[k].evaluated_get(dg)
 m=ev.data;m.calc_loop_triangles()
 old=np.load(T/f'cloth_{k}.npz')
 count=len(old['li'])
 print(k,len(m.vertices),len(m.loops),len(m.loop_triangles),count,m.uv_layers.keys(),m.attributes.keys(),flush=True)
 assert len(m.loops)>count
 p=np.array([(ev.matrix_world@v.co)[:]for v in m.vertices])*1000
 li=np.array([a.vertex_index for a in m.loops])
 f=np.array([t.loops[:]for t in m.loop_triangles])
 keep=f.min(1)>=count
 assert sum(~keep)==len(old['idx'])
 polys=np.array([t.polygon_index for t in m.loop_triangles])[keep]
 uv=np.array([a.uv[:]for a in m.uv_layers['KS_Bake16'].data])
 uv0=np.array([a.uv[:]for a in m.uv_layers['PMX_UV'].data])
 assert np.array_equal(uv[:count],old['uv']) and np.array_equal(uv0[:count],old['uv0'])
 assert np.array_equal(li[:count],old['li'])
 assert np.array_equal(np.array([a.uv[:]for a in m.uv_layers['KS_Textile541'].data[:count]]),np.load(T/f'clothUV_{k}.npz')['uv'])
 arm=o['0938' if k=='0941' else '0939'].evaluated_get(dg)
 arm_pos=np.array([(arm.matrix_world@v.co)[:]for v in arm.data.vertices])*1000
 np.savez(T/f'cloth_C{k}.npz',arm_pos=arm_pos,poses=np.array(poses[k]),p=p,li=li[count:],idx=f[keep]-count,polys=polys,uv=uv[count:],uv0=uv0[count:])
