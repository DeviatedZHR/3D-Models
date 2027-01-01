import bpy,numpy as np,json,runpy,math,sys
from mathutils import Vector,Euler
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parents[1]/'v35/master.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda o:o.name);bpy.context.window.scene=s
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=2;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.render.use_persistent_data=True
s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=s.camera;C.data.type='ORTHO'
C=bpy.data.objects.new('sidecam',bpy.data.cameras.new('sidecam'));s.collection.objects.link(C);C.data.type='ORTHO';s.camera=C
for i in ['V35','V36']:
 if i=='V36':print(runpy.run_path(str(v/'apply.py'))['apply'](s),flush=True)
 for j,ang,el in [('side',77,4),('oblique',64,24),('back',125,10),('front',2,6)]:
  if (v/(i+j+'.png')).exists() and i=='V35':continue
  R=Euler((math.radians(90-el),0.,math.radians(ang))).to_matrix()
  C.matrix_world=R.to_4x4();C.location=Vector((0.,0.,1.365))+R@Vector((0,0,2.7));C.data.ortho_scale=.32
  s.render.resolution_x=380;s.render.resolution_y=255
  s.render.filepath=str(v/(i+j+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
