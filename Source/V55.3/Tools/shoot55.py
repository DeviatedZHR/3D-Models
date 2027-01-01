"""V55 matched shots, adapted from baseline17/cam.py, poses.py and OpenCloth541B/studio.py. Never save comparison settings over a production scene."""
from pathlib import Path
import sys,bpy,math,json,time,hashlib
from mathutils import Vector,Matrix,Euler
from math import radians
base=Path(__file__).resolve().parents[1];root=base.parent
args=sys.argv[sys.argv.index('--')+1:]; tag=args[0]; detail=int(args[1]); mode=args[2]
path=root/'V55.1/Blender/基石少女-V55.1-F1.blend' if mode in ('create','test','base') else base/'Blender'/('基石少女-V55.3-'+tag+'.blend')
if mode in ('create','test','base'):assert hashlib.sha256(path.read_bytes()).hexdigest()=='cf15011c2b13f51f827f18fb029aac1e5cfc5a45bf546b773d7d4e97c729c6a4'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(171)
def obj(id):return next(o for o in s.objects if o.name.startswith('K2 / '+id+'.') or o.name=='K2 / '+id)
def evaluate(o):return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
def avg(ps):return sum(ps,Vector())/len(ps)
def centers():
 f=evaluate(obj('0010'));m=f.data
 ids={i for p in m.polygons if p.material_index==1 for i in p.vertices}
 vs=[f.matrix_world@m.vertices[i].co for i in ids]
 return [avg([v for v in vs if v.x*sign>0]) for sign in [-1,1]]
def update():bpy.context.view_layer.update()
def face(b=0,smile=0,joy=0,x=0,y=0):
 for id in ('0010','0012','0422','0423'):
  o=obj(id);ks=o.data.shape_keys.key_blocks
  for n,v in dict(Blink=b,LidArc=1-abs(2*b-1),HappyLid=b*joy,Smile=smile,Joy=joy,LookUp=max(0,y),LookDown=max(0,-y),LookLeft=max(0,-x),LookRight=max(0,x)).items():
   if n in ks:ks[n].value=v
 update()
data=base/'Audit'/'anchors.json'
if not data.exists():
 shared=root/'_work/shared/baseline17'
 exec((shared/'poses.py').read_text('utf8'))
 info=json.loads((shared/'frames/data.json').read_text('utf8'))
 data.write_text(json.dumps({a['id']:{'pose':poses[a['id']][:3],'crop':a['crop'],'eyes':[a['ref'][side]['center'] for side in ('left','right')], 'time':a['time'],'video':a['video'],'ref':a['ref']} for a in info},ensure_ascii=False,indent=2),'utf8')
anchors=json.loads(data.read_text('utf8'))
eyes=centers()
print('irises',eyes,flush=True)
if mode in ('test','create'):
 exec((base/'Tools/light.py').read_text('utf8'))
 if tag!='L0':
  exec((base/'Tools/finish.py').read_text('utf8'))
  exec((base/'Tools/performance.py').read_text('utf8'))
 if mode=='create':
  out=base/'Blender'/('基石少女-V55.3-'+tag+'.blend')
  assert not out.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False,compress=True)
pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='CUDA';pref.refresh_devices()
for dev in pref.devices:dev.use=dev.type=='CUDA'
s.render.engine='CYCLES';c=s.cycles;c.device='GPU';c.use_adaptive_sampling=False;c.seed=41;c.use_animated_seed=False;c.max_bounces=3;c.diffuse_bounces=1;c.transparent_max_bounces=6
c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
r=s.render;r.use_persistent_data=True;r.use_compositing=mode!='base';r.use_sequencer=False;r.resolution_percentage=100;r.film_transparent=False;r.use_border=False
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=20
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.type='ORTHO';cam.data.shift_x=cam.data.shift_y=0;cam.data.sensor_fit='AUTO'
for co in cam.constraints:co.mute=True
def view(n):
 if n in anchors:
  a=anchors[n]; yaw,pitch,roll=a['pose']; w,h=a['crop'][2:]
  lft,rgt=map(Vector,a['eyes']); ref=(lft+rgt)/2
  R=Euler((radians(90-pitch),0.,radians(-yaw)),'XYZ').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')
  sep=R.transposed()@(eyes[1]-eyes[0])
  size=h*abs(sep.x)/(rgt.x-lft.x)
  center=avg(eyes)+R@Vector(((w/2-ref.x)*size/h,(ref.y-h/2)*size/h,0))
 else:
  yaw,pitch,size,center,w,h={
   'front':(0,0,.362,(0,0,1.539),1080,1200),'profile':(80,2,.404,(0,.015,1.525),1080,1200),'back':(-142,5,.419,(0,.016,1.52),1080,1200),
   'portrait':(7,2,.789,(0,-.025,1.347),1040,1300),'full':(0,0,1.84,(0,0,.857),1000,1480),'wave':(-14,2,1.32,(-.102,-.025,1.205),1290,1330),'reach':(20,7,1.385,(0,-.01,1.362),1070,1320),
   'nape':(180,1,.427,(0,.014,1.521),1080,1200),'sweep':(119,5,.437,(0,.011,1.515),1080,1200),'rim':(-65,2,.437,(0,.009,1.515),1080,1200),'smile':(-24,4,.415,(0,-.01,1.518),1080,1200),'seat':(28,4,1.68,(0,-.06,.712),1050,1370),'other':(38,0,.445,(0,0,1.516),1080,1200)
  }[n]
  center=Vector(center);R=Euler((radians(90-pitch),0.,radians(-yaw)),'XYZ').to_matrix()
 M=R.to_4x4();M.translation=center+R@Vector((0,0,2.8));cam.matrix_world=M;cam.data.ortho_scale=size
 r.resolution_x=round(w*detail/100);r.resolution_y=round(h*detail/100);c.samples=4 if detail<60 else (8 if detail<92 else 16)
 return [w,h,size,list(center),[list(k) for k in R]]
record={}
key55=next(o for o in s.objects if o.name.startswith('主光 · 天光'))
for n in args[3:]:
 s.frame_set({'reach':37,'wave':85,'seat':160}.get(n,171))
 face(*{'happy':(1,.56,.114),'soft':(.5,.05,0),'closed':(1,), 'mid':(.52,), 'smile':(.18,.70,.53,.18,.09),'wave':(.04,.55,.3),'tilt':(.07,.45,.21),'self':(.02,.26,.13)}.get(n,()))
 if n in ('happy','soft'):
  for id in ('0010','0012','0422','0423'):
   ks=obj(id).data.shape_keys.key_blocks
   if 'HappyLid' in ks:ks['HappyLid'].value=.455 if n=='happy' else .25
  update()
 if tag not in ('L0','F1','R1') and n in ('soft','happy','self','smile','tilt','wave'):
  if n in ('soft','happy'):
   d=s['V553_半闭' if n=='soft' else 'V553_闭眼']
   face(d['Blink'],d['Smile'],d['Joy'])
   for oid in ('0010','0422','0423'):
    obj(oid).data.shape_keys.key_blocks['HappyLid'].value=d['HappyLid']
  else:
   face(*{'self':(.015,.136,.05),'smile':(.064,.37,.205,.145,.04),'tilt':(.04,.25,.102),'wave':(.034,.388,.195)}[n])
  update()
 if n=='reverse':
  studio55=next(o for o in s.objects if o.name.startswith('13 · Studio'))
  for k,v in zip('XYZ',Vector((.78605,-.53468,.31023)).normalized()):studio55['Key'+k+'34']=float(v)
  studio55.update_tag();s.frame_set(171);update()
  assert key55.matrix_world.col[2].x>.78
 if n=='cover':
  assert not record
  if mode=='base':
   R=Euler((radians(87),0,radians(-13)),'XYZ').to_matrix()
   M=R.to_4x4();M.translation=Vector((0,-.014,1.49))+R@Vector((0,0,2.8))
   cam.matrix_world=M;cam.data.ortho_scale=.468
  else:assert cam.name.startswith('551')
  c.samples=24;record[n]=[1120,1400,cam.data.ortho_scale];r.resolution_x=1120;r.resolution_y=1400
 else:record[n]=view({'reverse':'front','happy':'closed','soft':'mid'}.get(n,n))
 update()
 dest=base/('Review/Sources' if mode=='base' and tag=='F1' else 'Review' if mode=='read' and detail>=60 else 'Temp')/(tag+'-'+n+'.png')
 r.filepath=str(dest);t=time.perf_counter();bpy.ops.render.render(write_still=True,scene=s.name)
 print('shot',n,round(time.perf_counter()-t,2),flush=True)
(base/'Audit'/(tag+'-shots-'+str(detail)+'-'+str(len(record))+'.json')).write_text(json.dumps(record,indent=1),'utf8')
