import sys, numpy as np,bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True;sys.path[:0]=[str(R/'Tools'),str(R.parent/'V53.7'/'Tools')]
from case537 import *
bpy.ops.wm.open_mainfile(filepath=str(next((R.parent/'V53.7/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='K2');activate(sc,0);oo=ids(sc)
src=next((a for a in sc.objects if a.type=='ARMATURE' and len(a.data.bones)>700),None)
skin=oo['0972'];arm=next(m.object for m in skin.modifiers if m.type=='ARMATURE')
print('Skin matrix',skin.matrix_world)
for k0,o in oo.items():
 if k0 in ['0972','0959','0960','0961','0963','0958','0954','0000']:print(k0,o.name,[(m.name,m.type,getattr(m,'use_deform_preserve_volume','-')) for m in o.modifiers],len(o.data.vertices))
print('SK',[n.name for n in skin.data.shape_keys.key_blocks]if skin.data.shape_keys else None)
for v in skin.data.vertices:
 z=v.co.z*1000
 if 490<=z<=655 and v.co.x>0 and v.co.y<-.028 and abs(.0763-v.co.x)<.014:
  print(v.index,np.round(np.array(v.co)*1000,2),[(skin.vertex_groups[g.group].name,round(g.weight,3))for g in v.groups if g.weight>.0])
for j,o in oo.items():
 if o.type=='MESH' and len(o.data.vertices):
  u=coords(o,C.evaluated_depsgraph_get())
  if len(u) and u[:,2].min()<=616 and u[:,2].max()>=420:print(j,o.name,'Z',u[:,2].min(),u[:,2].max())

