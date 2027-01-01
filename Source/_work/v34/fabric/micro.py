from pathlib import Path
exec((Path(__file__).resolve().parent/'trial.py').read_text(encoding='utf-8-sig'))
from mathutils import Vector
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=4;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.use_persistent_data=True;s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=bpy.data.objects.new('temp',bpy.data.cameras.new('temporary'));s.collection.objects.link(C);s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
for name,w,h,target,scale in [('torso',444,432,(0,0,1.035),.812),('feet',310,396,(0,0,.27),.58)]:
    C.location=Vector(target)+Vector((0,-4,0));C.rotation_euler=(Vector(target)-C.location).to_track_quat('-Z','Y').to_euler()
    C.data.ortho_scale=scale;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(v/(name+'.png'));bpy.ops.render.render(write_still=True)
