import sys,math,bpy,numpy as np,json,time
from pathlib import Path
from mathutils import Vector,Euler
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
b=v.parent/'shared/v30';ref=v.parent/'shared/v31'
def link(d):
 o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);return o
if tag=='PMX':
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
 arr=np.load(ref/'src.npz');src=json.loads((ref/'source.json').read_text('utf8'))
 mesh=bpy.data.meshes.new('source')
 mesh.from_pydata((arr['P']*.0807).tolist(),[],arr['F'][:,[0,2,1]].tolist())
 mesh.update(); o=link(mesh)
 uv=arr['UV'].copy();uv[:,1]=1-uv[:,1]
 mesh.uv_layers.new().data.foreach_set('uv',uv[arr['F'][:,[0,2,1]]].ravel().astype('f'))
 for k,m in enumerate(src['materials']):
  M=bpy.data.materials.new(m['name']);M.use_nodes=True;tr=M.node_tree
  tx=tr.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(v.parents[1]/'References/Keystone_MMD_Original/白毛少女'/m['texture']))
  em=tr.nodes.new('ShaderNodeEmission');tr.links.new(tx.outputs[0],em.inputs[0]);tr.links.new(em.outputs[0],tr.nodes.get('Material Output').inputs[0]);mesh.materials.append(M)
 mesh.polygons.foreach_set('material_index',arr['mat'].astype('i'))
else:
 path= (v.parent/'v35' if tag=='V35' else v)/('candidate.blend' if tag=='candidate' else 'master.blend' if not tag.startswith('test') else 'draft.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'));bpy.context.window.scene=s
 for sc in list(bpy.data.scenes):
  if s!=sc:bpy.data.scenes.remove(sc)
 bpy.data.orphans_purge(do_recursive=True)
 lamp=bpy.data.objects['13 · Studio'];lamp['StudioBacklight']=float('neutral' not in args);lamp.update_tag();s.frame_set(s.frame_current)
if 'flip' in args:
 d=Vector((.788,-.536,.311)).normalized()
 if 'KeyX34' in lamp:
  for k,x in zip('XYZ',d):lamp['Key'+k+'34']=float(x)
  lamp.update_tag();s.frame_set(s.frame_current)
 else:s.objects['主光 · 天光'].rotation_euler=d.to_track_quat('Z','Y').to_euler()
if tag!='PMX':print('direction',tuple(s.objects['主光 · 天光'].matrix_world.to_quaternion()@Vector((0,0,1))),flush=True)
if 'simplify' in args:
 for o in s.objects:
  if o.type in {'MESH','CURVE'} and max((o.matrix_world@Vector(x)).z for x in o.bound_box)<1.16:o.hide_render=True
if 'nocurl' in args:
 for o in s.objects:
  if o.name.startswith('银发 · 22'):o.hide_render=True
if 'noliner' in args:
 for o in s.objects:
  if o.name.startswith('银发 · 11 额角内衬'):o.hide_render=True
if 'clay' in args:
 m=bpy.data.materials.new('Soft ceramic');m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.43,.48,.55,1.);bs.inputs['Roughness'].default_value=.73
 for layer in s.view_layers:layer.material_override=m
 for o in s.objects:
  if o.type=='LIGHT' or o.name.startswith(('WGT','轮廓 · 下颌')):o.hide_render=True
 s.world=bpy.data.worlds.new('soft');s.world.color=(.4,.43,.49)
 for xyz,e,size,tint in [((-1.2,-1.54,2.54),60,1.25,(1.,.95,.86)),((1.45,.97,2.4),85,1.18,(.80,.85,1)),((.42,-1.34,.65),15,.88,(.9,.93,1))]:
  L=link(bpy.data.lights.new('Octa','AREA'));L.location=Vector(xyz);L.rotation_euler=(Vector((0,0,1.44))-L.location).to_track_quat('-Z','Y').to_euler();L.data.energy=e;L.data.size=size;L.data.color=tint
 s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1
s.render.engine='CYCLES';args.append('gpu')
exec((b/'rig/gpu.py').read_text('utf-8-sig'))
s.cycles.device=DEVICE;s.cycles.samples=4 if tag=='PMX' or tag.startswith('test')else 12;s.cycles.use_denoising=tag!='PMX';s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.use_persistent_data=True;s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=link(bpy.data.cameras.new('33 | Orthographic'));s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12

s.cycles.samples=3;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
s.render.resolution_x=752;s.render.resolution_y=852;s.render.image_settings.compression=10
C.data.ortho_scale=1.818
C.rotation_euler=(math.pi/2,0,0);C.location=(0,-2.7,.822)
s.render.use_motion_blur=False;s.render.use_file_extension=True;s.render.use_sequencer=False
s.frame_start=int(args[1]);s.frame_end=int(args[2]);s.frame_step=int(args[3])
out=v/'views'/tag;out.mkdir(parents=True,exist_ok=True)
s.render.filepath=str(out/'f')
def trackkey(sc,*_):
 f=sc.frame_current
 def ease(a,b):
  x=min(1,max(0,(f-a)/(b-a)));return x*x*x*(10-15*x+6*x*x)
 az=-46*(ease(51,91)-ease(97,147))+38*(ease(308,344)-ease(362,385))
 az=math.radians(az)
 C.rotation_euler=(math.pi/2,0,az);C.location=Vector((0,-.065*(ease(55,90)-ease(142,201)),.822))+Vector((math.sin(az)*2.7,-math.cos(az)*2.7,0))
bpy.app.handlers.frame_change_pre.append(trackkey)
bpy.ops.render.render(animation=True,scene=s.name)
bpy.app.handlers.frame_change_pre.remove(trackkey)
s.render.use_persistent_data=False
