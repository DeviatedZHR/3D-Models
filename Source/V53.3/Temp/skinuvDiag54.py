import bpy,numpy as np,sys,os
from pathlib import Path
sys.path.insert(0,str(Path('Tools').resolve()))
sys.dont_write_bytecode=True
bpy.ops.wm.open_mainfile(filepath=str(Path('Temp/all5.blend').resolve()))
sc=next(x for x in bpy.data.scenes if x.get('trial')=='S1')
bpy.context.window.scene=sc;sc.frame_set(0)
o=next(x for x in sc.objects if x.name.endswith(' / 0972'))
bpy.context.view_layer.objects.active=o
o.select_set(True)

print(sc,sc.render.engine,sc.frame_current,[x.name for x in bpy.data.scenes])
mats=set()
for ob in sc.objects:
 if ob.type!='MESH':continue
 m=ob.data
 print(ob.name, len(m.vertices),len(m.polygons),ob.scale[:], ob.hide_get(), [x.name for x in m.uv_layers],sum(e.use_seam for e in m.edges),[mat.name for mat in m.materials if mat])
 if any(x in ob.name for x in ['Dress','0973','0937','0938','0939','0940']):mats.update(m.materials)
for mat in mats:
 print(mat.name,'NODES')
 for n in mat.node_tree.nodes:
  print(n.name,n.type, n.location[:],n.image.name if n.type=='TEX_IMAGE' and n.image else '')
  if n.type=='BSDF_PRINCIPLED':
   for i in n.inputs:
    if not i.enabled:continue
    v=getattr(i,'default_value',None)
    print(i.name,v[:] if hasattr(v,'__len__') else v,i.is_linked)
 for l in mat.node_tree.links:print(l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
print('img not packed',[(e.name,e.filepath) for e in bpy.data.images if e.source=='FILE' and not e.packed_file])
