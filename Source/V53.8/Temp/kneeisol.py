import sys, numpy as np,bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True;sys.path[:0]=[str(R/'Tools'),str(R.parent/'V53.7'/'Tools')]
from case537 import *
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(next((R.parent/'V53.7/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='K2');activate(sc,0);oo=ids(sc)
src=next((a for a in sc.objects if a.type=='ARMATURE' and len(a.data.bones)>700),None)
skin=oo['0972'];arm=next(m.object for m in skin.modifiers if m.type=='ARMATURE')
import knee538
print("APPLY",knee538.apply(sc,oo,src))
copy=skin.copy();sc.collection.objects.link(copy)
for m in list(copy.modifiers):
 if m.type=='MASK':copy.modifiers.remove(m)
w=np.load(R.parent/'V53.7/Temp/K2.npy',mmap_mode='r')[:,94683:106686]
b=np.load(R.parent/'V53.7/Temp/K2_bones.npz')

from mathutils import Quaternion
for c in skin.animation_data.drivers:
 print('driver',c.driver.is_valid,c.driver.is_simple_expression)
# Deliberately perturb the source D knee independently in this temporary in-memory copy.
activate(sc,160)
def get():C.view_layer.update();return coords(copy,C.evaluated_depsgraph_get())
start=get()
direct=next(m for m in copy.modifiers if m.name.endswith('ひざD'))
direct.show_viewport=False
BASE=get();print('actual delta',np.linalg.norm(start[2314]-BASE[2314]),np.linalg.norm(start-BASE,axis=1).max())
direct.show_viewport=True
q=src.pose.bones['左ひざD'];base=q.rotation_quaternion.copy()
for c in q.constraints:c.mute=True
u=get();print('delta ctrl',np.linalg.norm(u[2314]-start[2314]))
mod=next(m for m in copy.modifiers if m.name.endswith('ひざD'))
mod.show_viewport=False
raw=get()
print('without PMX',np.linalg.norm(raw[2314]-u[2314]))
mod.show_viewport=True
for c in q.constraints:c.mute=False
v=get();print('restore',np.linalg.norm(v-start,axis=1).max())

