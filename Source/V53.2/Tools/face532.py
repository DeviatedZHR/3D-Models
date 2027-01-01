import sys,bpy,math
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from core532 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='R1');activate(sc,171);ob=ids(sc)
q=D/'Review/Studio'
cam=sc.camera;cam.data.type='ORTHO';cam.data.ortho_scale=.412;cam.location=(0,-3,1.508);cam.rotation_euler=(math.pi/2,0,0)
sc.render.resolution_x=492;sc.render.resolution_y=432;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='WEBP';sc.render.image_settings.quality=97;sc.render.film_transparent=False
def snap(s):
 sc.render.filepath=str(q/(s+'.webp'));bpy.ops.render.render(write_still=True,scene=sc.name)
sc.render.engine='BLENDER_WORKBENCH'
v=sc.display.shading;v.light='STUDIO'

v.color_type='MATERIAL';snap('OldPreview')
ob['0012'].hide_render=True;v.color_type='SINGLE';v.single_color=(.7,.76,.84);snap('GrayPreview');ob['0012'].hide_render=False
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;snap('CyclesPreview')
sc.render.engine='BLENDER_EEVEE'
if hasattr(sc,'eevee'):sc.eevee.taa_render_samples=16
snap('EVPreview')

