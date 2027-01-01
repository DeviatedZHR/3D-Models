from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
g=next(o for o in s.objects if o.name.startswith('13 · Studio'))
print('lamp',g.name,{k:g[k] for k in g.keys()if 'Key' in k},'tracks',g.animation_data)
for l in s.objects:
 if l.type=='LIGHT' and not l.hide_render:print(l.name,tuple(round(v,3) for v in l.matrix_world.col[2].xyz),l.data.energy)
for n in obj('0010').data.materials[0].node_tree.nodes:
 if n.type=='TEX_COORD':
  print('XYZ',n.name, n.label,[(h.name,len(h.links))for h in n.outputs if h.is_linked], n.object.name if n.object else '', n.object.parent if n.object else '')
print('parent',carrier,[(o.name,o.parent.name if o.parent else '-') for o in s.objects if o.type=='LIGHT' and not o.hide_render])
for q in (354,4350,4432,4580,4732):
 s.frame_set(q);update()
 for ob in (bpy.data.objects['发丝光带 · 坐标.002'],bpy.data.objects['Game_0538.001']):
  print(ob.name,ob.type,ob.hide_render,ob.parent,[(k.name,k.type,k.mute)for k in ob.constraints],ob.animation_data,tuple(round(a,4) for a in ob.matrix_world.translation),tuple(round(a,4)for a in ob.matrix_world.to_euler()),tuple(round(a,4)for a in ob.scale))
 print(q,[(u.label,[round(v.default_value,3)for v in u.inputs])for n in bpy.data.node_groups if n.name.startswith('55 · 头部光向')for u in n.nodes if u.label=='主光 × 头部逆旋转'])
