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
 path=((v/'source.blend') if (v/'source.blend').exists() else (v.parent/'v38/master.blend')) if tag.startswith('A') else v/(args[1]+'.blend');del args[1]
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

# Audition the separate C actions on the unbaked studio. Keep identical lens, framing and light per group.
rig=s.objects['RIG_FEMEND'];rows={}
for name in ('walk','walkfeminine','walkyouthful','bow','bowhappy','waveboth','back','turnleft','turnright','sit32','rise32'):
 ac=next(a for a in bpy.data.actions if a.name.startswith('38.5 C')and a.name.endswith('/ '+name))
 rig.animation_data.action=ac;rig.animation_data.action_slot=ac.slots[0]
 q=np.load(v/'clips'/(name+'.npz'));count=len(q['Cpos'])
 roll='bow' in name;seat='32'in name;hands='wave'in name
 heading=59 if seat else (-57 if roll else (0 if hands else 37))
 rows[name]=[]
 for j,t in enumerate(np.linspace(0,count-1,5,dtype=int)):
  s.frame_set(701+int(t))
  w=q['Cpos'][t,list(q['names']).index('TORSO-Spine')]
  aim=Vector((0,.12,.845)) if seat else Vector((float(w[0]),-float(w[2]),1.01 if hands else .845))
  cam(276,394,aim,2.26 if hands else 1.985,heading,3.8)
  s.render.filepath=str(out/(name+'-%d.png'%j))
  rows[name].append(int(t)+701)
  bpy.ops.render.render(write_still=True,scene=s.name)
(v/'styles.json').write_text(json.dumps(rows,indent=1))
s.render.use_persistent_data=False
