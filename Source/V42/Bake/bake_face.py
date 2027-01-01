"""V42 neutral face bake. Run in a disposable, standalone Blender process only.
blender -b --factory-startup --offline-mode --disable-autoexec -t 5 --python-exit-code 1 -P V42/Bake/bake_face.py -- V42/基石少女-V42-游戏运行版.blend
Baking uses ONLY the evaluated skin surface in an isolated, unsaved session.
"""
import bpy,bmesh,sys,hashlib,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
D=P.parent/'Site/assets'
D.mkdir(parents=True,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
source=Path(args[0]).resolve() if args else P.parent/'基石少女-V42-游戏运行版.blend'
assert bpy.app.background and source.is_file(),source
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1)
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.device='CPU';s.cycles.use_denoising=False;s.cycles.seed=42;s.cycles.use_animated_seed=False
s.render.threads_mode='FIXED';s.render.threads=5;s.render.dither_intensity=0
s.render.bake.use_selected_to_active=False;s.render.bake.target='IMAGE_TEXTURES'
s.display_settings.display_device='sRGB';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
bpy.ops.object.select_all(action='DESELECT')
o=s.objects['Game_0010'];j=s.objects['Game_0012']
entry=dict(source=source.name,sha256=sha(source),blender=bpy.app.version_string,scene=s.name,frame=s.frame_current)
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
u=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
entry.update(active_keys={k.name:k.value for k in o.data.shape_keys.key_blocks if k.value},source_points=len(u.vertices),source_faces=len(u.polygons))
m=u.materials[0].copy()
entry['base_material']=u.materials[0].name
default_image=m.node_tree.nodes.get('V42_FaceNeutral')
if default_image is not None and default_image.image:
 pack=default_image.image
 entry['export_node']={'name':pack.name,'space':pack.colorspace_settings.name,'packed':bool(pack.packed_file),'linked':any(t.is_linked for t in default_image.outputs)}
 if pack.packed_file:entry['export_node']['sha256']=hashlib.sha256(pack.packed_file.data).hexdigest()
print('INPUT',entry.get('export_node'),flush=True)
assert '肌肤' in entry['base_material']
assert '颏缘' in ' '.join(a.name for a in j.data.materials if a)
print('SOURCE',entry['base_material'],entry['active_keys'],flush=True)
# Retain the temporary reference's -X ear authoring convention. Reject topology drift.
bm=bmesh.new();bm.from_mesh(u);uv=bm.loops.layers.uv.active
assert uv is not None
def ear(f):return all(l[uv].uv.x<.22 and l[uv].uv.y<.23 for l in f.loops)
skin=[f for f in bm.faces if f.material_index==0]
E=[f for f in skin if ear(f)];drop=[f for f in E if f.calc_center_median().x>0]
assert len(skin)==12682 and len(E)==1952 and len(drop)==976,(len(skin),len(E),len(drop))
entry.update(skin_faces=len(skin),ear_faces=len(E),rejected_plusX=len(drop),ear_policy='keep -X only')
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=0]+drop,context='FACES')
for f in bm.faces:f.material_index=0
bm.to_mesh(u);bm.free();u.materials.clear();u.materials.append(m);u.update()
q=bpy.data.objects.new('V42_SKIN_ONLY',u);s.collection.objects.link(q);q.matrix_world=o.matrix_world.copy()
# Never save these visibility changes. The jaw, teeth, eyelashes and the duplicate source remain in the source file.
for ob in s.objects:
 if ob!=q and ob.type in {'MESH','CURVE','FONT','VOLUME','SURFACE','META','POINTCLOUD','LIGHT','CURVES','GREASEPENCIL'}:ob.hide_render=True
bpy.context.view_layer.objects.active=q;q.select_set(True)
entry['active_meshes']=[ob.name for ob in s.objects if ob.type=='MESH' and not ob.hide_render]
assert entry['active_meshes']==[q.name] and o.hide_render and j.hide_render
tr=m.node_tree
# Preserve the region-based paint chain up to the lip transition, before the head-relative light group.
out=next(z for z in tr.nodes if z.type=='OUTPUT_MATERIAL' and z.is_active_output)
emit=tr.nodes.new('ShaderNodeEmission')
origin=next(z for z in tr.nodes if '唇峰肤色过渡' in z.label)
tr.links.new(origin.outputs[0],emit.inputs['Color']);tr.links.new(emit.outputs[0],out.inputs['Surface'])
# Bypass ambient contact, N.V, N.L, environment tint, and directional cheek highlight.
def mx(n):return tr.nodes['Mix (Legacy).%03d'%n]
bypass=[11,12,2,21,23,25]
entry['removed']=[]
for idx in bypass:
 n=mx(idx);src=n.inputs[1].links[0].from_socket
 for link in list(n.outputs[0].links):tr.links.new(src,link.to_socket)
 entry['removed'].append([n.name,n.label])
def trace(n,tree,seen):
 key=(tree.name_full,n.name)
 if key in seen:return
 seen[key]=n
 if n.type=='GROUP':
  for p in n.node_tree.nodes:
   if p.type=='GROUP_OUTPUT' and p.is_active_output:trace(p,n.node_tree,seen)
 for a in n.inputs:
  for l in a.links:trace(l.from_node,tree,seen)
seen={};trace(out,tr,seen)
bad=[(n.name,n.type)for n in seen.values()if n.type in {'LAYER_WEIGHT','NEW_GEOMETRY','AMBIENT_OCCLUSION','CAMERA','BSDF_DIFFUSE','LIGHT_PATH','BEVEL','FRESNEL'}]
entry['active_nodes']=len(seen)
entry['coords']={n.name:n.object.name if n.object else 'self' for n in seen.values()if n.type=='TEX_COORD'}
entry['images']=[[n.image.name,n.image.colorspace_settings.name]for n in seen.values()if n.type=='TEX_IMAGE' and n.image]
entry['cast_or_camera_nodes']=bad;print('TRACE',bad,entry['coords'],flush=True)
assert not bad,bad
if '--challenged' in args:
 from mathutils import Euler
 if s.camera:
  s.camera.location=(0.85,0.36,1.91);s.camera.rotation_euler=Euler((1.2,0.41,-1.82))
 for ob in s.objects:
  if ob.type=='LIGHT':
   ob.data.energy*=8;ob.rotation_euler.rotate_axis('Y',1.57)
 if s.world:s.world.color=(1.,0.,.2)
 entry['challenge']='Camera and light transforms, world color changed in the isolated session'
im=bpy.data.images.new('V42_FaceNeutral_Bake',1024,1024,alpha=False,float_buffer=False);im.colorspace_settings.name='sRGB'
nd=tr.nodes.new('ShaderNodeTexImage');nd.image=im
for a in tr.nodes:a.select=a==nd
tr.nodes.active=nd
assert bpy.ops.object.bake(type='EMIT',margin=12,margin_type='EXTEND',use_clear=True,use_selected_to_active=False)=={'FINISHED'}
name=args[1] if len(args)>1 else "FaceNeutral"
folder=P if len(args)>1 else D
dest=folder/(name+'.png');im.filepath_raw=str(dest);im.file_format='PNG';im.save()
entry.update(target_faces=len(u.polygons),target_vertices=len(u.vertices),image=dest.name,sha256_output=sha(dest))
(P/(name+'.json')).write_text(json.dumps(entry,ensure_ascii=False,indent=1),encoding='utf8')
print('SAVED',dest,entry['sha256_output'],flush=True)

