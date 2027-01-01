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
if tag=='motion':
 cam(864,900,(0,-.01,1.474),.465,0);s.cycles.samples=4
 s.frame_start=int(args[1]);s.frame_end=int(args[2]);s.frame_step=1
 s.render.filepath=str(out/'f');bpy.ops.render.render(animation=True,scene=s.name)
else:
 if tag=='rig':
  ctrl=s.objects['37 · 表情与视线'];ctrl.animation_data.action=None
  opts={'relax':{},'smile':{'smile':1},'happy':{'joy':1,'blink':.09},'joy':{'joy':1,'blink':1},'surprise':{'surprise':1},'puzzled':{'puzzled':1},'focus':{'focus':1},'closed':{'blink':1},'aa':{'aa':1},'ee':{'ee':1},'oh':{'oh':1},'left':{'gazeX':-.92},'right':{'gazeX':.92},'sky':{'gazeY':.95},'floor':{'gazeY':-.95},'oldrest':{'lidRest':0}}
  opts.update({'b'+str(i):{'blink':i/8.} for i in range(9)})
  args=['rig']+list(opts)
 for k in args[1:]:
  if k=='gpu':continue
  s.cycles.samples=3 if tag=='draft' else 11
  t=int(k[1:]) if k[:1] in ['f','e'] and k[1:].isdigit() else 401
  s.frame_set(1 if tag=='old' else t)
  if tag=='rig':
   for var in 'blink smile joy focus surprise puzzled gazeX gazeY aa ee oh lidRest'.split():ctrl[var]=float(opts[k].get(var,.09 if var=='lidRest' else 0))
   ctrl.update_tag();bpy.context.view_layer.update()
   if k.startswith('b') or k in ['left','right','sky','floor']:cam(1280,445,(0,-.07,1.51),.167,0)
   else:cam(996,996,(0,-.01,1.526),.313,0)
  elif tag=='draft':cam(488,488,(0,-.01,1.522),.322,0)
  elif k.startswith('e'):cam(1424,604,(0,-.07,1.51),.167,0)
  elif k=='full':cam(720,1080,(0,0,.839),1.837,0)
  elif k.startswith('a'):cam(954,984,(0,0,1.511),.384,int(k[1:]))
  elif k in ['down','up']:cam(954,984,(0,0,1.511),.384,0,20 if k=='down' else -18)
  else:cam(1080,1080,(0,-.01,1.526),.313,0)
  s.render.filepath=str(out/(k+'.png'));bpy.ops.render.render(write_still=True,scene=s.name);print('SHOT',k,flush=True)
s.render.use_persistent_data=False
