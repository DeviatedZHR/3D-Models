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
 path=(v.parent/'v38/master.blend') if tag=='A' else v/(args[1]+'.blend');del args[1]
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
A={'walk':[776,818],'wave':[819,852],'bow':[853,876],'sit':[918,941],'rise':[950,971]}
if tag=='A':
 spans=A
 (v/'spansA.json').write_text(json.dumps(spans))
else:
 spans=json.loads((v/'spans.json').read_text('utf8'))
a=int(args[1]);b1=int(args[2])
def place(sc,*_):
 f=sc.frame_current
 k=next((j for j,(lo,hi) in spans.items() if lo<=f<=hi),'idle')
 heading={'walk':48,'wave':-10,'bow':-57,'sit':59,'rise':59,'sitidle':59}.get(k,45)
 center=Vector((0,0,.835));scale=1.935
 if tag=='A':
  center.y=-.49*min(1,max(0,(f-776)/42)) if f<900 else 0
 elif k not in ['sit','rise','sitidle']:
  track=anchors.get(str(f),[0,0])
  center.x,center.y=track[:2]
 if k in ['sit','rise','sitidle']:center.y=.12
 cam(474,670,center,scale,heading,3.8)
if tag!='A':anchors=json.loads((v/('anchor'+('B' if tag.startswith('B')else 'C')+'.json')).read_text())
s.render.filepath=str(out/'f')
s.frame_start=a;s.frame_end=b1
s.frame_step=int(args[3]) if args[3].isdigit() else 1
s.frame_set(a);place(s)
bpy.app.handlers.frame_change_pre.append(place)
if 'batch' in args:
 for k in ['wave','bow','sit','rise','walk']:
  a,b1=spans[k];s.frame_start=a;s.frame_end=b1;s.frame_set(a);place(s)
  bpy.ops.render.render(animation=True,scene=s.name)
else:bpy.ops.render.render(animation=True,scene=s.name)
bpy.app.handlers.frame_change_pre.remove(place)
s.render.use_persistent_data=False
