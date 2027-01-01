from pathlib import Path
import json,sys,bpy,numpy as np,time
p=Path(__file__).resolve().parent
f=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24
print('importers',dir(bpy.ops.import_scene),dir(bpy.ops.wm)[0:4],flush=True)
def load(f):
 file=str(p/'unity'/(f+'.fbx'))
 if 'fbx' in dir(bpy.ops.import_scene):
  bpy.ops.import_scene.fbx(filepath=file,use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
 else:bpy.ops.wm.fbx_import(filepath=file,use_anim=True)
load(f)
print('rigs',[(o.name,len(o.data.bones),o.scale[:],o.animation_data.action.frame_range[:]if o.animation_data and o.animation_data.action else '-')for o in s.objects if o.type=='ARMATURE'])
print('counts',len(s.objects),len(bpy.data.actions),s.render.fps,len(bpy.data.images))
print('images',[(j.name,j.filepath,j.size[:])for j in bpy.data.images][:6]);print('meshes',[(o.name,len(o.data.vertices),o.matrix_world[0][:],len(o.data.shape_keys.key_blocks)if o.data.shape_keys else 0)for o in s.objects if o.type=='MESH'][:5])
for o in [s.objects.get('Game_0010'),s.objects.get('Game_0946')]:
 if o:
  sk=o.data.shape_keys;print(o.name,'V',len(o.data.vertices),[m.name for m in o.data.materials][:7])
  if sk:print('keys',[(k.name,k.slider_min,k.slider_max)for k in sk.key_blocks][:4],'anim',sk.animation_data.action.frame_range[:]if sk.animation_data and sk.animation_data.action else None)
  for t in [1,49,50,51,215,300,576,750]:
   s.frame_set(t);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
   print(t,np.round((e.matrix_world@e.data.vertices[51].co)[:],5),np.round([k.value for k in sk.key_blocks][:10],3)if sk else '')
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/(f+'Raw.blend')),compress=True,relative_remap=False)
bpy.ops.file.report_missing_files()
