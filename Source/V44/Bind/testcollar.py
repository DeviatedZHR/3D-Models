"""Cycles comparison with a shoulder tracking camera. No edits to saved files."""
import bpy,math,numpy as np,sys
from mathutils import Vector,Euler
from pathlib import Path
p=Path(__file__).resolve().parent
outdir=p/'Frames';outdir.mkdir(exist_ok=True)
for role in ['制作母版','游戏运行版']:
 if '--game' in sys.argv and role=='制作母版':continue
 for v in ['V43']:
  src=p.parents[1]/v
  bpy.ops.wm.open_mainfile(filepath=str(next(src.glob('*-'+role+'.blend'))),load_ui=False,use_scripts=False)
  s=bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith(('01','40')))
  s.frame_set(1)
  G=role=='游戏运行版'
  u=s.objects['Game_0559' if G else '肩颈 · 挂领内侧']
  name='game' if G else 'master'
  sys.path.insert(0,str(p));import collar; key=collar.add(s,G)
  def coords():
   e=u.evaluated_get(bpy.context.evaluated_depsgraph_get())
   return np.array([e.matrix_world@v.co for v in e.data.vertices])
  init=coords()
  center=(abs(init[:,0])<.116)&(init[:,1]<.0)&(abs(init[:,2]-1.35)<.018)
  C=bpy.data.objects.new('QA · Shoulder',bpy.data.cameras.new('Tracking'));s.collection.objects.link(C);s.camera=C
  C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=10;C.data.ortho_scale=.324
  s.render.resolution_x=860;s.render.resolution_y=386
  for k,j in [('resolution_percentage',100),('film_transparent',True),('use_compositing',False),('use_sequencer',False),('use_motion_blur',False),('use_border',False),('use_crop_to_border',False)]:setattr(s.render,k,j)
  s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
  s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
  s.render.engine='CYCLES'
  cp=bpy.context.preferences.addons['cycles'].preferences
  cp.compute_device_type='CUDA';cp.refresh_devices()
  for dv in cp.devices:dv.use=dv.type=='CUDA'
  s.cycles.device='GPU' if any(dv.use for dv in cp.devices)else'CPU'
  s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=12;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
  for frame,angle,el in [(1,0,14),(750,-32,13),(844,36,20),(1192,-25,13)]:
   out=outdir/f'{name}_V44_{frame}.png'
   if out.exists():continue
   s.frame_set(frame)
   R=Euler((math.pi/2-math.radians(el),0,math.radians(angle))).to_matrix()
   target=Vector(coords()[center].mean(0))
   C.matrix_world=R.to_4x4();C.location=target+R@Vector((0,0,2.7));s.camera=C
   s.render.filepath=str(out);bpy.ops.render.render(write_still=True)

