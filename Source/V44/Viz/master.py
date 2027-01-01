import bpy,math,numpy as np,json,hashlib,sys
from pathlib import Path
from mathutils import Euler,Vector
p=Path(__file__).resolve().parent;proj=p.parent
spec=proj/'Work/views44.json'
if not spec.is_file():spec=p/'views.json'
plan=json.loads(spec.read_text('utf-8-sig'))
if '--'in sys.argv and len(sys.argv[sys.argv.index('--')+1:]):plan=[t for t in plan if t['id']in sys.argv[sys.argv.index('--')+1:]]
source=proj/'基石少女-V44-制作母版.blend'
assert source.is_file()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.name.startswith('01 '));bpy.context.window.scene=s
out=proj/'Review/Master';out.mkdir(parents=True,exist_ok=True)
entry={'source':source.name,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'views_sha':hashlib.sha256(spec.read_bytes()).hexdigest(),'blender':bpy.app.version_string,'frames':{},'props':[]}
prev=p/'Master_receipt.json'
if prev.exists() and len(plan)<len(json.loads(spec.read_text('utf-8-sig'))):
 old=json.loads(prev.read_text('utf8'))
 if old['sha256']==entry['sha256']:entry['frames']={t['id']:old['frames'][t['id']]for t in json.loads(spec.read_text('utf-8-sig'))if t['id']in old['frames']and all(old['frames'][t['id']].get(k)==v for k,v in t.items())}
for ob in list(s.objects):
 if ob.name.startswith(('38 · 座垫','38 · 支座','38 · 椅腿','38 · 脚套','38 · 银边')): 
  entry['props'].append(ob.name)
  for owner in list(ob.users_collection):owner.objects.unlink(ob)
s.render.engine='CYCLES'
# Prevent scene cuts and camera marker overrides.
for marker in list(s.timeline_markers):
 if marker.camera: marker.camera=None
cp=bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type='CUDA';cp.refresh_devices()
for dv in cp.devices:dv.use=dv.type=='CUDA'
s.cycles.device='GPU' if any(d.use for d in cp.devices) else 'CPU'
s.cycles.samples=20;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=12
s.render.use_persistent_data=True;s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
s.render.use_motion_blur=False;s.render.use_file_extension=True;s.render.use_sequencer=False;s.render.image_settings.compression=28
C=bpy.data.objects.new('A V44',bpy.data.cameras.new('Camera A'));s.collection.objects.link(C)
C.data.type='PERSP';C.data.sensor_fit='VERTICAL';C.data.sensor_height=24.;C.data.clip_start=.01;C.data.clip_end=18
light=s.objects['13 · Studio'];sun=s.objects['主光 · 天光']
print('MASTER',s.name,s.render.fps,s.cycles.device,entry['props'],flush=True)
if light.animation_data and light.animation_data.action:light.animation_data.action=None
for item in plan:
 a,b,z,t=item['yaw'],item['pitch'],item['z'],item['light'];name=item['id'];f=item['frame']
 direction=Vector((.76*math.sin(t),-.76*math.cos(t),.645)).normalized()
 if s.frame_current!=f:s.frame_set(f)
 s.cycles.samples=14 if 'cx' not in item else 7 if item['w']>=450 else 5
 for k,x in zip('XYZ',direction):light['Key'+k+'34']=float(x)
 light['StudioBacklight']=0.
 light.update_tag();bpy.context.view_layer.update()
 actual=sun.matrix_world.to_quaternion()@Vector((0,0,1))
 print('ANGLE',name,f,'target',direction,'actual',actual,'error',actual.angle(direction),flush=True)
 s.render.resolution_x=item['w'];s.render.resolution_y=item['h'];s.camera=C
 R=Euler((math.pi*.5-b,0,a)).to_matrix();dist=1/.18
 C.matrix_world=R.to_4x4();C.location=Vector((item.get('cx',0)-.017,item.get('cy',0),z))+R@Vector((0,0,dist))
 C.data.lens=C.data.sensor_height*dist/item['span']
 bpy.context.view_layer.update()
 dest=out/(name+'.png')
 s.render.filepath=str(dest)
 bpy.ops.render.render(write_still=True,scene=s.name)
 entry['frames'][name]={**item,'camera':list(C.location),'lens':C.data.lens,'light_target':list(direction),'light_world':list(actual),'angular_error_deg':math.degrees(actual.angle(direction)),'png_sha':hashlib.sha256(dest.read_bytes()).hexdigest()}
 (p/'Master_receipt.json').write_text(json.dumps(entry,ensure_ascii=False,indent=1),encoding='utf8')
s.render.use_persistent_data=False

