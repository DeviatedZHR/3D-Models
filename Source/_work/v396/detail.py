import sys,math,bpy,numpy as np,json,time
from pathlib import Path
from mathutils import Vector,Euler
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
if tag=='motion' and args[1]=='master':
 print('Replaced by corrected lining pass; no frames requested');sys.exit(0)
b=v.parent/'v30';ref=v.parent/'v31'
def link(d):
 o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);return o
if True:
 path=v/(args[1]+'.blend');del args[1]
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'));bpy.context.window.scene=s
 for sc in list(bpy.data.scenes):
  if s!=sc:bpy.data.scenes.remove(sc)
 bpy.data.orphans_purge(do_recursive=True)
 lamp=bpy.data.objects['13 · Studio'];lamp['StudioBacklight']=float('neutral' not in args);lamp.update_tag();s.frame_set(s.frame_current)
s.render.engine='CYCLES';args.append('gpu')
exec((v/'gpu.py').read_text('utf-8-sig'))
s.cycles.device=DEVICE;s.cycles.samples=4 if tag=='PMX' or tag.startswith('test')else 12;s.cycles.use_denoising=tag!='PMX';s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.use_persistent_data=True;s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
C=link(bpy.data.cameras.new('33 | Orthographic'));s.camera=C;C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
s.render.use_motion_blur=False;s.render.use_file_extension=True;s.render.use_sequencer=False;s.cycles.denoising_use_gpu=True
s.render.image_settings.compression=12
out=v/'views'/tag;out.mkdir(parents=True,exist_ok=True)
def cam(w,h,center,width,az,el=0):
 s.render.resolution_x=w;s.render.resolution_y=h;C.data.ortho_scale=width
 R=Euler((math.radians(90-el),0,math.radians(az))).to_matrix()
 C.matrix_world=R.to_4x4();C.location=Vector(center)+R@Vector((0,0,2.7))
s.cycles.samples=2
s.cycles.max_bounces=3
s.cycles.transparent_max_bounces=12
s.render.use_overwrite=False;s.render.use_placeholder=False


an=json.loads((v/'anchorB.json').read_text())
out=v/'detail'/tag;out.mkdir(parents=True,exist_ok=True)
s.cycles.samples=4
for f in [int(j)for j in args[2].split(',')] if len(args)>3 else [750,844,915,928,1000,1058,1065,1079,1082,1085,1088,1192]:
 s.frame_set(f)
 target=(.045,0,1.01,2.16)if f<799 else (*an[str(f)],.835,1.935)if f<=891 or f>=1083 else (0,.12,.835,1.935)
 for label,az in [('F',0),('S',90),('Q',-43),('X',31 if f<799 else -47 if f>=1078 else -23)]:
  if len(args)>1 and not label in args[1] and args[1]!='gpu':continue
  path=out/('%04d%s.png'%(f,label))
  if path.exists() and path.stat().st_size>3000:continue
  if label=='X':
   z,width,dx,dy=(1.49,.88,.12,0.) if f<799 else (1.03,.87,0,-.05) if f<=891 else (.79,.75,0,0) if f>=1078 else (.753,.93,0,.015)
   cam(634,552,(target[0]+dx,target[1]+dy,z),width,az,9)
  else:cam(460,644,target[:3],target[3],az,3.8)
  s.render.filepath=str(path)
  bpy.ops.render.render(write_still=True)
s.render.use_persistent_data=False
