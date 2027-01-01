from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
print('tree',s.compositing_node_group,'viewlayers',[(v.name,v.use) for v in s.view_layers])
tree=bpy.data.node_groups.new('test','CompositorNodeTree')
s.compositing_node_group=tree
s.view_layers[0].use_pass_z=True
s.view_layers[0].aovs.add().name='Silver'
for tp in ('CompositorNodeRLayers','CompositorNodeDilateErode','CompositorNodeBlur','CompositorNodeMath','ShaderNodeMath','CompositorNodeMixRGB','ShaderNodeMix','CompositorNodeGlare'):
 try:
  n=tree.nodes.new(tp)
  if tp.endswith('RLayers'):n.scene=s;n.layer=s.view_layers[0].name
  print(tp,'inputs',[(i.name,i.type,i.enabled,str(getattr(i,'default_value',''))[:20]) for i in n.inputs], 'outputs',[(o.name,o.enabled)for o in n.outputs],[p.identifier for p in n.bl_rna.properties if p.identifier not in bpy.types.Node.bl_rna.properties.keys()])
 except Exception as ex:print('fail',ex)
print('SHADOWS',s.view_settings.view_transform,s.view_settings.look,s.render.film_transparent)
print([t.name for t in obj('0538').data.materials])
print([t.name for t in obj('F1.SideLocks').data.materials])
print('rim',[(g.name,[(n.label,n.name)for n in g.nodes if n.type=='GROUP_OUTPUT']) for g in bpy.data.node_groups if '55 · 银白' in g.name])
print(s.render.resolution_x,s.render.resolution_y)
