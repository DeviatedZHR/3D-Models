"""Three-engine comparison. Camera from the same root and projection as the 720 × 870 WebGL canvas."""
from pathlib import Path
import bpy,sys,json,math,numpy as np
from mathutils import Vector
p=Path(__file__).resolve().parents[1]
dest=p/'Release'/'Cycles';dest.mkdir(exist_ok=True,parents=True)
data=np.fromfile(p/'Motion/seat.bin','<f4').reshape(-1,156,7)
def render(game,frames):
 role='游戏运行版' if game else '制作母版';tag='game' if game else 'master'
 f=next(p.glob('*'+role+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(t for t in bpy.data.scenes if t.name.startswith(('01','40')))
 s.render.engine='CYCLES'
 s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=10
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
 s.render.film_transparent=True;s.render.resolution_x=720;s.render.resolution_y=870;s.render.resolution_percentage=100
 s.render.use_border=False;s.render.use_compositing=False;s.render.use_sequencer=False
 s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
 s.render.threads_mode='FIXED';s.render.threads=8
 s.render.use_persistent_data=True
 cam=bpy.data.cameras.new('48 · 运行对照');o=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(o)
 cam.type='PERSP';cam.sensor_fit='VERTICAL';cam.sensor_height=32;cam.lens=32/.18/1.92;cam.clip_end=50
 for k in frames:
  s.frame_set(2116+k);s.camera=o
  P=data[k-1,0,4:]
  o.location=(float(P[0])-.017,float(P[1])-1/.18,.825);o.rotation_euler=(math.pi/2,0,0)
  s.render.filepath=str(dest/(tag+'-%03d.png'%k))
  bpy.context.view_layer.update()
  print('COMPARE',k,s.frame_current,o.location,flush=True)
  bpy.ops.render.render(write_still=True,scene=s.name)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['game','master']
for key in ('game','master'):
 if key in args:render(key=='game',[64] if 'quick'in args else [64,16,107,117,125])


