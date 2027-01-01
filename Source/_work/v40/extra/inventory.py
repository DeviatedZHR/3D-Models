import bpy,sys,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(next(p.parents[2].glob('*V39.6*blend'))),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
def info(o):
 a=o.animation_data if o else None
 if not a or not a.action:return
 keys=[c for l in a.action.layers for b in l.strips for h in b.channelbags for c in h.fcurves]
 print(o.name,a.action.name,len(keys),keys[0].data_path,keys[-1].data_path,len(a.drivers))
for o in s.objects:
 info(o)
 if o.type=='MESH':
  info(o.data.shape_keys)
  if o.name.startswith("31 · 钴蓝"):print("KEYS",[(k.name,round(k.value,3))for k in o.data.shape_keys.key_blocks if abs(k.value)>.0001]);print("D",[(x.data_path,x.driver.expression)for x in o.data.shape_keys.animation_data.drivers][:13])
for h in 'LR':
 b=s.objects['RIG_FEMEND'].pose.bones['IK-Foot.'+h];print(h,b.matrix,b.matrix_basis)

