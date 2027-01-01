import sys,math,bpy,numpy as np,json,time
from pathlib import Path
from mathutils import Vector,Euler
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
b=v.parent/'shared/v30';ref=v.parent/'shared/v31'
def link(d):
 o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);return o
if True:
 path=(v.parent/'v36/master.blend') if tag=='old' else (v/'candidate.blend' if tag=='draft' else v/'master.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'));bpy.context.window.scene=s
 for sc in list(bpy.data.scenes):
  if s!=sc:bpy.data.scenes.remove(sc)
 bpy.data.orphans_purge(do_recursive=True)
 lamp=bpy.data.objects['13 · Studio'];lamp['StudioBacklight']=float('neutral' not in args);lamp.update_tag();s.frame_set(s.frame_current)
s.render.engine='CYCLES';args.append('gpu')
exec((b/'rig/gpu.py').read_text('utf-8-sig'))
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
if 'full' not in args:
 for o in s.objects:
  if o.type in {'MESH','CURVE'} and max((o.matrix_world@Vector(x)).z for x in o.bound_box)<1.16:o.hide_render=True
s.frame_set(401)
ctrl=s.objects['37 · 表情与视线'];ctrl.animation_data.action=None
cam(992,992,(-.009,-.046,1.515),.246,-24,6);s.cycles.samples=10
for t,y in [('rest',0),('mid',.5),('closed',1)]:
 ctrl['blink']=y*1.;ctrl['gazeX']=-.37;ctrl['gazeY']=.15;ctrl['smile']=.25
 ctrl.update_tag();bpy.context.view_layer.update()
 s.render.filepath=str(out/(t+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
for name,angle in [('aa',-39),('ee',26),('oh',-26)]:
 for k in 'aa ee oh blink gazeX gazeY smile'.split():ctrl[k]=float(k==name)
 ctrl.update_tag();bpy.context.view_layer.update()
 cam(716,455,(0,-.080,1.452),.108,angle,1)
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
s.render.use_persistent_data=False
