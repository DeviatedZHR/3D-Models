from pathlib import Path
import bpy,numpy as np,sys,hashlib,json,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];R=D.parent;B=bpy.data;C=bpy.context
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
src=R/'V52/Blender/V52-基石少女.blend'
def gam(i):return 'Game_%04d'%i
def open_scene(src):
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 sc=C.scene;sc.frame_set(1);C.view_layer.update()
 bpy.context.preferences.filepaths.save_version=0
 return sc

def camera(sc,ang,zoom=''):
 sc.render.engine='CYCLES';sc.cycles.samples=7;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.transparent_max_bounces=5;sc.cycles.use_denoising=True
 sc.render.use_persistent_data=True;sc.render.use_compositing=False;sc.render.use_sequencer=False
 sc.render.resolution_percentage=100;sc.render.film_transparent=True
 sc.render.image_settings.file_format='WEBP';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.quality=96
 sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
 cam=sc.camera
 a=math.radians(ang)
 w,h,scale,z={'':(816,1116,600,.876),'z':(960,1120,1250,1.062),'s':(1060,800,1800,1.298)}[zoom]
 sc.render.resolution_x=w;sc.render.resolution_y=h;cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h)/scale
 cam.location=(8*math.sin(a),-8*math.cos(a),z);cam.rotation_euler=(math.pi/2,0,a)
 sc.render.filepath='//../Review/'
dst=D/'Blender/V52.1-基石少女.blend'
labels={'S2':'01   S2  ·  自然收肩','S1':'02   S1  ·  轻度收肩','S3':'03   S3  ·  窄肩对照','white':'04   白色连衣裙','side':'05   加深色侧叠裙','coat':'06   加蓝外衣裙  ·  S2','V52':'07   V52  ·  原版对照'}

