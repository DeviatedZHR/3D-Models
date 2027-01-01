"""Identical cameras and Cycles settings. All edits in memory, no save."""
from pathlib import Path
import bpy,sys,time,math
from mathutils import Vector
root=Path(__file__).resolve().parent; d=root/'Views';d.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
p=root/'B1-source.blend' if tag=='B1' else next(root.glob('*-'+tag+'.blend'))
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(u for u in bpy.data.scenes if u.get('trial')=='B1')
bpy.context.window.scene=s
pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='CUDA';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='CUDA'
s.render.engine='CYCLES';c=s.cycles;c.device='GPU';c.use_adaptive_sampling=False;c.seed=41;c.use_animated_seed=False;c.max_bounces=3;c.diffuse_bounces=1;c.transparent_max_bounces=6
c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
r=s.render;r.use_persistent_data=True;r.use_compositing=False;r.use_sequencer=False;r.resolution_percentage=100;r.film_transparent=False
r.image_settings.file_format='WEBP';r.image_settings.quality=96;r.image_settings.color_mode='RGB'
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.type='ORTHO';cam.data.shift_x=cam.data.shift_y=0
for co in cam.constraints:co.mute=True
def render(key,fr,yaw,pitch,target,size,res,samples=10):
 path=d/(tag+'-'+key+'.webp')
 if path.exists():return
 s.frame_set(fr)
 yaw=math.radians(yaw);pitch=math.radians(pitch)
 dr=Vector((math.sin(yaw)*math.cos(pitch),-math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
 q=(-dr).to_track_quat('-Z','Y').to_matrix().to_4x4();q.translation=Vector(target)*.001+3*dr;cam.matrix_world=q
 cam.data.ortho_scale=size/1000.;r.resolution_x,r.resolution_y=res;c.samples=samples
 r.filepath=str(path);t=time.perf_counter();bpy.context.view_layer.update()
 bpy.ops.render.render(write_still=True,scene=s.name)
 print('shot',key,round(time.perf_counter()-t,2),flush=True)
views={
 'portrait':(68,9,2,(0,-25,1240),1060,(820,1080),10),
 'arm':(37,119,8,(172,0,1418),355,(1060,800),14),
 'silk':(68,5,2,(12,-135,1210),325,(1060,800),14),
 'skirt':(140,-48,0,(0,-12,908),624,(1060,800),14),
 'seat':(161,62,9,(33,26,717),528,(1060,800),14),
 'rise':(163,-13,8,(0,-54,940),360,(1060,800),14),
 'gesture':(37,20,7,(0,-10,1340),900,(990,860),12)
}
for name in args[1:]:
 if name in views:render(name,*views[name])
 elif name=='arms':
  for i in range(23,52):render('f%03d'%i,i,100,0,(182,0,1420),329,(650,760),6)
 elif name=='ribbons':
  for i in range(56,81):render('f%03d'%i,i,7,3,(0,-142,1225),370,(650,760),6)
 elif name=='sequence':
  for i in range(123,172):render('f%03d'%i,i,41,8,(0,0,855),1090,(650,760),5)