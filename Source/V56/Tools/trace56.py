from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
import collections
d=collections.Counter();examples={}
for thing in list(bpy.data.node_groups)+list(bpy.data.objects)+list(bpy.data.shape_keys):
 if not thing.animation_data:continue
 for f in thing.animation_data.drivers:
  for v in f.driver.variables:
   for t in v.targets:
    if not t.id or t.id.name.startswith('Q1'):continue
    prop=t.transform_type if v.type=='TRANSFORMS' else t.data_path[:30]
    k=(v.type,t.id.name,t.transform_space,prop);d[k]+=1;examples[k]=(thing.name,f.data_path[:80],t.bone_target)
for k,n in d.most_common(25):print(k,n,examples[k])
for key in ('0943','0939'):
 a=get(key)
 for i in range(len(a.modifiers)-1,-1,-1):
  carrier.delta_rotation_euler[2]=0;sample(870)
  p=surface(key)[0]
  carrier.delta_rotation_euler[2]=radians(105);sample(870)
  q=surface(key)[0]
  print('mod',key,i,a.modifiers[i].name,round(np.linalg.norm(q-p,axis=1).max()*1000,3),flush=True)
  a.modifiers[i].show_viewport=False
