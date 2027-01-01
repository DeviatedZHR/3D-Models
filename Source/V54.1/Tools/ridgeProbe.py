from pathlib import Path
import bpy,sys,os,collections
path=Path(sys.argv[-1]);bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
B=bpy.data
for s in B.scenes:
 print('SCENE:',s.name,s.get('trial'),s.camera,s.render.engine,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.frame_current,[(l.name,l.use) for l in s.view_layers])
 print('objs',[(o.name,o.type,o.hide_render) for o in s.objects if o.type in ('ARMATURE','MESH')][:69])
 print('props',[(o.name,list(o.keys())[:14]) for o in s.objects if '0937' in o.name or 'Dress'in o.name])
 print('camera',s.camera.data.type,s.camera.data.ortho_scale,s.camera.location[:],s.camera.rotation_euler[:])
 print('render',s.render.use_compositing,s.render.use_sequencer,s.render.use_motion_blur,s.render.use_border,s.use_nodes)
print('PATHS',len(bpy.utils.blend_paths(absolute=False,packed=True,local=True)),len(bpy.utils.blend_paths(absolute=True,packed=False,local=True)), bpy.utils.blend_paths(absolute=False,packed=False,local=True)[:15])
for prop in B.bl_rna.properties:
 if prop.type!='COLLECTION':continue
 seq=list(getattr(B,prop.identifier))
 if not seq or not isinstance(seq[0],bpy.types.ID):continue
 print(prop.identifier,'num',len(seq),'weak',sum(v.library_weak_reference is not None for v in seq),'linked',sum(v.library is not None for v in seq),'missing',sum(v.is_missing for v in seq),'drivers',sum(len(v.animation_data.drivers)for v in seq if getattr(v,'animation_data',None)))
 for a in seq:
  if a.library_weak_reference:print('weak',a.name,a.library_weak_reference.filepath,a.library_weak_reference.id_name);break
  if getattr(a,'filepath',None):print('file',a.name,str(a.filepath));break
print(collections.Counter((a.type,a.source,a.packed_file is not None)for a in B.images))
print('colors',[(a.name,a.size[:],len(a.packed_files),a.filepath,a.source,a.type,a.has_data) for a in B.images][:10])
print('output nodes',[(s.name,n.name) for s in B.scenes if s.compositing_node_group for n in s.compositing_node_group.nodes if n.type=='OUTPUT_FILE'])

