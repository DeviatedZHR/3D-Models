from pathlib import Path
import numpy as np,sys,json,runpy,bpy,math
from mathutils import Vector,Euler
p=Path(__file__).resolve().parent;d=runpy.run_path(str(p/'drive.py'));g=p.parents[1]/'v396'
def shot(s,t,az,ctr,width,alias,ww,hh):
 s.frame_set(t);lamp=s.objects['13 · Studio'];lamp['StudioBacklight']=1.;lamp.update_tag();bpy.context.view_layer.update()
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=2;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
 s.render.use_persistent_data=True;s.render.film_transparent=False
 s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.use_compositing=False
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
 C=bpy.data.objects.new('A40 review',bpy.data.cameras.new('A40 review'));s.collection.objects.link(C);s.camera=C
 C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
 s.render.use_motion_blur=False;s.render.use_file_extension=True;s.render.use_sequencer=False
 s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=12
 s.render.resolution_x=ww;s.render.resolution_y=hh
 R=Euler((math.radians(86.2 if hh>ww else 72),0,math.radians(az))).to_matrix()
 C.matrix_world=R.to_4x4();C.location=Vector(ctr)+R@Vector((0,0,2.7));C.data.ortho_scale=width
 s.render.filepath=str(p/(alias+'_'+str(t)+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
def begin(n):
 bpy.ops.wm.open_mainfile(filepath=str(p/(n+'.blend')),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 return s
if __name__=='__main__':
 op=sys.argv[-1]
 s=begin('held')
 if op=='sample':d['module'](g,'collect')['sample'](s,701,797,p/'fresh.npz')
 elif op=='test':
  d['module'](g,'apply')['install'](s,p/'xpbd.npz')
  d['audit'](s,701,797,'fresh')
  for t in (701,749,797):shot(s,t,-20,(0.,0.,.835),1.94,'recalc',332,464)
 elif op=='sit':
  for n in ('lapbase','lap'):
   s=begin(n)
   for t in (957,964):shot(s,t,20,(0.,-.05,.662),.79,n,492,334)
