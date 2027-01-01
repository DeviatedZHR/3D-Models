from pathlib import Path
exec((Path(__file__).with_name('seamCapture.py')).read_text('utf8').split('args=sys.argv')[0])
for k in keys[4:5]:
 print(k)
 for m in obj[k].modifiers:
  if m.type!='NODES':continue
  dep=[n.inputs['Object'].default_value.name for n in m.node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo' and n.inputs['Object'].default_value]
  if dep:print(m.name,dep)

