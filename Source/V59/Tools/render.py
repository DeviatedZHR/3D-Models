pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='CUDA';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='CUDA'
s.render.engine='CYCLES';c=s.cycles;c.device='GPU';c.use_adaptive_sampling=False;c.seed=41;c.use_animated_seed=False;c.max_bounces=3;c.diffuse_bounces=1;c.transparent_max_bounces=6
c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=False
if 'cpu' in args:
 c.device='CPU';c.denoising_use_gpu=False
r=s.render;r.use_persistent_data=True;r.use_compositing=True;r.use_sequencer=False;r.resolution_percentage=100;r.film_transparent=False;r.use_border=False
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=20
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.type='ORTHO';cam.data.shift_x=cam.data.shift_y=0;cam.data.sensor_fit='AUTO'
for co in cam.constraints:co.mute=True

def shoot(shot,angle,scale,center,width,height,el=2,samples=6,directory='Temp',roll=0):
 R=Euler((radians(90-el),0.,radians(angle)),'XYZ').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')
 M=R.to_4x4();M.translation=Vector(center)+R@Vector((0,0,2.8))
 cam.matrix_world=M;cam.data.ortho_scale=scale
 r.resolution_x=width;r.resolution_y=height;s.cycles.samples=samples
 dest=base/directory/(shot+'.png'); r.filepath=str(dest)
 update();bpy.ops.render.render(write_still=True,scene=s.name)
