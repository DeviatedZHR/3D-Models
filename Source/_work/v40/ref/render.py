from pathlib import Path
import bpy,sys,math,json,numpy as np
from mathutils import Vector,Euler
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from survey import src
from face_sdf import add_sdf
bpy.ops.wm.open_mainfile(filepath=str(src['E']),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
name='T_actor_common_female_face_01_SDF.png.001'
with bpy.data.libraries.load(str(src['F']),link=False)as(a,b):b.images=[name]
im=b.images[0];light=s.objects['主光 · 天光']
s.render.engine='CYCLES';cp=bpy.context.preferences.addons['cycles'].preferences
try:
 cp.compute_device_type='CUDA';cp.refresh_devices()
 for x in cp.devices:x.use=x.type=='CUDA'
 s.cycles.device='GPU'if any(x.use for x in cp.devices)else 'CPU'
except:s.cycles.device='CPU'
s.cycles.samples=8;s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=12;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.resolution_percentage=100;s.render.use_motion_blur=False;s.render.film_transparent=False
s.render.use_persistent_data=True;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.use_compositing=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=bpy.data.objects.new('Reference v40',bpy.data.cameras.new('A-B Face Lens'));s.collection.objects.link(C);s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
s.render.use_sequencer=False
M=bpy.data.materials['34 · 肌肤 · 软分界'];out=[]
for mode in (['C'] if 'onlyC' in sys.argv else ['A','B','C']):
 if mode=='B':
  backup=M.copy();add_sdf(M,im,1.)
 if mode=='C':
  if 'onlyC' not in sys.argv:
   face=s.objects['S_actor_endminf_face_01_lod0'];face.data.materials[0]=backup;M=backup
  add_sdf(M,im,.67,'C')
 for k,(phi,az) in enumerate([(-67,0),(67,0),(0,0),(92,37),(-53,-37)]):
  a=math.radians(phi);direction=Vector((math.sin(a),-math.cos(a),.435)).normalized()
  light.rotation_mode='QUATERNION';light.rotation_quaternion=direction.to_track_quat('Z','Y');light.update_tag()
  s.frame_set(1);bpy.context.view_layer.update()
  ctrl=s.objects['37 · 表情与视线'];v=[ctrl['HeadLight'+q]for q in 'XYZ']
  print('LIGHT',mode,k,v,list(direction),flush=True)
  s.render.resolution_x=502;s.render.resolution_y=550;C.data.ortho_scale=.316
  R=Euler((math.radians(90),0,math.radians(az))).to_matrix();C.matrix_world=R.to_4x4();C.location=Vector((0,-.031,1.516))+R@Vector((0,0,2.7))
  out.append([mode,k,phi,az,v,list(direction)])
  s.render.filepath=str(p/f'{mode}{k}.png')
  bpy.ops.render.render(write_still=True)
(p/('lampsC.json'if 'onlyC'in sys.argv else 'lamps.json')).write_text(json.dumps(out))
s.render.use_persistent_data=False
