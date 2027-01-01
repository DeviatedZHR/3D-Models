from pathlib import Path
import bpy,math,runpy
from mathutils import Vector,Euler
p=Path(__file__).resolve().parent
v=p.parents[1]/'v395'
bpy.ops.wm.open_mainfile(filepath=str(v/'approved.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True)
lamp=bpy.data.objects['13 · Studio'];lamp['StudioBacklight']=1.;lamp.update_tag()
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=3;s.cycles.max_bounces=3
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
r=s.render;r.use_persistent_data=True;r.film_transparent=True;r.resolution_percentage=100
r.use_border=False;r.use_crop_to_border=False;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.use_compositing=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=bpy.data.objects.new('Shoulder test',bpy.data.cameras.new('396'));s.collection.objects.link(C)
s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12;C.data.ortho_scale=.53
r.resolution_x=350;r.resolution_y=400;r.use_motion_blur=False;r.use_sequencer=False;r.use_file_extension=True
for label in 'DE':
 if label=='E':print(runpy.run_path(str(p/'final.py'))['apply'](s,701,1276))
 s.frame_set(750)
 for az in (31,119):
  R=Euler((math.radians(92),0,math.radians(az))).to_matrix()
  C.matrix_world=R.to_4x4();C.location=Vector((.10,0.,1.376))+R@Vector((0,0,2.7))
  r.filepath=str(p/f'{label}{az}.png');bpy.ops.render.render(write_still=True)
r.use_persistent_data=False
