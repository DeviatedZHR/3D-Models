from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from renders541 import prep
from mathutils import Vector
import fitNeck,chestFit
T=ROOT541/'Temp'
def camera(s,path,a,e,ctr,w,res=(861,643),neutral=True):
 az,el=map(math.radians,[a,e]);v=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))
 bpy.context.window.scene=s
 c=s.camera;c.location=Vector(ctr)*.001+v*3;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 c.data.type='ORTHO';c.data.ortho_scale=w*.001;c.data.shift_x=0;c.data.shift_y=0
 s.render.resolution_x,s.render.resolution_y=res;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_compositing=False
 s.render.engine='BLENDER_WORKBENCH' if neutral else 'CYCLES'
 sh=s.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.46,.52,.60);sh.studio_light='paint.sl';sh.show_specular_highlight=True;sh.show_cavity=False;sh.show_object_outline=False;sh.show_shadows=False
 s.render.use_persistent_data=True;s.render.image_settings.file_format='WEBP';s.render.image_settings.quality=98;s.render.filepath=str(path)
 s.cycles.device='GPU';s.cycles.samples=18;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 C.view_layer.update();bpy.ops.render.render(write_still=True,scene=s.name)
cams=[('side',58.12,20.76,(131.085,-41.898,1277.378),356.145),('neck',39,40,(-54,-61,1353),247),('pers',31,9,(103,-101,1278),226),('front',0,16,(0,-73,1320),430),('look',58,43,(-83,-55,1335),270),('right',-54,23,(-109,-76,1277),289)]
if __name__=='__main__':
 for t in sys.argv[sys.argv.index('--')+1:]:
  s,o=load541('A1' if t=='A1' else 'B1',out if t in ('A1','B1') else next((T/'rev6').glob('*.blend')));prep(s)
  if t in ('EF','EG'):
   fitNeck.apply(s,o);chestFit.apply(s,o,'chestE')
  b16.activate(s,171)
  for k,a,e,ctr,w in cams:
   if t=='EF' and k not in ('side','neck','pers'):continue
   for neutral in [True,False]:
    key='g' if neutral else 'c';camera(s,T/f'fit_{t}_{k}_{key}.webp',a,e,ctr,w,neutral=neutral)
  s.render.use_persistent_data=False
