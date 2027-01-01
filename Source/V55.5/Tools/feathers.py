from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/actions.py').read_text('utf8'))
for b in ks.pose.bones:
 if 'Wing' in b.name:print(b.name,b.parent.name,b.head[:],b.rotation_mode,b.rotation_quaternion[:],[c.type for c in b.constraints])
print(ks.animation_data.action,ks.animation_data.action.frame_range[:])
for code in ['0610','0611','0613','0614','0845']:
 o=obj(code)
 print(code,o.name,[md.name for md in o.modifiers],[v.name for v in o.vertex_groups][:10])
 v=np.array([v.co for v in evaluate(o).data.vertices])
 print(v.min(0).round(3),v.max(0).round(3))
print([o.name for o in s.objects if o.type=='MESH' and o.name.startswith(('K2 / 06','K2 / 07','K2 / 08'))])
