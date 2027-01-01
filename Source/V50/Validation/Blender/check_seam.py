"""Blender 5.3 read-only check of the frozen V49 runtime. Run with --python-exit-code 1 -P Validation/Blender/check_seam.py."""

import sys,numpy as np,bpy,json
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Blender'))
import compose as c
s,_,_=c.compose('game',clip='legacy')
def pos(k,live=True):
 o=s.objects['Game_%04d'%k]
 if live:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 p=np.empty(3*len(o.data.vertices),np.float32)
 o.data.vertices.foreach_get('co',p)
 x=np.asarray(o.matrix_world)
 return (p.reshape(-1,3)@x[:3,:3].T+x[:3,-1])*1000
st=[pos(k,False) for k in (938,943,946,947)]
print('vertical gap',st[3][:,2].min()-st[2][:,2].max(),st[3][:,2].min(),st[2][:,2].max())
from mathutils.kdtree import KDTree
tree=KDTree(len(st[0]))
for i,p in enumerate(st[0]):tree.insert(p,i)
tree.balance()
pairs=np.array([(tree.find(p)[1],j)for j,p in enumerate(st[1]) if tree.find(p)[2]<.1])
print('pairs',pairs.shape)

assert pairs.shape==(33,2)
mod,=[m for m in s.objects['Game_0938'].modifiers if m.name.startswith('48 · 02')]
data=dict(source='V49 split game, historical replay, millimetres',objects=['Game_0938','Game_0943'],
          condition='nearest rest point under 0.1 mm, indexed from 0943 to 0938, same pairs for every sample',
          pairs_938_943=pairs.tolist(),gap_947_min_z_minus_946_max_z=float(st[3][:,2].min()-st[2][:,2].max()),
          values=['min','median','max'],measure='Euclidean separation of paired vertices, not the visible gap width')
state=mod.show_viewport
try:
 for active,key in [(True,'v48_overlay'),(False,'without_left_sleeve_overlay')]:
  mod.show_viewport=active
  data[key]={}
  for frame in range(719,785):
   s.frame_set(frame)
   bpy.context.view_layer.update()
   delta=np.linalg.norm(pos(938)[pairs[:,0]]-pos(943)[pairs[:,1]],axis=1)
   data[key][frame]=np.percentile(delta,[0,50,100]).tolist()
finally:
 mod.show_viewport=state
print('F749 mm',data['v48_overlay'][749],data['without_left_sleeve_overlay'][749])
out=Path(__file__).with_name('seam-baseline.json')
if out.exists():
 old=json.loads(out.read_bytes())
 assert np.isclose(old['gap_947_min_z_minus_946_max_z'],data['gap_947_min_z_minus_946_max_z'],atol=0.001,rtol=0)
 assert old['pairs_938_943']==data['pairs_938_943']
 for k in ['v48_overlay','without_left_sleeve_overlay']:
  assert all(np.allclose(old[k][str(f)],r,atol=0.001,rtol=0)for f,r in data[k].items())
 print('Checked 66 frames with and without the 0938 overlay.')
else:
 with out.open('x',encoding='utf8') as fp:json.dump(data,fp,indent=1)
