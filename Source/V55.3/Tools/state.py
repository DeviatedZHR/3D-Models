from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
exec((base/'Tools/helper.py').read_text('utf8'))
for k in ('0010','0422','0423','0012'):
 q=obj(k).data.shape_keys
 a=q.animation_data
 print(k,a.action if a else None,[fc.data_path for fc in a.drivers] if a else [],[t.name for t in a.nla_tracks] if a else [])
for k in ('0010','0422','0423'):
 print(k,[(x.name,x.value) for x in obj(k).data.shape_keys.key_blocks if not x.name.startswith('Fit')])
for t in [tree('0010',10),iris,cheek]:
 for n in t.nodes:
  if t in (iris,cheek) and (not n.label or n.type!='VALUE'):continue
  print(n.name,n.label,n.type,n.location[:],[(a.links[0].from_node.label or a.links[0].from_node.name) if a.is_linked else a.default_value if a.type=='VALUE' else None for a in n.inputs if a.enabled])
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 if any(m is not None and m.name.startswith('55 · 星芒') for m in o.data.materials) or o.name.startswith(('K2 / 0009','K2 / 0972')): print(o.name,[m.name for m in o.data.materials][:10])
print('proj',s.render.engine,s.render.use_compositing,s.frame_current,s.frame_start,s.frame_end)
face(.5,.16,.08)
for k in ('0010','0422'):
 print(k,[(x.name,x.value) for x in obj(k).data.shape_keys.key_blocks if x.value>0.0001])
s.frame_set(171);update()
print('re-eval',[(x.name,x.value) for x in obj('0010').data.shape_keys.key_blocks if x.value>0.0001])
