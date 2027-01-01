import bpy,math,numpy as np,json,hashlib,sys
from pathlib import Path
from mathutils import Euler,Vector
p=Path(__file__).resolve().parent;proj=p.parent
spec=proj/'Work/views44.json'
if not spec.is_file():spec=p/'views.json'
plan=json.loads(spec.read_text('utf-8-sig'))
plan=[x for x in plan if x['id'].startswith('zoom') and x['frame'] in {790,793,796,893,1057,1058,1062,1065,1182,1192,1344}]
source=proj/'基石少女-V44-游戏运行版.blend'
assert source.is_file()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.name.startswith('40 '));bpy.context.window.scene=s
out=p/'Game';out.mkdir(parents=True,exist_ok=True)
entry={'source':source.name,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'views_sha':hashlib.sha256(spec.read_bytes()).hexdigest(),'blender':bpy.app.version_string,'frames':{},'props':[]}
s.render.engine='CYCLES'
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
print('GAME',s.name,s.render.fps,s.cycles.device,entry['props'],flush=True)
if light.animation_data and light.animation_data.action:light.animation_data.action=None
ctl=s.objects['V44 · 接触修正']
for item in plan:
 a,b,z,t=item['yaw'],item['pitch'],item['z'],item['light'];name=item['id'];f=item['frame']
 direction=Vector((.76*math.sin(t),-.76*math.cos(t),.645)).normalized()
 s.frame_set(f)
 s.cycles.samples=10
 for k,x in zip('XYZ',direction):light['Key'+k+'34']=float(x)
 light['StudioBacklight']=0.
 light.update_tag();s.frame_set(f);bpy.context.view_layer.update()
 actual=sun.matrix_world.to_quaternion()@Vector((0,0,1))
 if actual.angle(direction)>.0005:
  sun.rotation_mode='QUATERNION';sun.rotation_quaternion=direction.to_track_quat('Z','Y');sun.update_tag();bpy.context.view_layer.update()
  actual=sun.matrix_world.to_quaternion()@Vector((0,0,1))
 print('ANGLE',name,f,'target',direction,'actual',actual,'error',actual.angle(direction),flush=True)
 s.render.resolution_x=item['w'];s.render.resolution_y=item['h'];s.camera=C
 R=Euler((math.pi*.5-b,0,a)).to_matrix();dist=1/.18
 C.matrix_world=R.to_4x4();C.location=Vector((item.get('cx',0)-.017,item.get('cy',0),z))+R@Vector((0,0,dist))
 C.data.lens=C.data.sensor_height*dist/item['span']
 bpy.context.view_layer.update()
 for val in (1.,0.):
  tag=name+('_on' if val else '_off')
  for k in ['立领回折','开襟与腰饰','内裙与侧裙','长袖与袖口']:ctl[k]=val
  ctl.update_tag();bpy.context.view_layer.update()
  dest=out/(tag+'.png')
  s.render.filepath=str(dest)
  bpy.ops.render.render(write_still=True,scene=s.name)
  entry['frames'][tag]={**item,'camera':list(C.location),'lens':C.data.lens,'light_target':list(direction),'light_world':list(actual),'angular_error_deg':math.degrees(actual.angle(direction)),'png_sha':hashlib.sha256(dest.read_bytes()).hexdigest()}
  (p/'Game_receipt.json').write_text(json.dumps(entry,ensure_ascii=False,indent=1),encoding='utf8')
s.render.use_persistent_data=False
