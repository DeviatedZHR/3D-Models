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
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith(('01','40')));bpy.context.window.scene=s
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
out=v/'stills'/tag;out.mkdir(parents=True,exist_ok=True)
def cam(w,h,center,width,az,el=0):
 s.render.resolution_x=w;s.render.resolution_y=h;C.data.ortho_scale=width
 R=Euler((math.radians(90-el),0,math.radians(az))).to_matrix()
 C.matrix_world=R.to_4x4();C.location=Vector(center)+R@Vector((0,0,2.7))
s.cycles.samples=6
s.cycles.max_bounces=3
s.cycles.transparent_max_bounces=12
s.render.use_overwrite=False;s.render.use_placeholder=False


an=json.loads((v/'anchorB.json').read_text());views={'front':(1,0,0,.87,1.90,640,930,3.8),'profile':(1,0,0,.87,1.9,640,930,90),'back':(1,0,0,.87,1.9,640,930,180),'angle':(1,0,0,.87,1.9,640,930,-41),'face':(1,0,0,1.53,.44,760,760,0),'eyes':(1,0,-.05,1.511,.219,870,464,-17),'light':(1,0,0,1.53,.45,740,740,39),'hair':(1,0,0,1.53,.455,740,740,-115),'wave':(750,.078,0,1.49,.79,710,710,17),'bow':(844,0,-.055,1.03,.87,760,650,-39),'lap':(915,0,.1,.76,.848,768,663,-26),'seated':(1000,0,.02,.80,.82,768,663,9),'rise':(1065,0,.02,.78,.84,768,663,-25),'hand':(1082,0,0,.79,.72,768,663,-43),'walk':(1192,*an['1192'],.81,.835,768,663,-46),'hold':(1344,0,0,.87,2.30,640,930,24)}
if tag=='A':del views['hold']
for n,(f,x,y,z,width,w,h,az) in views.items():
 if len(args)>2 and n not in args[1].split(','):continue
 if (out/(n+'.png')).exists():continue
 s.frame_set(f);cam(w,h,(x,y,z),width,az,2 if n not in ('lap','seated','rise','hand','walk')else 9)
 if n=='light':
  lamp['StudioBacklight']=0.;lamp.update_tag();o=s.objects['主光 · 天光'];org=o.matrix_world.copy();o.rotation_euler.z+=1.75
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
 if n=='light':lamp['StudioBacklight']=1.;lamp.update_tag();o.matrix_world=org
