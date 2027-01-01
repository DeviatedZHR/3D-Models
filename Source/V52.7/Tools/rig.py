"""Shared camera presets for the V52.7 garment study."""
from pathlib import Path
import sys,json,math,time,hashlib,bpy,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parents[1]
B,C=bpy.data,bpy.context
src=D.parent/'V52.6/Blender/V52.6-基石少女.blend'
dst=D/'Blender/V52.7-基石少女.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def load(p):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 C.preferences.filepaths.save_version=0
 C.scene.frame_set(1);C.view_layer.update()
def get(o):return o.get('id524',o.get('id523',''))
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
def camera(sc,a,fast=False):
 sc.render.engine='CYCLES';sc.cycles.device='CPU'
 sc.cycles.samples=4 if fast else (9 if a in local else 6)
 sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True
 sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.transparent_max_bounces=5
 r=sc.render;r.use_persistent_data=True;r.use_compositing=False;r.use_sequencer=False
 r.resolution_percentage=67 if fast else 100;r.film_transparent=True
 r.image_settings.file_format='WEBP';r.image_settings.color_mode='RGBA';r.image_settings.quality=97
 sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
 cc=sc.camera;cc.data.shift_x=cc.data.shift_y=0
 if a in local:
  angle,pitch,x,y,z,size=local[a];w,h=(1000,760) if a=='detail' else (864,1080)
 else:angle,pitch,x,y,z,size=float(a),0,0,0,876,1860;w,h=816,1116
 r.resolution_x=w;r.resolution_y=h;cc.data.type='ORTHO';cc.data.ortho_scale=size*.001
 yaw=math.radians(angle);p=math.radians(pitch)
 ox=Vector((math.sin(yaw)*math.cos(p),-math.cos(yaw)*math.cos(p),math.sin(p)))
 cc.location=Vector((x,y,z))*.001+ox*8;cc.rotation_euler=(math.pi/2-p,0,yaw)
 r.filepath='//../Review/'
local={'front':(0,0,8,-128,1237,445),'detail':(0,9,0,-141,1316,215),'tilt':(23,26,12,-139,1247,413),'left':(-41,5,6,-130,1240,421),'side':(79,5,0,-103,1240,421)}
default_views=['front','detail','tilt','0']
more=['side','left','35','90','180','-35']
def views(k):return default_views+(more if k.endswith(('H0','T3'))else [])
def render(sc,k,a,preview=False):
 C.window.scene=sc;sc.frame_set(1)
 f=D/('Temp' if preview else 'Temp/approved' if 'staged'in args else 'Review')/(k+'-'+a+'.webp')
 if 'skip'in args and f.exists():return
 camera(sc,a,'fast'in args)
 if 'gpu'in args:
  pref=C.preferences.addons['cycles'].preferences
  if not getattr(render,'gpu_ready',False):
   pref.compute_device_type='OPTIX';pref.refresh_devices()
   for dev in pref.devices:dev.use=dev.type=='OPTIX'
   print('GPU',[(d.name,d.type,d.use)for d in pref.devices],flush=True);render.gpu_ready=True
  sc.cycles.denoising_use_gpu=True
  sc.cycles.device='GPU'
 sc.render.filepath=str(f);C.view_layer.update()
 start=time.time()
 assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=sc.name)
 print('DONE',k,a,round(time.time()-start,2),flush=True)


local.update({'l45':(-45,4,0,-122,1274,330),'r45':(45,4,0,-122,1274,330),
 'l79':(-79,5,0,-103,1240,421),'l90':(-90,0,0,-109,1297,254),'r90':(90,0,0,-109,1297,254),
 'match':(0,20.5,0,-141,1317,400.0),'macro':(0,0,0,-140,1315,209),'crown':(0,35,0,-125,1320,227) })
basiccamera=camera
def camera(sc,a,fast=False):
 basiccamera(sc,a,fast)
 r=sc.render
 if a=='match':
  r.resolution_x=1440;r.resolution_y=1140
  sc.camera.rotation_euler.rotate_axis('Z',-math.radians(5.87))
  sc.camera.data.shift_x=0.;sc.camera.data.shift_y=.028125
 if a in ['macro','crown']:
  r.resolution_x=1224;r.resolution_y=1008
 if a not in local:
  sc.camera.data.ortho_scale=2.05;sc.camera.location.z=.94
 sc.cycles.samples=4 if fast else 12 if a in local else 7
 if not fast and a in ['l90','r90','l45','r45','front','side','l79','tilt']:r.resolution_x=944;r.resolution_y=1180

def views(k):
 return ['front','detail','l45','r45','side','l90','r90','tilt','0','35','-35','90','180','match'] if k.startswith('R') else ['front','0','35']
def piece(sc,n):return next(o for o in sc.objects if o.type=='MESH' and get(o)==n)
