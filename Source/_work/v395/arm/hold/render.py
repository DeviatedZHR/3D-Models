"""Small Cycles audit stills of saved holdout scenes. Run after run.py."""
import bpy,json,numpy as np,sys,math
from mathutils import Vector,Euler
from pathlib import Path
p=Path(__file__).resolve().parent
frames={'wavefull':[746,792],'turnleft':[728,770],'sit32':[925,957],'rise32':[942,951]}
args=sys.argv[sys.argv.index('--')+1:]
for name in (args or list(frames)):
 bpy.ops.wm.open_mainfile(filepath=str(p/(name+'.blend')),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 for sc in list(bpy.data.scenes):
  if sc!=s:bpy.data.scenes.remove(sc)
 bpy.data.orphans_purge(do_recursive=True)
 lamp=s.objects['13 · Studio'];lamp['StudioBacklight']=1.;lamp.update_tag()
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=2
 s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
 s.render.use_persistent_data=True;s.render.film_transparent=True
 s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
 C=bpy.data.objects.new('D-hold',bpy.data.cameras.new('D-hold'));s.collection.objects.link(C);s.camera=C
 C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
 s.render.use_motion_blur=False;s.render.use_file_extension=True;s.render.use_sequencer=False
 s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=12
 s.render.resolution_x=320;s.render.resolution_y=452
 for f in frames[name]:
  s.frame_set(f);B=s.objects['RIG_FEMEND'].pose.bones
  q=(B['Thigh.L'].head+B['Thigh.R'].head)*.5
  az,ctr,size={'wavefull':(-10,(.045,0,1.01),2.16),'turnleft':(48,(q.x,q.y,.835),1.935),'sit32':(59,(0,.12,.835),1.935),'rise32':(59,(0,.12,.835),1.935)}[name]
  R=Euler((math.radians(86.2),0,math.radians(az))).to_matrix()
  C.matrix_world=R.to_4x4();C.location=Vector(ctr)+R@Vector((0,0,2.7));C.data.ortho_scale=size
  s.render.filepath=str(p/(name+'_'+str(f)+'.png'))
  bpy.ops.render.render(write_still=True,scene=s.name)
 s.render.use_persistent_data=False
 if name=='wavefull':
  import runpy
  runpy.run_path(str(p/'hair.py'))['check'](s,p)
