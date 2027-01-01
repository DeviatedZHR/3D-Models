from pathlib import Path
exec(Path(__file__).with_name('ahProbe.py').read_text('utf8').split('if \'install\' in args:')[0])
for k in keys[:4]:
 for m in obj[k].modifiers:
  print(k,m.type,m.name,m.show_viewport,m.show_render)
 print(k,[(q.name,q.data_type)for q in obj[k].data.attributes if q.data_type=='FLOAT_VECTOR'])
for m in obj['0943'].modifiers:
 if m.type=='NODES':
  print(m.name,len(m.node_group.nodes),[(j.name,j.label) for j in m.node_group.nodes if j.bl_idname=='GeometryNodeSetPosition'])
s.frame_set(36)
for o in [obj['0943'],obj['0940'],obj['0938']]:
 for m in o.modifiers:
  if not m.show_viewport:continue
  if o==obj['0943']or m.name.startswith(('P1 · 袖','R1 · 受力')):
   m.show_viewport=False;bpy.context.view_layer.update()
   v,w=[obj[k].evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices for k in ['0940','0943']]
   print(o.name,m.name,'pin',(np.array(w[20].co)-np.array(v[3].co)).round(4),'xyz',np.array(v[3].co).round(4))
   m.show_viewport=True;bpy.context.view_layer.update()
