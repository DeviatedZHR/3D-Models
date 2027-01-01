import sys,math,bpy,numpy as np,json,time
from pathlib import Path
from mathutils import Vector,Euler
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
if tag=='motion' and args[1]=='master':
 print('Replaced by corrected lining pass; no frames requested');sys.exit(0)
b=v.parent/'shared/v30';ref=v.parent/'shared/v31'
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
s.cycles.samples=3 if tag.startswith(('test','draft','motion')) else 8
if tag.startswith('motion'):
 cam(770,874,(0,0,.825),1.846,0)
 def cameraTrack(sc,*_):
  t=sc.frame_current
  def ease(u,w):
   a=min(1.,max(0.,(t-u)/(w-u)));return a*a*(3-2*a)
  if t>=981:
   if t<1066:
    cam(770,874,(0,-.01,1.465),.499, -16,2)
   else:
    cam(770,874,(0,0,1.102),1.278,13,3)
   return
  walk=ease(776,818)-ease(876,918)
  sit=ease(917,942)-ease(954,972)
  az= -36*(ease(702,719)-ease(731,749))+48*(ease(766,799)-ease(800,828))-52*(ease(845,861)-ease(867,894))+62*(ease(893,923)-ease(943,975))
  cam(770,874,(0,-.49*walk-.10*(ease(709,726)-ease(732,753))+.115*sit,.827-.153*sit),1.846-.29*sit,az,3)
 s.frame_start=int(args[1]);s.frame_end=int(args[2]);s.frame_step=1;s.render.filepath=str(out/'f')
 bpy.app.handlers.frame_change_pre.append(cameraTrack)
 bpy.ops.render.render(animation=True,scene=s.name)
 bpy.app.handlers.frame_change_pre.remove(cameraTrack)
else:
 for item in args[1:-1]:
  if item=='gpu':continue
  ft,az,kind=(item+':0:body').split(':')[:3]
  t=int(ft);s.frame_set(t)
  w= -min(max(t-776,0)/42,1)*.49+min(max(t-876,0)/42,1)*.49
  c=(0,w,.829);width=1.86;h=1010;el=3
  if kind=='ax':c=(-.124,-.013,1.257);width=.312;h=833;el=-18
  if kind=='coat':c=(0,-.06,1.235);width=.527;h=892
  if kind=='reach':c=(0,-.13,1.19);width=1.09;h=829;el=-6
  if kind=='arm':c=(.130,-.195,1.164);width=.804;h=890;el=6
  if kind=='hip':c=(0,.15,.637);width=.865;h=834;el=2
  if kind=='hand':c=(.16,-.28,1.135);width=.33;h=856;el=-9
  if kind=='walk':c=(0,w,.61);width=1.29;h=1104
  if kind=='wave':c=(.143,-.59,1.29);width=.921;h=932
  if kind=='seat':c=(0,.108,.686);width=1.56;h=1128
  if kind=='body':h=1184
  if kind=='hair':c=(0,-.003,1.524);width=.397;h=884;el=2
  if kind=='wind':c=(0,0,1.092);width=1.285;h=1224
  if kind=='torso':c=(0,-.08+w,1.005);width=.999;h=963
  if kind=='rib':c=(0,-.152,.91);width=.531;h=934
  if kind=='fore':c=(0,w-.13,1.242);width=.921;h=846
  W=1010
  if tag.startswith(('test','draft')):W,h=int(W*.43),int(h*.43)
  cam(W,h,c,width,float(az),el)
  s.render.filepath=str(out/(ft+'_'+az+'_'+kind+'.png'))
  bpy.ops.render.render(write_still=True,scene=s.name);print('SHOT',item,flush=True)
s.render.use_persistent_data=False
